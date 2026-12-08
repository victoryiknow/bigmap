# 카카오 주차 문구로 주차 상태 다시 판정: y 가게·건물 주차 가능 / near 가게 주차장 없음·근처 주차장 / n 주차 어려움
import re
NO = re.compile(r'(주차장|주차)\s*(없음|불가)|(자체|전용|매장|가게)\s*주차장\s*없|주차\s*공간\s*없')
NEAR = re.compile(r'인근|근처|공영|공용|주변|가까운|민영|도보|바로\s*앞에|유료\s*주차장|\S+\s*주차장\s*이용|역.{0,8}주차장|맞은편|건너편|골목')
OWN = re.compile(r'발렛|무료\s*주차|건물.{0,10}주차|지하\s*주차|(자체|전용)\s*주차장|주차\s*공간|(가게|매장|식당)\s*(앞|옆|뒤)?.{0,8}주차|\d+\s*대|주차\s*가능|주차장\s*(있|이용|보유)')
STRONG = re.compile(r'발렛(?!\s*(불가|없|안))|지하\s*주차장|건물\s*(내|지하)\s*주차|(자체|전용)\s*주차장\s*(있|이용|보유|완비)')
def classify(st, t):
    if not t: return st
    if STRONG.search(t): return 'y'
    if NO.search(t):
        other = [c for c in re.split(r'[,·]', t) if re.search(r'주차|파킹', c) and not NO.search(c)]
        return 'near' if NEAR.search(t) or other else 'n'
    own = [c for c in re.split(r'[,·]', t) if not NEAR.search(c)]
    if any(OWN.search(c) for c in own): return 'y'
    if NEAR.search(t): return 'near'
    return st
