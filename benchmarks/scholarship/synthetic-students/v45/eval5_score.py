"""Score eval-v5 (fin5) exactly once with frozen v4.5. Refuses a second run."""
import json, collections, sys, os, subprocess
import stage3
from load_ev5 import load
from eval5_gold import map_gold, gold_label4
from eval5_students import pool
from predict import decide
BASE='/tmp/claude-0/-home-user/aa77a415-88f4-5447-9944-72ee2ba1170f/scratchpad/'
assert subprocess.run(['sha256sum','-c','--quiet','FREEZE-v45.sha256'],cwd=BASE).returncode==0 or \
       subprocess.run(['sha256sum','-c','--quiet','syn/FREEZE-v45.sha256'],cwd=BASE).returncode==0
assert subprocess.run(['sha256sum','-c','--quiet','syn/FREEZE-v45-gold-fin5.sha256'],cwd=BASE).returncode==0
assert not os.path.exists('ev5-fin5/score.json'), 'fin5 already scored once'
assert stage3.R_VOTE=="no_inel" and stage3.STRICT_RESTRICTING is False
idx=json.load(open('ev5-fin5/index.json')); P=pool()
res=collections.defaultdict(list); detail={}
for c,g in load():
    nid=c['id']; num=idx[nid]['num']; posted=idx[nid]['posted']; expr=map_gold(g['rule'])
    runs=[json.load(open(BASE+f'v45work-fin5-{x}/out/response-{num}.json')) for x in 'AB']
    try: rev=json.load(open(BASE+f'rev-v45-fin5/out/review-{num}.json'))
    except Exception: rev=None
    for s in P:
        gl=gold_label4(expr,s)
        p5,w5=stage3.decide3(runs,rev,c['body'],c['title'],posted,s)
        stage3.R_VOTE=True; p4,_=stage3.decide3(runs,rev,c['body'],c['title'],posted,s); stage3.R_VOTE="no_inel"
        p2,_=decide(runs,c['body'],c['title'],posted,s)
        res['v45'].append((gl,p5)); res['v44_rvote'].append((gl,p4)); res['two_runs'].append((gl,p2))
        detail[f'{nid}|{s["id"]}']=[gl,p5,p4,p2,[list(x) for x in w5]]
def summ(rows):
    c=collections.Counter(rows)
    return {'accuracy':sum(v for (a,b),v in c.items() if a==b),'pairs':len(rows),
     'false_eligible':sum(v for (a,b),v in c.items() if b=='ELIGIBLE' and a!='ELIGIBLE'),
     'false_ineligible':sum(v for (a,b),v in c.items() if b=='INELIGIBLE' and a!='INELIGIBLE'),
     'false_conditional':sum(v for (a,b),v in c.items() if b=='CONDITIONAL' and a not in('CONDITIONAL','ELIGIBLE')),
     'eligible_hit':[c[('ELIGIBLE','ELIGIBLE')],sum(v for (a,b),v in c.items() if a=='ELIGIBLE')],
     'conditional_hit':[c[('CONDITIONAL','CONDITIONAL')],sum(v for (a,b),v in c.items() if a=='CONDITIONAL')],
     'confusion':{f'{a}->{b}':v for (a,b),v in sorted(c.items())}}
out={k:summ(v) for k,v in res.items()}
json.dump({**out,'detail':detail},open('ev5-fin5/score.json','w'),ensure_ascii=False,indent=1)
for k,v in out.items(): print(k,{x:y for x,y in v.items() if x!='confusion'})
for k,(gl,p5,p4,p2,w) in detail.items():
    if gl!=p5: print(' ',k,gl,'->',p5,w)
