// place.map.kakao.com 탭에서 실행 (window.__KS = 카카오 id 목록). 카카오 방문자 후기에서 주차 근거를 모음.
// 가게마다 [좋았던점 '주차' 수, 좋았던점 누른 사람 수, 리뷰 수, 읽은 리뷰 수, [주차 언급 문장...]]
(() => {
  const H = { headers: { pf: 'web' } };
  const snip = t => { const out = []; const s = t.replace(/\s+/g, ' '); let i = -1; while ((i = s.indexOf('주차', i + 1)) >= 0 && out.length < 2) { out.push(s.slice(Math.max(0, i - 40), i + 50)); i += 40 } return out };
  const one = async k => { let r = await fetch('/places/tab/reviews/kakaomap/' + k, H); if (r.status === 404) return null; let j = await r.json();
    const sc = j.score_set || {}; const pc = (sc.strength_counts || []).find(x => x.id === 4)?.count || 0; let rv = j.reviews || []; let pages = 1;
    while (j.has_next && pages < 4 && rv.length) { r = await fetch('/places/tab/reviews/kakaomap/' + k + '?previous_last_review_id=' + rv[rv.length - 1].review_id, H); if (!r.ok) break; j = await r.json(); if (!(j.reviews || []).length) break; rv = rv.concat(j.reviews); pages++ }
    const m = rv.flatMap(x => /주차/.test(x.contents || '') ? snip(x.contents) : []).slice(0, 12);
    return [pc, sc.strength_uv || 0, sc.review_count || 0, rv.length, m] };
  window.__RV = window.__RV || {}; window.__rn = 0; window.__rdone = 0;
  (async () => { const ks = window.__KS; let i = 0;
    const work = async () => { while (i < ks.length) { const k = ks[i++]; if (k in window.__RV) { window.__rn++; continue } for (let t = 0; t < 2; t++) { try { window.__RV[k] = await one(k); break } catch (e) { await new Promise(r => setTimeout(r, 2000)) } } window.__rn++ } };
    await Promise.all([work(), work(), work(), work()]); window.__rdone = 1 })();
  return window.__KS.length;
})()
