import json,sys
from gold_map import map_gold, MAP
g=json.load(open('/home/user/chiron-00b/benchmarks/scholarship/tuning-v2/packet/gold.json'))
def fmt(n):
    if 'kind' in n:
        k=n['kind']; v=n.get('value')
        if k=='unparsed': return '«'+v[:45]+'»'
        if k=='check': return 'C:'+v+(''.join(f',{a}={n[a]}' for a in ('region','years','hours') if a in n))
        ex=''.join(f',{a}={n[a]}' for a in ('op','period','scale','term','as_of') if a in n)
        return f'{k}={v}{ex}'
    op=n['operator']
    if op=='not': return 'NOT('+fmt(n['conditions'][0])+')'
    return op.upper()+'['+' ; '.join(fmt(c) for c in n['conditions'])+']'
used=set()
def walk(n):
    if 'kind' in n:
        if isinstance(n.get('value'),str) and n['value'] in MAP: used.add(n['value'])
    else:
        for c in n['conditions']: walk(c)
for k,r in (g["records"].items() if __name__=="__main__" else []):
    walk(r['expression'])
    if len(sys.argv)<2 or sys.argv[1] in k: print('##',k,'\n',fmt(map_gold(r['expression'])),'\n')
print('unused map keys:',[m for m in MAP if m not in used])
