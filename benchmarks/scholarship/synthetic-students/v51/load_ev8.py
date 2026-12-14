import importlib.util, os, sys
# 비공개 평가 원본(정답 포함). 저장소에는 해시만 있고 원본은 프로젝트 파일에 보관.
PRIVATE=os.environ['SCHOLARSHIP_PRIVATE']  # 예: .../bemyagent/scholarship-gold
sys.path.insert(0, os.path.join(PRIVATE,'recall-v1'))
BASE=os.path.join(PRIVATE,'eval-v8','raw','')
SETS={'fin8':('w28','w29')}
def load(name='fin8'):
    out=[]
    for w in SETS[name]:
        sp=importlib.util.spec_from_file_location('c8_'+w,BASE+w+'/cases.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        for c in m.INPUTS: out.append((c,m.GOLD[c['id']]))
    return out
