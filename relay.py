import json,subprocess,os,time
REQ='req.json'; RESP='resp.jsonl'
reqs=json.load(open(REQ)) if os.path.exists(REQ) else []
done=set()
if os.path.exists(RESP):
    for l in open(RESP):
        try: done.add(json.loads(l)['id'])
        except: pass
out=open(RESP,'a')
for r in reqs:
    if r.get('id') in done or r.get('done'): continue
    cmd=['curl','-s','-o','-','-w','\n@@@%{http_code}','--max-time','25','-X',r.get('method','GET')]
    for k,v in (r.get('headers') or {}).items(): cmd+=['-H',f'{k}: {v}']
    if r.get('body') is not None: cmd+=['-d',r['body']]
    cmd.append(r['url'])
    try:
        p=subprocess.run(cmd,capture_output=True,text=True,timeout=30)
        body,_,tail=p.stdout.rpartition('\n@@@')
        rec={'id':r['id'],'code':tail.strip(),'body':body[:120000]}
    except Exception as e:
        rec={'id':r['id'],'code':'err','body':str(e)}
    out.write(json.dumps(rec)+'\n'); out.flush(); done.add(r['id'])
out.close()
