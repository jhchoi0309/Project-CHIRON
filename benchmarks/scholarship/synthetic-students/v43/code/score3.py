import sys,io,contextlib,json,collections
sys.argv.append('--runs=runs')
with contextlib.redirect_stdout(io.StringIO()):
    import score
from gold_map import map_gold
from judge import label
from stage3 import decide3
B='/tmp/claude-0/-home-user/aa77a415-88f4-5447-9944-72ee2ba1170f/scratchpad/rev-tune/out/'
rows=[]; detail={}
for nid,rec in score.g['records'].items():
    gold=map_gold(rec['expression']); n=score.inp[nid]; runs=score.load_runs(nid)
    try: rev=json.load(open(B+f'review-{score.num[nid]}.json'))
    except Exception: rev=None
    for s in score.S:
        gl=label(gold,s); pl,why=decide3(runs,rev,n['body'],n['title'],score.posted.get(nid,''),s)
        rows.append((gl,pl)); detail[(nid,s['id'])]=(gl,pl,why)
c=collections.Counter(rows)
print('acc',sum(v for (a,b),v in c.items() if a==b),len(rows))
for k,v in sorted(c.items()): print(f'  {k[0]:>18} -> {k[1]:<18} {v}')
for name,f in (('FALSE ELIG',lambda g,p:p=='ELIGIBLE' and g!='ELIGIBLE'),('FALSE INEL',lambda g,p:p=='INELIGIBLE' and g!='INELIGIBLE'),('FALSE COND',lambda g,p:p=='CONDITIONAL' and g not in('CONDITIONAL','ELIGIBLE'))):
    bad=[(k,v) for k,v in detail.items() if f(v[0],v[1])]; print(name,len(bad)); [print('  ',k,v) for k,v in bad[:15]]
if '--why' in sys.argv:
    cc=collections.Counter()
    for (nid,sid),(g,p,why) in detail.items():
        if g!=p: cc[(nid,g,p,tuple(f'{l[:4]}:{r}' for l,r in why))]+=1
    for k,v in cc.most_common(25): print(v,k)
