"""Score eval-v7 (fin7) exactly once with frozen v5.0. Refuses a second run."""
import json, collections, os, subprocess
import stage3
from load_ev7 import load
from eval7_gold import map_gold, gold_label4
from eval7_students import pool
from predict import decide
BASE='/tmp/claude-0/-home-user/aa77a415-88f4-5447-9944-72ee2ba1170f/scratchpad/'
assert subprocess.run(['sha256sum','-c','--quiet','syn/FREEZE-v50.sha256'],cwd=BASE).returncode==0
assert subprocess.run(['sha256sum','-c','--quiet','FREEZE-v50-gold-fin7.sha256']).returncode==0
assert not os.path.exists('ev7-fin7/score.json'), 'fin7 already scored once'
assert stage3.R_VOTE=="no_inel" and stage3.STRICT_RESTRICTING is False
idx=json.load(open('ev7-fin7/index.json')); P=pool()
res=collections.defaultdict(list); detail={}
for c,g in load():
    nid=c['id']; num=idx[nid]['num']; posted=idx[nid]['posted']; expr=map_gold(g['rule'])
    runs=[json.load(open(BASE+f'v50work-fin7-{x}/out/response-{num}.json')) for x in 'AB']
    try: rev=json.load(open(BASE+f'rev-v50-fin7/out/review-{num}.json'))
    except Exception: rev=None
    for s in P:
        gl=gold_label4(expr,s)
        p5,w5=stage3.decide3(runs,rev,c['body'],c['title'],posted,s)
        p2,_=decide(runs,c['body'],c['title'],posted,s)
        res['v50'].append((gl,p5)); res['two_runs'].append((gl,p2))
        detail[f'{nid}|{s["id"]}']=[gl,p5,p2,[list(x) for x in w5]]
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
json.dump({**out,'detail':detail},open('ev7-fin7/score.json','w'),ensure_ascii=False,indent=1)
for k,v in out.items(): print(k,{x:y for x,y in v.items() if x!='confusion'})
for k,(gl,p5,p2,w) in detail.items():
    if gl!=p5: print(' ',k,gl,'->',p5,w)
