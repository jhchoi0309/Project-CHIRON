import sys, collections
import score
d=score.detail
c=collections.Counter(); per=collections.Counter(); tot=collections.Counter()
for (nid,sid),(g,p,why) in d.items():
    if g!='CONDITIONAL': continue
    tot[nid[5:20]]+=1
    if p=='CONDITIONAL': continue
    key=tuple(sorted(w for _,w in why)) if isinstance(why,list) else why
    c[key]+=1; per[(nid[5:20],key)]+=1
print('gold conditional per notice',dict(tot))
for k,v in c.most_common(): print(v,k)
print()
for k,v in per.most_common(): print(v,k)
