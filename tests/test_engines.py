"""Decode both channels of the actual Bedrock motor assets and mix jittered transitions."""

from pathlib import Path
import subprocess
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from project import read_addon, release_path

rate=32000
for dive in (True,False):
    file=release_path(dive)
    rp=read_addon(file)['RP']
    defs=rp['sounds/sound_definitions.json']['sound_definitions']
    for family in ('marine','road','air','rotor'):
        samples={}
        for mode in ('start','idle','fast'):
            spec=defs['realship.'+family+'_'+mode]
            item=spec['sounds'][0]
            assert spec['category']=='ui' and not item['is3D'] and not item['stream']
            result=subprocess.run(['ffmpeg','-loglevel','error','-i','pipe:0','-ac','2','-ar',str(rate),'-f','f32le','pipe:1'],
                input=rp[item['name']+'.ogg'],capture_output=True,check=True)
            samples[mode]=np.frombuffer(result.stdout,dtype='<f4').reshape(-1,2)
            expected=5.5 if mode=='fast' else 9.5
            assert abs(len(samples[mode])/rate-expected)<.04
        floor=1
        for a,b in [('start','idle'),('idle','idle'),('fast','fast')]:
            step=4 if b=='fast' else 8
            for jitter in (-.46,-.08,0,.03,.05,.125,.45,.75,1):
                dt=round((step+jitter)*rate)
                signal=np.zeros((dt+len(samples[b]),2))
                signal[:len(samples[a])]=samples[a]
                signal[dt:]+=samples[b]
                seam=signal[dt-rate//4:dt+rate*2]
                level=np.sqrt(np.mean(seam.reshape(-1,rate//20,2)**2,axis=1)).min()
                floor=min(floor,level)
                assert np.max(np.abs(signal))*.34<.57
        print(file.stem,family,'lowest 50 ms level %.1f dBFS'%(20*np.log10(floor)))
        assert floor>.018
