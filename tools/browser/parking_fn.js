// 카카오 panel3 응답에서 주차 정보 뽑기 → [상태, 설명]. 상태: y 가게 주차 가능 / near 가게 주차장 없음·근처 주차장 / n 주차 불가 / '' 정보 없음
window.PK = j => {
  const a = j.place_add_info || {}; const f = a.facilities || {};
  const ic = [...(a.store_facility_icons || []), ...(a.ai_mate?.store_facility_icons || [])].map(x => x.text).filter(t => /주차|발렛/.test(t));
  const sp = (a.simple_parking_infos?.texts || []).filter(t => t !== '주차정보').join(', ');
  const ai = (a.ai_mate?.store_infos || []).filter(x => /주차/.test(x.title)).map(x => x.summary).join(' ');
  const all = [sp, ...ic, ai].join(' ');
  const noOwn = /(주차장|주차)\s*(없음|불가)|(자체|전용|매장)\s*주차장\s*없/.test(all);
  const near = /인근|근처|공영|주변/.test(ai);
  const own = /발렛|무료\s*주차|건물.{0,6}주차|(자체|전용)\s*주차장\s*(있|이용|보유)|주차\s*가능|주차장\s*(이용\s*)?가능/.test(sp + ' ' + ai.replace(/(인근|근처|주변)[^,]*/g, ''));
  let st = '';
  if (f.is_parking) st = 'y';
  else if (noOwn) st = near ? 'near' : 'n';
  else if (own) st = 'y';
  else if (near) st = 'near';
  else if (sp || ic.length) st = 'y';
  const txt = (ai || sp || ic.join(', ')).replace(/\s+/g, ' ').trim().slice(0, 140);
  return [st, txt];
};
