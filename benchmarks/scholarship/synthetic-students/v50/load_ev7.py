import importlib.util, sys
sys.path.insert(0, '/mnt/project-files/bemyagent/scholarship-gold/recall-v1')
BASE='/mnt/project-files/bemyagent/scholarship-gold/eval-v7/raw/'
SETS={'fin7':('w26','w27')}
def load(name='fin7'):
    out=[]
    for w in SETS[name]:
        sp=importlib.util.spec_from_file_location('c7_'+w,BASE+w+'/cases.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        for c in m.INPUTS: out.append((c,m.GOLD[c['id']]))
    return out
