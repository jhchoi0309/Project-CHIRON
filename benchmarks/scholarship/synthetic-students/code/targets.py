import json,sys
sys.argv += []
import score  # noqa  (runs main scoring; we reuse detail)
from students import T, NEAR
d=score.detail
rows=[]
for nid,(t,b) in T.items():
    gt,pt,_=d[(nid,t['id'])]; gb,pb,_=d[(nid,b['id'])]
    rows.append((nid[5:],t['id'],gt,pt,b['id'],gb,pb))
    print(f"{nid[5:28]:24} {t['id']} {gt:12} -> {pt:19} | {b['id']} {gb:11} -> {pb}")
