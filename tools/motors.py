"""Non-spatial stereo beds and independently mixed speed layers for Bedrock 1.x."""
import subprocess
import numpy as np

def install(rp):
    defs=rp['sounds/sound_definitions.json']['sound_definitions']
    rate,overlap=32000,1.5
    rng=np.random.default_rng(177)
    for family,hz in [('marine',47),('road',73),('air',119),('rotor',34)]:
        for mode in ('start','idle','fast'):
            high=mode=='fast'
            period=4 if high else 8
            t=np.arange(round(rate*(period+overlap)))/rate
            # An integer number of cycles per period. Small independent layers
            # and filtered noise prevent a late restart cancelling the whole mix.
            f=round(hz*(1.53 if high else 1)*period)/period
            a=2*np.pi*t/period
            phase=2*np.pi*f*t+.24*np.sin(3*a)+.13*np.sin(11*a)
            if mode=='start':
                phase+=2*np.pi*round(f*.19)*np.maximum(0,1-t)**3
            wave=.39*np.sin(phase)+.27*np.sin(phase*2+.3)+.19*np.sin(phase*5+3*a)
            wave+=.11*np.sin(phase*3+7*a)+.095*np.sin(phase*1.5)
            if family=='rotor':
                wave*=.79+.21*np.sin(2*np.pi*round(f*.22*period)*t/period)
            attack=.08 if mode=='start' else overlap
            gain=np.sin(np.clip(t/attack,0,1)*np.pi*.5)
            gain*=np.sin(np.clip((period+overlap-t)/overlap,0,1)*np.pi*.5)
            channels=[]
            for _ in range(2):
                noise=np.convolve(rng.standard_normal(t.shape),np.ones(27)/np.sqrt(27),'same')
                channels.append((wave+noise*(.19 if family=='air' else .12))*gain*(.32 if high else .43))
            pcm=np.column_stack(channels).astype('<f4').tobytes()
            name=family+'_'+mode
            path='sounds/realship/v28_'+name
            rp[path+'.ogg']=subprocess.run(['ffmpeg','-loglevel','error','-f','f32le','-ar',str(rate),'-ac','2',
                '-i','pipe:0','-c:a','vorbis','-strict','experimental','-b:a','112k','-f','ogg','pipe:1'],
                input=pcm,capture_output=True,check=True).stdout
            defs['realship.'+name]=dict(category='ui',sounds=[dict(name=path,is3D=False,stream=False)])
