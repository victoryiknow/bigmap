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

# 후기(블로그·카카오 리뷰) 속 '주차' 문장 하나 판정: 'pos' 가게 주차 가능 / 'neg' 주차 어려움 / 'near' 근처 주차장 / ''
P_NEG = re.compile(r'주차\s*(는|가|도|하기)?\s*(좀|조금|많이|너무|정말|진짜|꽤|매우|살짝|상당히|항상|늘|엄청|다소|좀\s*많이)?\s*(불가|안\s*되|안\s*돼|안됨|힘들|힘듦|어렵|어려|불편|헬|지옥|❌|✖|공간\s*(이|은)?\s*(없|부족)|장\s*(은|이)?\s*(없|X)|할\s*(곳|데|자리)\s*(이|가|은)?\s*(없|마땅|부족)|하기\s*(가|는)?\s*(힘|어려|빡|불편)|X(?![a-zA-Z]))|주차장\s*(은|이)?\s*(없|X)|주차\s*공간\s*(이|은)?\s*없')
P_NEAR = re.compile(r'공영\s*주차|근처\s*(유료\s*)?주차장|인근\s*(유료\s*)?주차장|주변\s*(유료\s*)?주차장|유료\s*주차장\s*(이용|을)|민영\s*주차')
P_POS = re.compile(r'주차\s*(는|도|가|하기)?\s*(도|정말|매우|너무|아주|진짜)?\s*(가능|편|편리|편해|쉬|쉽|넉넉|걱정\s*(없|X|노)|⭕|⭕️|O(?![a-zA-Z])|ok|OK|무료|완비|지원|공간\s*(이|도|은)?\s*(있|넓|넉넉|많|마련|충분))|무료\s*주차|발렛|전용\s*주차장|건물\s*(내|지하)?\s*주차장|지하\s*주차장|가게\s*(앞|옆|뒤)[^.]{0,12}주차|매장\s*(앞|옆|뒤)[^.]{0,12}주차|주차\s*\d+\s*대|\d\s*~?\s*\d*\s*대\s*(정도\s*)?(주차|가능)|주차장\s*(이|도)?\s*(있|넓|넉넉|완비|보유|마련)')
def snip_class(s):
    i = s.find('주차'); w = s[max(0, i - 30): i + 40] if i >= 0 else s
    if P_NEG.search(w): return 'near' if P_NEAR.search(w) else 'neg'
    if P_POS.search(w) and not P_NEAR.search(w):
        if re.search(r'주차.{0,30}(?<!걱정\s)(?<!걱정)(아니라|아닌|않아|않습|않고|없는\s*(형태|편|곳)|정보\s*없|확인된\s*정보)', w): return ''
        return 'pos'
    if P_NEAR.search(w): return 'near'
    return ''

def combine(pk, pkt, rv, bl, key):
    """pk·pkt: 카카오 안내 판정. rv: [주차 좋았던점 수, 좋았던점 누른 수, 리뷰수, 읽은수, 문장들]. bl: [검색결과수, 이름맞은글수, 문장들].
    반환: (최종상태, 근거 dict)"""
    cnt = {'pos': 0, 'neg': 0, 'near': 0}; bcnt = {'pos': 0, 'neg': 0, 'near': 0}; q = {}
    for s in (rv[4] if rv else []):
        c = snip_class(s)
        if c: cnt[c] += 1; q.setdefault(c, s)
    if bl and len(key) >= 3:
        for s in bl[2]:
            c = snip_class(s)
            if c: bcnt[c] += 1; q.setdefault('b' + c, s)
    pc = rv[0] if rv else 0
    pos = cnt['pos'] + bcnt['pos'] + (2 if pc >= 10 else 1 if pc >= 3 else 0)
    neg = cnt['neg'] + bcnt['neg']; near = cnt['near'] + bcnt['near']
    st = pk or ''
    if pos >= 2 and pos >= 2 * max(neg, near): st = 'y'
    elif neg >= 2 and neg >= 2 * pos: st = 'near' if (near or pk == 'near') else 'n'
    elif near >= 2 and near >= 2 * pos and pk != 'y': st = 'near'
    ev = {'pc': pc, 'rp': cnt['pos'], 'rn': cnt['neg'], 'bp': bcnt['pos'], 'bn': bcnt['neg'], 'nr': near}
    conf = (st == 'y' and pos >= 2) or (st in ('n', 'near') and (neg + near) >= 2)
    return st, ev, conf, q

def evidence_text(st, ev):
    """근거 한 줄 (지도에 보여줄 말)"""
    parts = []
    if st == 'y':
        b, r = ev['bp'], ev['rp']
        if b: parts.append(f'블로그 {b}곳')
        if r: parts.append(f'카카오 후기 {r}건')
        s = ('·'.join(parts) + '에서 주차가 된다는 얘기가 나와요.') if parts else ''
        if ev['pc'] >= 3: s += f" 카카오 방문자 {ev['pc']}명이 좋았던 점으로 주차를 골랐어요."
        return s.strip()
    if st in ('n', 'near'):
        b, r = ev['bn'], ev['rn']
        if b: parts.append(f'블로그 {b}곳')
        if r: parts.append(f'카카오 후기 {r}건')
        s = ('·'.join(parts) + '에서 주차가 어렵다는 얘기가 나와요.') if parts else ''
        if ev['nr']: s += f" 근처 공영·유료 주차장을 쓰라는 얘기가 {ev['nr']}번 나와요."
        return s.strip()
    return ''

def clean_quote(s):
    s = re.sub(r'[​ ]+', ' ', s); s = re.sub(r'\*{2,}[-*]*', '', s); s = re.sub(r'\s+', ' ', s).strip()
    i = s.find('주차'); s = s[max(0, i - 25): i + 45].strip(' .,·…')
    return s
