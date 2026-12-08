// place.map.kakao.com 탭에서 parking_fn.js 다음에 실행. 주소 #ks=1,2,3 의 가게들 주차 정보를 모아 bigmap_parking.json 으로 내려받음.
(() => {
  const m = location.hash.match(/ks=([\d,]+)/); window.__KS = m ? m[1].split(',') : (window.__KS || []); history.replaceState(null, '', location.pathname);
  window.__PKD = {}; window.__pn = 0; window.__pdone = 0;
  (async () => { const ks = window.__KS; let i = 0;
    const work = async () => { while (i < ks.length) { const k = ks[i++]; for (let t = 0; t < 2; t++) { try { const r = await fetch('/places/panel3/' + k, { headers: { pf: 'web' } }); if (r.status === 404) { window.__PKD[k] = null; break } const j = await r.json(); window.__PKD[k] = window.PK(j); break } catch (e) { await new Promise(r => setTimeout(r, 1500)) } } window.__pn++ } };
    await Promise.all([work(), work(), work()]);
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(window.__PKD)], { type: 'application/json' })); a.download = 'bigmap_parking.json'; document.body.appendChild(a); a.click(); window.__pdone = 1 })();
  return window.__KS.length;
})()
