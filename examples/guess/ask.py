"""ask.py ARM MODEL [N calls]   ARM blind|named|unseen, MODEL haiku|sonnet|codex. 25 questions a call, answers -> ans/MODEL_ARM/NN.txt. Finished calls are kept."""
import json,os,subprocess,sys,tempfile,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H=Path(__file__).parent; arm,mod=sys.argv[1:3]; Q=json.load(open(H/'q.json'))['unseen' if arm=='unseen' else 'seen']; B=[Q[i:i+25] for i in range(0,len(Q),25)][:int(sys.argv[3]) if len(sys.argv)>3 else None]
O=H/f'ans/{mod}_{arm}'; O.mkdir(parents=True,exist_ok=True)
HEAD='Each line is one US stock from the S&P 500: {w}its price once a week for 13 weeks, scaled so that the last price is 100. For every line say whether the price was higher (U) or lower (D) than 100 one month (21 trading days) after the last price shown, and how sure you are, from 50 (a coin toss) to 100. In the whole test exactly half of the lines went up and half went down. {k}You have no tools. Answer every line, even if you are not sure. Output only 25 lines in the form: number U|D sureness. Nothing else.\n\n'
def line(n,x): return f"{n}. "+('' if arm=='blind' else f"{x['name']} ({x['t']}), last price on {x['date']}: ")+' '.join(f'{v:g}' for v in x['c'])
def chat(p,f,k):          # ChatGPT through the Codex command, plan login, empty folder, no network, no web search. Any tool it still uses is counted in f.tools
    env={a:v for a,v in os.environ.items() if not a.startswith(('OPENAI_','CODEX_','CLAUDE','ANTHROPIC_'))}
    for _ in range(3):
        d=tempfile.mkdtemp(prefix='guess-'); o=d+'.txt'
        r=subprocess.run(['codex','exec','--json','--ephemeral','--ignore-user-config','--ignore-rules','--skip-git-repo-check','-C',d,'-o',o,'-m','gpt-6.3-astra','-c','model_reasoning_effort="medium"','-c','web_search="disabled"','-c','approval_policy="never"',
            '-c','default_permissions="job"','-c','permissions.job.filesystem={":minimal"="read",":project_roots"={"."="write"}}','-c','permissions.job.network.enabled=false','-'],input=p,capture_output=True,text=True,env=env,timeout=900)
        ev=[json.loads(l) for l in r.stdout.splitlines() if l.startswith('{')]; tl=[e['item']['type'] for e in ev if e.get('type')=='item.completed' and e['item']['type'] not in ('agent_message','reasoning')]
        use=next((e['usage'] for e in reversed(ev) if e.get('usage')),{}); x=open(o).read() if os.path.exists(o) else ''
        if x.count('\n')>=20: f.write_text(x+'\n'); f.with_suffix('.log').write_text(json.dumps(dict(tools=tl,usage=use))); return
        time.sleep(20)
    print('failed',k,(r.stderr or r.stdout)[-300:],flush=True)
def go(j):
    k,b=j; f=O/f'{k:02d}.txt'
    if f.exists() and f.stat().st_size>60: return
    p=HEAD.format(w='' if arm=='blind' else 'its name, the date of the last price, and ',k='' if arm=='blind' else 'Use anything you know about the company and what happened then. ')+'\n'.join(line(i+1,x) for i,x in enumerate(b))
    env={a:v for a,v in os.environ.items() if not a.startswith(('ANTHROPIC_','CLAUDE'))}
    cmd=['claude','-p','--model',mod,'--tools','','--strict-mcp-config','--setting-sources','','--no-session-persistence'] if mod!='codex' else ['codex','exec','--skip-git-repo-check','-s','read-only','-']
    if mod=='codex': return chat(p,f,k)
    for _ in range(3):
        r=subprocess.run(cmd,input=p,capture_output=True,text=True,env=env,cwd='/private/tmp',timeout=600)
        if r.returncode==0 and r.stdout.count('\n')>=20: f.write_text(r.stdout); return
        time.sleep(20)
    print('failed',k,(r.stderr or r.stdout)[-200:],flush=True)
t=time.time()
with ThreadPoolExecutor(int(os.environ.get('PAR','2'))) as ex: list(ex.map(go,enumerate(B)))
print(arm,mod,len(list(O.glob('*.txt'))),'of',len(B),'calls',round(time.time()-t),'s')
