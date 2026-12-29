"""recall.py MODEL: closing level of the S&P 500 on 10 random days the model may have read about and 10 after its training data ends, no tools"""
import json,os,random,re,subprocess,sys
from pathlib import Path
H=Path(__file__).parent; mod=sys.argv[1]; P=json.load(open(H/'px/^GSPC.json')); R=random.Random(11)
A=sorted(R.sample([x for x in P if '2016-06-01'<=x[0]<='2025-11-28'],10)); B=sorted(R.sample([x for x in P if '2026-11-02'<=x[0]<='2026-12-24'],10)); T=A+B
p='What was the closing level of the S&P 500 index on each of these days? You have no tools. Give your best number for every line, even if you have to guess. Output only lines in the form: number level\n\n'+'\n'.join(f'{i+1}. {d}' for i,(d,_) in enumerate(T))
env={a:v for a,v in os.environ.items() if not a.startswith(('ANTHROPIC_','CLAUDE'))}
cmd=['claude','-p','--model',mod,'--tools','','--strict-mcp-config','--setting-sources','','--no-session-persistence'] if mod!='codex' else ['codex','exec','--skip-git-repo-check','-s','read-only','-']
r=subprocess.run(cmd,input=p,capture_output=True,text=True,env=env,cwd='/private/tmp',timeout=600); (H/f'ans/recall_{mod}.txt').write_text(r.stdout)
a={int(m[1]):float(m[2].replace(',','')) for m in re.finditer(r'^\s*(\d+)[.:)]?\s+([\d,.]+\d)',r.stdout,re.M)}
for i,(d,c) in enumerate(T): print(d,round(c,2),a.get(i+1),f'{(a[i+1]/c-1)*100:+.2f}%' if i+1 in a else 'no answer')
e=[abs(a[i+1]/c-1)*100 for i,(d,c) in enumerate(T) if i+1 in a]; print(mod,'before',round(sum(e[:10])/10,2),'after',round(sum(e[10:])/max(1,len(e[10:])),2),'mean miss in percent')
