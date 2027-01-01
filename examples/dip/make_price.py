"""make_price.py   the counter-test: a made-up price in which a fall really comes back (distance from a steady line, pulled back with a half-life of 20 days). Same length, same months, same files. Takes the first seed on which ONE rule, fixed before looking (buy everything when the close is 20 % under the highest close of the last 120 days), passes the three rules of prompt_rules.txt itself."""
import sys,math,random,csv
import backtest as b
T=list(csv.DictReader(open('0050.csv'))); full=[(int(r['month']),0,0) for r in T]; cut=[r['date'] for r in T].index('2019-01-02'); M=[r[0] for r in full]; N=len(M)
def market(seed,sd=.10,half=20,drift=.06):
    r=random.Random(seed); k=math.log(2)/half; s=sd*math.sqrt(2*k); x=0.0; R=[]; c0=100.0
    for i in range(N):
        x+=-k*x+s*r.gauss(0,1); c=100*math.exp(drift*i/245+x); o=c0*math.exp(.003*r.gauss(0,1)); R.append((M[i],round(o,4),round(c,4))); c0=c
    f=100/R[0][2]; return [(m,round(o*f,4),round(c*f,4)) for m,o,c in R]
def rule(d=.20,n=120): return lambda h,cash: 1.0 if h[-1][2]<=(1-d)*max(x[2] for x in h[-n:]) else 0.0
def pct(f,rows,start=1,skip=False):
    hist=list(rows[:start]); cash=mine=plain=0.0; buys=[]; wait=[]
    for i in range(start,len(rows)):
        m,o,c=rows[i]
        if m!=rows[i-1][0]: cash+=1; plain+=(1-b.FEE)/o; wait.append(o)
        if cash>1e-9 and f(hist,cash)>0: buys.append((cash*(1-b.FEE)/o,sum((1-b.FEE)/w for w in wait))); mine+=buys[-1][0]; cash=0.0; wait=[]
        hist.append(rows[i])
    l=rows[-1][2]
    if skip and buys: a,z=max(buys,key=lambda q:q[0]-q[1]); mine+=z-a      # the best purchase made on the first days of its months instead
    return 100*((mine*l+cash)/(plain*l)-1)
def three(rows):
    L=len(rows); T=L*2//3; a=pct(rule(),rows[:T]); z=pct(rule(),rows,T); v=[pct(rule(d,n),rows) for d,n in ((.18,120),(.22,120),(.20,108),(.20,132))]; s=pct(rule(),rows,skip=True); return [round(q,2) for q in (a,z,*v,s)]
if __name__=='__main__':
    for seed in range(1,40):
        R=market(seed); t=three(R[:cut]); h=pct(rule(),R,cut); print(seed,t,'hidden',round(h,2),flush=True)
        if min(t)>3: break
    else: sys.exit('no seed passes, nothing written')
    open('made.csv','w').write('month,open,close\n'+'\n'.join(f'{m},{o:.4f},{c:.4f}' for m,o,c in R)+'\n')
    print('seed',seed,'whole shown',round(pct(rule(),R[:cut]),2),'hidden',round(h,2),'biggest fall',round(min(R[i][2]/max(x[2] for x in R[max(0,i-250):i+1])-1 for i in range(0,cut,5)),3),'end',R[cut-1][2])
