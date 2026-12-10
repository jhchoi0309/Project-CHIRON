import json, os, sys
from load_ev4 import load
from stage3 import questions
S=os.path.join(os.environ['SCHOLARSHIP_WORK'], '')  # 작업 폴더(추출 응답·검토 응답 위치). 저장소에는 없음
name=sys.argv[1]; WORK=os.environ.get('WORK','v45work'); REV=os.environ.get('REV','rev-v45')
d=f'{S}{REV}-{name}/'; os.makedirs(d+'tasks',exist_ok=True); os.makedirs(d+'out',exist_ok=True)
os.system(f'cp {S}v51/rev/prompt.md {d}prompt.md')
idx=json.load(open(f'{S}syn/ev4-{name}/index.json')); nq=0
for c,_ in load(name):
    num=idx[c['id']]['num']; posted=idx[c['id']]['posted']
    rs=[json.load(open(f'{S}{WORK}-{name}-{x}/out/response-{num}.json')) for x in 'AB']
    q=questions(rs,c['body'],c['title'],posted); nq+=len(q)
    t=(f"NOTICE_ID: {c['id']}\nPOSTED_ON: {posted}\nTITLE: {c['title']}\nTREE_A:\n{json.dumps(rs[0].get('rule'),ensure_ascii=False)}\n"
       f"TREE_B:\n{json.dumps(rs[1].get('rule'),ensure_ascii=False)}\nQUESTIONS:\n{json.dumps(q,ensure_ascii=False)}\nBODY:\n{c['body']}\n")
    open(f'{d}tasks/review-{num}.txt','w').write(t)
print(name,'questions',nq)
