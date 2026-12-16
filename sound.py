"""Original stereo sound study. No samples."""
from scipy import signal
from scipy.io.wavfile import write
import numpy as np
rng=np.random.default_rng(744)
rate=48000
t=np.arange(rate*15)/rate
mix=np.zeros((len(t),2))
def put(a,pan=0):
 mix[:]+=np.array(a)[:,None]*np.sqrt([1-pan,1+pan])
def hiss(lo,hi):
 a=signal.sosfilt(signal.butter(3,[lo,hi],fs=rate,btype='bandpass',output='sos'),rng.normal(size=len(t)))
 return a/a.std()
def osc(freq):
 return np.sin(2*np.pi*np.cumsum(freq+0*t)/rate)
def pulse(start,dur,shape=1):
 return np.maximum(0,np.sin(np.pi*np.clip((t-start)/dur,0,1)))**shape
def fall(start,decay,attack=.005):
 u=np.maximum(0,t-start)
 return np.exp(-u/decay)*(1-np.exp(-u/attack))
for p in [-.84,.84]:
 put(.019*hiss(78,385)*(.61+.31*osc(.126+p*.023))+.005*hiss(610,1500),p)
# chest and helmet reflections
for j,(start,dur) in enumerate([(0,.96),(1.2,1.52),(3.45,1.25),(4.97,1.16),(6.38,1.61),(8.38,1.69),(11.64,1.51)]):
 a=(hiss(240,830)*.054+hiss(900,1640)*.023+hiss(1750,3100)*(.018 if j%2==0 else .006))
 a*=pulse(start,dur,1.17)*(.84+.12*osc(5.3))*(1.55 if j==6 else 1)
 put(a+np.roll(a,316)*.42+np.roll(a,598)*.21,-.055)
for start in [.36,1.94,3.54,4.87,6.1,7.27,8.33,9.34,10.31,11.19,12.02]:
 for offset,hz in [(0,57),(.205,71)]:
  v=fall(start+offset,.083,.012)
  put(v*(.264*osc(hz+32*v)+.069*hiss(56,96)))
for j in range(145):
 u=rng.uniform(3.2,14)
 put(rng.uniform(.012,.11)*fall(u,rng.uniform(.003,.033),.0008)*hiss(760,5600),rng.uniform(-1,1))
for start in [3.7,5.75,6.28,7.45,12.63]:
 put(.042*pulse(start,.45)*hiss(270,670)*(.7+.3*osc(46)),.23)
 for hz in [438,814,1641,2390]:
  put(.024*fall(start+rng.uniform(0,.065),.134)*osc(hz),-.32)
for hz in [684,1049,1801,2874,3441]:
 put(.017*osc(hz+3*osc(2))*fall(6.65,1.01,.26),.45)
put(.025*hiss(2050,5300)*pulse(6.18,1.74),.38)
for start in [7.89,9.13]:
 v=fall(start,.36,.019)
 put(v*(.36*osc(37+39*v)+.155*hiss(30,124))+.108*hiss(140,650)*fall(start,.18),.18)
 put(.073*fall(start+.27,.49)*hiss(42,95),-.46)
for p in [-.83,.77]:
 put(.066*hiss(47,247)*pulse(9.43+p*.31,1.66,2),p)
put(.086*hiss(68,238)*pulse(10.03,2.38)+.042*hiss(415,893)*pulse(10.4,1.31),.31)
rise=np.clip((t-5)/8.86,0,1)**2
put(.084*rise*(osc(32+4*rise)+osc(35+2*rise)))
# modulated vocal folds, saturated then filtered
base=49+28*pulse(12.38,2.37)+3*osc(16)+2*hiss(5,19)
growl=sum(osc(base*k)/k**.64 for k in range(1,18))
growl=np.tanh(1.7*growl+.48*hiss(44,520))
env=np.clip((t-12.49)/1.34,0,1)**.78
put(env*(.47*growl+.24*osc(base*.51)+.13*hiss(175,588)+.045*hiss(830,2150)))
mix*=np.clip((13.908-t[:,None])/.015,0,1)*np.clip(t[:,None]/.07,0,1)
u=14.16
put(fall(u,.34)*(.64*osc(39+96*fall(u,.062))+.28*osc(72)+.19*hiss(48,135))+.21*fall(u,.07)*hiss(190,2180))
mix*=np.clip((14.98-t[:,None])/.19,0,1)
mix=np.tanh(mix*1.52)
write('Furnace.wav',rate,np.int16(mix*29400))
