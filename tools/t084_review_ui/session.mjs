// Presentation-only queue. Each assembly remains an individual decision.
export const labels={
 PRODUCTION_UNIT:'Це основний юніт',CREW:'Це пілот / персонаж',
 SECONDARY_UNIT:'Це окремий другий юніт',INCLUDED_EQUIPMENT:'Це частина або обладнання цього юніта',
 SEPARATE_EQUIPMENT:'Це окремий предмет / обладнання',SOURCE_ARTIFACT:'Цього не повинно бути у фінальній моделі',
 UNSURE:'Не впевнений',SOURCE_OFFICIAL:'Залишити деталь ліворуч',
 ACCEPTABLE_MODERN_MOLD:'Так, це сучасна версія тієї самої деталі',
 WRONG_SINGLE_PART_PROXY:'Ні, потрібна деталь праворуч',DECORATION_PROXY:'Відрізняється лише малюнок',
 COMPOSITE_PROXY:'Ці деталі замінюють одну справжню деталь'
};
const unitNames={
 mx81_operations_aircraft:'MX-81',mt201_ultra_drill_walker:'MT-201',mobile_mining_platform:'Мобільна видобувна платформа',
 alien_mothership:'Материнський корабель прибульців',excavation_searcher:'Пошуковий крокохід',
 aero_skiff:'Повітряний скіф',loader_dozer:'Бульдозер',tunnel_transport:'Тунельний транспорт',
 solar_explorer:'Сонячний дослідник',etx_alien_infiltrator:'ETX — корабель-трансформер',
 mx71_recon_dropship:'MX-71',etx_alien_strike:'ETX — ударний корабель',mt51_claw_tank:'MT-51',
 mt101_armored_drilling_unit:'MT-101',red_planet_protector:'Захисник Червоної планети',
 recon_mech_rp:'Розвідувальний крокохід',t3_trike:'T3 — трицикл',mx41_switch_fighter:'MX-41'
};
export function unitName(target){return unitNames[target?.id?.split('.').at(-1)]||'цей юніт'}
export function makeSession(reduction,mode='short',overrides=null){
 if(mode==='check')return reduction.part_groups.map(row=>({kind:'part',row})).filter(item=>inputWarnings(item,overrides).length);
 const active=reduction.assembly_cases.filter(x=>x.priority==='BLOCKING_NOW');
 const ready=active.filter(x=>x.preview_ready);
 const sets=[...new Set([...ready].sort((a,b)=>b.source_part_count-a.source_part_count).map(x=>x.set))].slice(0,5);
 const assemblies=mode==='short'?sets.flatMap(sid=>active.filter(x=>x.set===sid).slice(0,3)):
  mode==='all'?active:reduction.assembly_cases.filter(x=>x.priority!=='BLOCKING_NOW');
 const parts=mode==='deferred'?reduction.part_cases.filter(x=>x.priority!=='BLOCKING_NOW'):reduction.part_groups;
 return [...assemblies.map(row=>({kind:'assembly',row})),...parts.map(row=>({kind:'part',row}))];
}
export function savedDecision(item,overrides){
 if(item.kind==='assembly')return overrides.assembly_decisions[item.row.id]||null;
 const entries=(item.row.case_ids||[item.row.id]).map(id=>overrides.part_decisions[id]);
 if(entries.every(x=>x&&x.choice===entries[0].choice&&x.canonical_part===entries[0].canonical_part&&x.target===entries[0].target&&x.set_scope===entries[0].set_scope))return entries[0];
 return null;
}
export function reviewKind(item){return item.row.case_ids?'part_group':item.kind}
export function commentKey(item){return `${reviewKind(item)}:${item.row.id}`}
export function reviewIds(item){return item.row.case_ids||[item.row.id]}
export function decisionSnapshot(item,overrides){
 const bucket=item.kind==='assembly'?overrides.assembly_decisions:overrides.part_decisions;
 return Object.fromEntries(reviewIds(item).map(id=>[id,bucket[id]??null]));
}
export function userComment(decision){return decision?.user_comment??(decision?.provenance?.method==='review_button'?'':decision?.note||'')}
export function commentInfo(item,overrides){
 const entries=Object.entries(decisionSnapshot(item,overrides)).map(([id,d])=>({id,text:userComment(d)}));
 const mixed=entries.some(x=>x.text!==entries[0].text);
 const saved=overrides.review_comments?.[commentKey(item)];
 const current=saved&&(saved.comment_snapshot?entries.every(x=>saved.comment_snapshot[x.id]===x.text):!mixed);
 return {text:current?saved.text:(mixed?'':entries[0].text),mixed,entries};
}
export function inputWarnings(item,overrides){
 const records=Object.values(decisionSnapshot(item,overrides));const warnings=[];
 if(item.row.case_ids&&records.some(Boolean)&&!savedDecision(item,overrides))
  warnings.push('Для цих однакових порівнянь є різні відповіді. Нова відповідь застосовується до всіх них.');
 if(item.kind==='part'&&records.some(d=>d?.choice==='SOURCE_OFFICIAL'&&d.canonical_part&&d.canonical_part!==String(item.row.source_design_id)))
  warnings.push('Ви обрали «Залишити деталь ліворуч», але попередня версія записала іншу деталь. Перевірте зображення й натисніть потрібну відповідь ще раз.');
 return warnings;
}
export function assemblyQuestion(row,target){
 if(row.set==='7644'&&row.id==='7644:source-assembly:4')return 'Ця виділена машина — саме MX-81, який має бути юнітом у грі?';
 return `Що ця виділена частина означає для юніта «${unitName(target)}»?`;
}
