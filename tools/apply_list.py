"""출처 목록(서울미식 100선, 유튜버 영상 등) 반영: python3 apply_list.py list.json YYYY-MM
list.json = {"items": [{"kk": 카카오id, "n": 이름(선택), "tag": "seoul100"|"tube"|..., "by": 유튜버(선택), "vid": 영상제목(선택), "src": 출처링크(선택)}, ...],
             "D": {kakao_id: [H, X, M, [addr, cat, status, lat, lon]]}}   # kakao_details.js 결과
- 이미 있는 가게(kk 같음, 또는 같은 이름이 150m 안): 출처 태그만 붙이고 by/vid는 없을 때만 채움
- 없는 가게: 카카오 정보로 새로 넣음(폐업·좌표 없음·술집 제외). 소개글은 쓰지 않음."""
import json, os, sys, math, re
from pkclass import classify
from kparse import kparse
from cats import kcat, norm, area
T = os.path.dirname(os.path.abspath(__file__))
X = json.load(open(sys.argv[1], encoding='utf8')); ym = sys.argv[2]
D = json.load(open(os.path.join(T, 'places.json'), encoding='utf8'))
byk = {str(p.get('kk')): p for p in D if p.get('kk')}
NONFOOD = re.compile(r'보드|만화|키즈|스터디|애견|PC|노래|당구|볼링|스크린|룸카페|호텔>|숙박|마트|시장>|백화점')
CHAIN = re.compile(r'쿠우쿠우|바이킹스워프|애슐리|빕스|아웃백|스타벅스|투썸|이디야|메가커피|컴포즈|빽다방|파리바게뜨|뚜레쥬르|맥도날드|버거킹|롯데리아|맘스터치|교촌|BBQ|bhc|명륜진사|하남돼지집|새마을식당|역전우동|한신포차|홍콩반점')
def near(p, la, lo): return math.hypot((p['la'] - la) * 111, (p['lo'] - lo) * 88) < 0.15
def sid(n, la, lo):
    s = norm(n) + '|' + f"{la:.3f}|{lo:.3f}"; h = 0
    for ch in s: h = (h * 31 + ord(ch)) & 0xffffffff
    return 'p' + format(h, 'x')
def merge(p, it):
    x = p.setdefault('x', [])
    if it['tag'] not in x: x.append(it['tag'])
    if it.get('by'):
        bs = [b.strip() for b in (p.get('by') or '').split(',') if b.strip()]
        if it['by'] not in bs: bs.append(it['by'])
        p['by'] = ', '.join(bs)
        if not p.get('vid') and it.get('vid'): p['vid'] = it['vid']
    if it.get('src') and not p.get('src'): p['src'] = it['src']
    for f in ('am', 'tel'):
        if it.get(f) and not p.get(f): p[f] = it[f]
tagged, added, skipped = [], [], []
for it in X['items']:
    k = str(it['kk']); d = X['D'].get(k)
    if k in byk: merge(byk[k], it); tagged.append(byk[k]['n']); continue
    if not d: skipped.append((it.get('n') or k) + ' (카카오 응답 없음)'); continue
    H, Xo, M, A = d[:4]; PKI = d[4] if len(d) > 4 else None
    if PKI: PKI = [classify(PKI[0], PKI[1]), PKI[1]]
    if not A or not A[3]: skipped.append((it.get('n') or k) + ' (좌표 없음)'); continue
    if A[2] and A[2] != 'Y': skipped.append((it.get('n') or k) + ' (폐업)'); continue
    la, lo = A[3], A[4]; name = it.get('n') or (A[5] if len(A) > 5 and A[5] else k)
    same = [q for q in D if norm(q['n']) == norm(name) and near(q, la, lo)]
    if same: merge(same[0], it); same[0].setdefault('kk', k); tagged.append(same[0]['n']); continue
    if not it.get('c') and (NONFOOD.search(A[1] or '') or not re.match(r'^(한식|양식|일식|중식|아시아음식|분식|카페|간식|패스트푸드|치킨|술집|뷔페|퓨전요리|샤브샤브|해물,생선|육류,고기|오리|닭요리|도시락|떡볶이|국수|냉면|베이커리|제과)', A[1] or '') or CHAIN.search(name)):
        skipped.append(name + ' (' + (A[1] or '') + ')'); continue
    c, s = (it['c'], it['s']) if it.get('c') else kcat(A[1])
    if c == 'bar' and it['tag'] == 'tube': skipped.append(name + ' (술집)'); continue
    p = {'kk': k, 'id': sid(name, la, lo), 'n': name, 'c': c, 's': s, 'a': area(A[0]), 'addr': A[0], 'la': la, 'lo': lo,
         'x': [it['tag']], 'nc': A[1].split('>')[-1] if A[1] else ''}
    if len(A) > 6 and A[6]: p['tel'] = A[6].split(',')[0].strip()
    for f in ('by', 'vid', 'src', 'am', 'tel'):
        if it.get(f): p[f] = it[f]
    if H and H.replace(',', ''):
        oh, txt = kparse(H)
        if oh: p['oh'] = oh; p['h'] = txt + (' · ' + Xo if Xo else ''); p['hd'] = '카카오맵 ' + ym
    elif Xo: p['kx'] = Xo
    if M: p['m'] = ', '.join(x.replace('~', ' ') for x in M.split(';') if x)
    if PKI and PKI[0]: p['pk'] = PKI[0]
    if PKI and PKI[1]: p['pkt'] = PKI[1]
    D.append(p); byk[k] = p; added.append(name + ' (' + p['a'] + ')')
json.dump(D, open(os.path.join(T, 'places.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(json.dumps({'tagged': len(tagged), 'added': added, 'skipped': skipped, 'total': len(D)}, ensure_ascii=False))
