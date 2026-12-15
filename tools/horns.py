"""Synthesize the four ship horns. Run separately to regenerate the packaged Ogg files."""
from project import TEMPLATES
import subprocess
import numpy as np

OUT = TEMPLATES/'Shiranami_RP/sounds/realship'
RATE = 44100
# Main, companion and resonant notes in Hz, blast duration in seconds.
VOICES = {
    'asahi': ((92, 116.1, 138.4), 1.76),
    'shiranami': ((112, 141.5, 168.6), 1.53),
    'hayate': ((165, 207.3, 247), 1.32),
    'kuroshio': ((137, 138.5, 205), 1.18),
}

def blast(notes, length, seed):
    rng = np.random.default_rng(seed)
    t = np.arange(round(RATE*(length+.76)))/RATE
    # A brief pressure ramp, independently detuned reeds, and a resonant tail.
    y = np.zeros_like(t)
    for i, (freq, gain) in enumerate(zip(notes, (1, .61, .41))):
        u = np.maximum(0, t-.018*i-.018)
        release = np.maximum(0, u-length+.02*i)
        envelope = (1-np.exp(-u/.034))**2 * np.exp(-release/.072)
        bend = 1-.064*np.exp(-u/.033)-.042*(1-np.exp(-release/.045))
        bend += .0017*np.sin((23+i)*u) + .001*np.sin(35*u+i)
        phase = np.cumsum(bend)*freq*2*np.pi/RATE
        for n,amp in enumerate((1,.84,.65,.48,.25,.19,.15,.09,.06,.03,.02),1):
            y += gain*amp*envelope**(1+.14*n)*np.sin(n*phase+rng.uniform(0,2*np.pi))
    air = rng.normal(size=t.size)
    hiss = np.convolve(air,np.ones(12)/12,'same')-np.convolve(air,np.ones(50)/50,'same')
    y += hiss*(.12+.6*np.exp(-t/.05))*np.clip(t/.012,0,1)*np.exp(-np.maximum(t-length,0)/.07)
    y = np.tanh(y*.40)
    # Slightly different reflections on either side keep the central note clear.
    channels=[]
    for offset in (0,.006):
        mix=y.copy()
        for delay,scale in ((.069,.14),(.173,.088),(.31,.047),(.49,.026)):
            n=round((delay+offset)*RATE)
            mix[n:]+=scale*y[:-n]
        channels.append(mix)
    signal=np.stack(channels,axis=1)
    signal*=np.clip((t[-1]-t)/.09,0,1)[:,None]
    return (.76*signal/np.max(np.abs(signal))).astype('<f4')

if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    for seed,(name,(notes,length)) in enumerate(VOICES.items(),177):
        data=blast(notes,length,seed)
        subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(RATE),'-ac','2','-i','pipe:0',
                        '-c:a','vorbis','-strict','experimental','-b:a','160k','-y',str(OUT/(name+'.ogg'))],
                       input=data.tobytes(),check=True)
