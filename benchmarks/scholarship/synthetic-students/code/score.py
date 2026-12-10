import json, sys
from collections import Counter
from gold_map import map_gold
from judge import label
from students import all_students
from predict import decide
R='/home/user/chiron-00b/benchmarks/scholarship/'
g=json.load(open(R+'tuning-v2/packet/gold.json'))
inp={n['id']:n for n in json.load(open(R+'tuning-v2/packet/inputs.json'))['notices']}
posted=json.load(open(R+'full-document-review/posted-on-tuning-v2.json'))
S=all_students()
import re, glob
RUNDIR=[a.split('=',1)[1] for a in sys.argv if a.startswith('--runs=')]
TASKS='/tmp/claude-0/-home-user/aa77a415-88f4-5447-9944-72ee2ba1170f/scratchpad/exp/fullx/tasks-tune-v3/'
num={re.search(r'NOTICE_ID: (.*)',open(f).read()).group(1):f[-6:-4] for f in glob.glob(TASKS+'task-*.txt')}
def load_runs(nid):
    if RUNDIR:
        out=[]
        for x in 'AB':
            try: out.append(json.load(open(f'{RUNDIR[0]}/v4-{x}/response-{num[nid]}.json')))
            except Exception: out.append(None)
        return out
    return [json.load(open(R+f'full-document-review/responses-tuning-v2/{nid}.{x}.json')) for x in 'AB']
guard = '--noguard' not in sys.argv
rows=[]; detail={}
for nid,rec in g['records'].items():
    gold=map_gold(rec['expression']); n=inp[nid]
    runs=load_runs(nid)
    for s in S:
        gl=label(gold,s)
        pl,why=decide(runs,n['body'],n['title'],posted.get(nid,''),s,guard_restricting=guard)
        rows.append((gl,pl)); detail[(nid,s['id'])]=(gl,pl,why)
c=Counter(rows)
acc=sum(v for (a,b),v in c.items() if a==b)
print('acc',acc,len(rows))
for k,v in sorted(c.items()): print(f'  {k[0]:>18} -> {k[1]:<18} {v}')
fe=[(k,v) for k,v in detail.items() if v[1]=='ELIGIBLE' and v[0]!='ELIGIBLE']
fi=[(k,v) for k,v in detail.items() if v[1]=='INELIGIBLE' and v[0]!='INELIGIBLE']
fc=[(k,v) for k,v in detail.items() if v[1]=='CONDITIONAL' and v[0] not in('CONDITIONAL','ELIGIBLE')]
print('FALSE ELIG',len(fe)); [print('  ',k,v) for k,v in fe[:20]]
print('FALSE INEL',len(fi)); [print('  ',k,v) for k,v in fi[:20]]
print('FALSE COND',len(fc)); [print('  ',k,v) for k,v in fc[:20]]
miss=[(k,v) for k,v in detail.items() if v[0] in('ELIGIBLE','CONDITIONAL') and v[1]!=v[0]]
print('POS MISSES',len(miss)); [print('  ',k,v[0],v[1],v[2]) for k,v in miss[:400]]
