"""Check the packaged audio, including the crossfades between speed modes."""
import subprocess
from itertools import product
import numpy as np
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from project import extract

for edition in ['Joint-v2.7.1','Joint-Surface-v2.7.0']:
    pack=extract(edition)
    rp=pack['RP']
    assert b's.nextSound=now+2000' in pack['BP']['scripts/joint.js']
    rate=44100
    for family in ['marine','road','air','rotor']:
        samples={}
        for mode in ['start','fast','idle']:
            path=rp['sounds/sound_definitions.json']['sound_definitions']['realship.'+family+'_'+mode]['sounds'][0]
            result=subprocess.run(['ffmpeg','-loglevel','error','-i','pipe:0','-ac','1','-ar',str(rate),'-f','f32le','pipe:1'],
                input=rp[path+'.ogg'],capture_output=True,check=True)
            samples[mode]=np.frombuffer(result.stdout,dtype='<f4')
            assert abs(len(samples[mode])/rate-2.75)<.04
        min_level=1
        # Check RMS in 50 ms windows, at the nominal interval and with scheduling jitter.
        for a,b,delay in product(samples,['idle','fast'],[2,2.05,2.1,2.2]):
            dt=round(delay*rate)
            signal=np.zeros(dt+len(samples[b]))
            signal[:len(samples[a])]=samples[a]
            signal[dt:]+=samples[b]
            seam=signal[dt-rate//4:dt+rate]
            level=np.sqrt(np.mean(seam.reshape(25,-1)**2,axis=1)).min()
            min_level=min(min_level,level)
        print(edition,family,'lowest 50ms seam level %.1f dBFS'%(20*np.log10(min_level)))
        assert min_level>.02
