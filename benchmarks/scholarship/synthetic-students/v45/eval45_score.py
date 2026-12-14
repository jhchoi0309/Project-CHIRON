"""Score one eval-v4 set. dev/val may be run repeatedly while tuning (dev) or
checking (val); fin is scored once after FREEZE-v44 and refuses to run twice."""
import json, collections, sys, os, subprocess
import stage3
from load_ev4 import load
from eval4_gold import map_gold, gold_label4
from eval4_students import pool
from predict import decide
BASE='/tmp/claude-0/-home-user/aa77a415-88f4-5447-9944-72ee2ba1170f/scratchpad/'
name=sys.argv[1]; why='--why' in sys.argv
WORK=os.environ.get('WORK','v45work'); REV=os.environ.get('REV','rev-v45'); TAG=os.environ.get('TAG','v45')
assert name in ('dev','val'), 'eval-v4 fin is used up; final eval is eval-v5'
assert subprocess.run(['sha256sum','-c','--quiet','FREEZE-v45-gold-v4sets.sha256']).returncode==0
idx=json.load(open(f'ev4-{name}/index.json')); P=pool(name)
res=collections.defaultdict(list); detail={}
for c,g in load(name):
    nid=c['id']; num=idx[nid]['num']; posted=idx[nid]['posted']; expr=map_gold(g['rule'])
    runs=[json.load(open(BASE+f'{WORK}-{name}-{x}/out/response-{num}.json')) for x in 'AB']
    try: rev=json.load(open(BASE+f'{REV}-{name}/out/review-{num}.json'))
    except Exception: rev=None
    for s in P:
        gl=gold_label4(expr,s)
        stage3.STRICT_RESTRICTING=False; p4,w4=stage3.decide3(runs,rev,c['body'],c['title'],posted,s)
        stage3.STRICT_RESTRICTING=True; p3,_=stage3.decide3(runs,rev,c['body'],c['title'],posted,s)
        stage3.STRICT_RESTRICTING=False
        p2,_=decide(runs,c['body'],c['title'],posted,s)
        res['v44'].append((gl,p4)); res['v43_rule'].append((gl,p3)); res['two_runs'].append((gl,p2))
        detail[f'{nid}|{s["id"]}']=[gl,p4,p3,p2,[list(x) for x in w4]]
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
json.dump({**out,'detail':detail},open(f'ev4-{name}/score-{TAG}.json','w'),ensure_ascii=False,indent=1)
for k,v in out.items(): print(k,{x:y for x,y in v.items() if x!='confusion'})
if why:
    for k,(gl,p4,p3,p2,w) in detail.items():
        if gl!=p4 and (gl in('ELIGIBLE','CONDITIONAL') or p4 in('ELIGIBLE','CONDITIONAL')): print(' ',k,gl,'->',p4,w)
