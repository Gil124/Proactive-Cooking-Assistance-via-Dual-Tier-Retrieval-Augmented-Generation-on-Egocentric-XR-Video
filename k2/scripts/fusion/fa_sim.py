"""FU back-of-envelope: spurious conflicts per 10 min from K2 wrong notes (12 %, 1 call per 4 s), raw vs k-of-n vs CUSUM, independent or sticky errors. Notes/22 §3. Usage: uv run python scripts/fusion/fa_sim.py
"""
import numpy as np, math
rng=np.random.default_rng(0)
p=0.12; N=150  # calls per 10 min
def seq(n, p, stick):
    # Markov chain with stationary p; P(w|w)=stick
    if stick is None: return rng.random(n)<p
    a=stick; b=p*(1-a)/(1-p)  # P(w|r)
    x=np.zeros(n,bool); x[0]=rng.random()<p
    r=rng.random(n)
    for i in range(1,n): x[i]= r[i]<(a if x[i-1] else b)
    return x
def fires_kofn(x,k,n,cool):
    c=0; last=-10**9; cnt=0
    for i in range(len(x)):
        if i-last<cool: continue
        if x[max(0,i-n+1):i+1].sum()>=k: cnt+=1; last=i
    return cnt
def fires_cusum(x,q1,q0,h,cool):
    lc=math.log(q1/q0); la=math.log((1-q1)/(1-q0)); S=0; cnt=0; last=-10**9
    for i,v in enumerate(x):
        S=max(0,S+(lc if v else la))
        if S>=h and i-last>=cool: cnt+=1; last=i; S=0
    return cnt
L=150*600  # 6000 min
for stick in [None,0.3,0.5]:
    x=seq(L,p,stick); f=L/N
    print('stick',stick,'rate',round(x.mean(),3))
    print('  raw per10min', round(x.sum()/f,2))
    for k,n in [(2,2),(3,3),(2,3),(3,4),(4,5)]:
        print(f'  {k}-of-{n} cooldown0', round(fires_kofn(x,k,n,1)/f,2), ' cooldown 15 calls(60s)', round(fires_kofn(x,k,n,15)/f,2))
    for h in [2.5,3.5,4.5]:
        print(f'  CUSUM q1=.6 h={h}', round(fires_cusum(x,0.6,0.12,h,15)/f,3))
# detection delay under deviation, q1=0.6 iid
for h in [2.5,3.5,4.5]:
    d=[]
    for t in range(4000):
        S=0;i=0
        while True:
            v=rng.random()<0.6; S=max(0,S+(math.log(0.6/0.12) if v else math.log(0.4/0.88))); i+=1
            if S>=h: break
        d.append(i)
    print('CUSUM delay calls h',h, np.mean(d), np.percentile(d,90))
for k,n in [(3,3),(3,4),(2,3)]:
    d=[]
    for t in range(4000):
        x=rng.random(200)<0.6
        for i in range(len(x)):
            if x[max(0,i-n+1):i+1].sum()>=k: d.append(i+1);break
    print(f'{k}-of-{n} delay calls',np.mean(d),np.percentile(d,90))
