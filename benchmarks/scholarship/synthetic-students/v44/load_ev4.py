import importlib.util, sys
sys.path.insert(0, '/mnt/project-files/bemyagent/scholarship-gold/recall-v1')
BASE='/mnt/project-files/bemyagent/scholarship-gold/eval-v4/raw/'
SETS={'dev':('w16','w19'),'val':('w17','w20'),'fin':('w18','w21')}
def load(name):
    out=[]
    for w in SETS[name]:
        sp=importlib.util.spec_from_file_location('c4_'+w,BASE+w+'/cases.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        for c in m.INPUTS: out.append((c,m.GOLD[c['id']]))
    return out
