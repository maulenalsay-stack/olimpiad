# Мысал: «Жусан иісі» буктрейлерінде (16 клип × 6 с, 89 с) жұмыс істеген скрипт.
# Жаңа жобада жолдарды, клип ретін, атауларды және уақыттарды бейімде.
import numpy as np, wave
SR=44100; T=89.2; N=int(SR*T); rng=np.random.default_rng(7)
t=np.arange(N)/SR
def env(a,d,s_lvl,start,length):
    e=np.zeros(N); i0=int(start*SR); L=int(length*SR); x=np.arange(L)/SR
    seg=np.minimum(1,x/a)*np.where(x<length-d,1,np.clip((length-x)/d,0,1))*s_lvl
    e[i0:i0+L]=seg[:max(0,min(L,N-i0))]; return e
def hz(n): return 440*2**((n-69)/12)
# --- drone pad (D2 + A2 + D3), slow breathing
pad=np.zeros(N)
for n,amp in [(38,0.5),(45,0.3),(50,0.18)]:
    f=hz(n)
    for det in (-0.15,0,0.15):
        ph=rng.uniform(0,6.28)
        pad+=amp*(np.sin(2*np.pi*(f+det)*t+ph)+0.25*np.sin(2*np.pi*2*(f+det)*t+ph))
pad*=0.55+0.45*np.sin(2*np.pi*t/14-1.5)**2
pad*=np.clip(t/6,0,1)*np.clip((T-t)/5,0,1)
# shift to brighter A-drone during the harsh winter section (39-55)
pad*=1-0.35*np.exp(-((t-47)/9)**2)
pad2=np.zeros(N)
for n,amp in [(45,0.4),(52,0.2)]:
    pad2+=amp*np.sin(2*np.pi*hz(n)*t)
pad+=pad2*0.7*np.exp(-((t-47)/9)**2)
# --- wind: filtered noise with slow gusts
w=rng.normal(0,1,N); k=np.ones(400)/400
w=np.convolve(w,k,'same')-np.convolve(w,np.ones(4000)/4000,'same')
wind=w*(0.4+0.6*np.sin(2*np.pi*t/9.3)**2)*np.clip((T-t)/4,0,1)*3
# --- dombra-like plucks (Karplus-Strong)
def pluck(freq,dur=2.4,bright=0.5):
    L=int(SR/freq); buf=rng.uniform(-1,1,L); out=np.zeros(int(SR*dur))
    lp=bright
    for i in range(len(out)):
        out[i]=buf[i%L]; buf[i%L]=0.996*(lp*buf[i%L]+(1-lp)*buf[(i+1)%L])
    return out
cache={}
def P(n,b=0.5):
    if (n,b) not in cache: cache[(n,b)]=pluck(hz(n),2.6,b)
    return cache[(n,b)]
dom=np.zeros(N)
def hit(time,notes,vel=1.0,b=0.5):
    i0=int(time*SR)
    for j,n in enumerate(notes):
        s=P(n,b)*vel*(0.8 if j else 1); k0=i0+int(j*0.012*SR)
        e=min(N,k0+len(s)); dom[k0:e]+=s[:e-k0]
# D dorian/minor-pentatonic phrases; open string D3(50)+G3(55) tuned in fourths
A=[(0,[50,55]),(0.9,[57]),(1.5,[55]),(2.4,[53]),(3.3,[50,55]),(4.6,[48]),(5.2,[50])]
B=[(0,[57,62]),(0.6,[60]),(1.2,[57]),(1.8,[55]),(2.7,[57,62]),(3.6,[53]),(4.4,[55]),(5.2,[50,55])]
C=[(0,[50,55]),(1.4,[53]),(2.6,[50]),(4.2,[45,50])]
def phrase(start,pat,vel,b=0.5):
    for dt,ns in pat: hit(start+dt,ns,vel,b)
for s in (6,12.5,18,23.5,29,34): phrase(s,A,0.55)
for s in (39.5,44.5): phrase(s,B,0.75,0.55)
# lively strummed ostinato for the fire scene (50-55)
for k in range(14): hit(49.9+k*0.38,[50,57] if k%4==0 else ([55] if k%2 else [57]),0.6,0.6)
for s in (56.5,62,67.5,73): phrase(s,A,0.45,0.45)
phrase(79,C,0.5,0.45); hit(84.4,[38,50,57],0.7,0.4)
# --- mix + simple reverb
def reverb(x,sec=2.8,mix=0.35):
    L=int(sec*SR); ir=rng.normal(0,1,L)*np.exp(-np.arange(L)/SR*3.2/sec)
    ir/=np.sqrt((ir**2).sum())
    y=np.fft.irfft(np.fft.rfft(x,2*N)*np.fft.rfft(ir,2*N))[:N]
    return (1-mix)*x+mix*y*3
mix=0.32*pad/np.abs(pad).max()+0.10*wind/np.abs(wind).max()+0.55*reverb(dom/np.abs(dom).max())
mix=reverb(mix,3.5,0.25)
L=mix; R=np.roll(mix,int(0.011*SR))
st=np.stack([L,R],1); st/=np.abs(st).max()*1.12
with wave.open('music.wav','wb') as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((st*32767).astype(np.int16).tobytes())
print('ok')
