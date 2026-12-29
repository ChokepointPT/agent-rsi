import json,os,subprocess,sys; os.makedirs('out',exist_ok=True)
J=json.load(open('jobs.json'))
for n in range(1,4):
    for k,(f,task) in J.items():
        r=subprocess.run(['python3','../haiku.py',task,f],capture_output=True,text=True); open(f'out/haiku_{k}_{n}.txt','w').write(r.stdout); print(k,n,r.stderr.strip()[-90:],flush=True)
