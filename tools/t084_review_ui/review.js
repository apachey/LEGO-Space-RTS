import {liveView} from './viewer.js';
import {labels,unitName,makeSession,savedDecision,assemblyQuestion,reviewKind,commentKey,commentInfo,decisionSnapshot,inputWarnings} from './session.mjs';

const $=s=>document.querySelector(s);
const el=(tag,cls,text)=>{const node=document.createElement(tag);if(cls)node.className=cls;if(text!==undefined)node.textContent=text;return node};
const button=(text,click,cls='')=>{const b=el('button',cls,text);b.type='button';b.onclick=click;return b};
const link=(url,text)=>{const a=el('a','',text);a.href=url;a.target='_blank';a.rel='noopener';return a};
const disclosure=(title)=>{const d=el('details');d.append(el('summary','',title));return d};
let data,reduction,overrides,queue=[],index=0,views=[],generation=0,busy=false,noticeTimer;
let mode='short',activeComment=null;
function notify(text){$('#announcement').textContent=text;clearTimeout(noticeTimer);noticeTimer=setTimeout(()=>$('#announcement').textContent='',5000)}
function dispose(){for(const v of views)v.dispose();views=[];generation++}
function progress(){const left=queue.filter(x=>!savedDecision(x,overrides)||inputWarnings(x,overrides).length).length;
 const noun=left%100>=11&&left%100<=14||left%10===0||left%10>=5?'рішень':'рішення';$('#remaining').textContent=`Залишилося ${left} ${noun}`;
 const count=makeSession(reduction,'check',overrides).length;$('#input-check').hidden=!count||mode==='check';
 $('#input-check span').textContent=`Деякі відповіді про деталі потребують уточнення (${count}).`;
}
function name(item){return item.kind==='assembly'?`${item.row.targets.map(unitName).join(' / ')} · частина ${item.row.id.split(':').at(-1)*1+1}`:'Порівняння деталей'}
function populateJump(){const jump=$('#jump');jump.replaceChildren();queue.forEach((item,i)=>{
 const option=el('option','',`${i+1}. ${name(item)}`);option.value=String(i);jump.append(option)});jump.value=String(index)}
function start(selectedMode){mode=selectedMode;queue=makeSession(reduction,mode,overrides);index=0;populateJump();render()}
async function navigate(action){if(busy)return;busy=true;try{if(activeComment&&!await activeComment.flush())return;busy=false;action()}finally{busy=false}}
function move(delta){navigate(()=>{index=Math.max(0,Math.min(queue.length,index+delta));render()})}
function footer(parent){const nav=el('nav','nav');nav.setAttribute('aria-label','Перехід між питаннями');
 const back=button('Назад',()=>move(-1));back.disabled=index===0;
 const answered=savedDecision(queue[index],overrides)&&!inputWarnings(queue[index],overrides).length;
 const next=button((index===queue.length-1?'Завершити':'Далі')+(answered?'':' — пропустити'),()=>move(1));
 next.title=answered?'Перейти до наступного питання':'Пропустити без відповіді. Питання залишиться відкритим.';
 nav.append(back,el('span','progress',`${index+1} з ${queue.length}`),next);parent.append(nav)}
function technical(row){const d=disclosure('Технічні деталі');const pre=el('pre');pre.textContent=JSON.stringify(row,null,2);d.append(pre);return d}
async function reference(row,parent,current){
 if(!row.targets?.length)return;
 const d=disclosure('З чим порівнювати');d.className='reference';parent.append(d);
 const target=row.targets.find(x=>x.id===current)||row.targets[0];
 d.append(el('p','',`Прийнятий вигляд юніта «${unitName(target)}»`));
 const status=el('p','muted','Завантажуємо зображення…');status.setAttribute('role','status');d.append(status);
 const retry=button('Спробувати ще раз',()=>load());retry.hidden=true;d.append(retry);
 let image=null,imageLink=null,request=0;
 // Read only the existing target's image; never embed its developer-facing page.
 async function load(){const token=++request;retry.hidden=true;status.textContent='Завантажуємо зображення…';image?.remove();imageLink?.remove();
 try{if(!target.target)throw Error('no reference');const url=new URL('/repo/'+target.target,location.href),response=await fetch(url);
  if(!response.ok)throw Error('reference unavailable');const doc=new DOMParser().parseFromString(await response.text(),'text/html');if(token!==request)return;
  const source=doc.querySelector('.target img,.image-wrap img,[aria-label="Production Design Target"] img,img');
  if(!source){const pdf=[...doc.querySelectorAll('iframe')].find(x=>x.title.includes(row.set)&&/^https:\/\/www\.lego\.com\/.*\.pdf/.test(x.getAttribute('src')||''));
   if(pdf){status.textContent='Для цього юніта є офіційна інструкція замість окремого зображення.';imageLink=link(pdf.getAttribute('src'),'Відкрити офіційну інструкцію');d.append(imageLink);return}
   throw Error('no image')}const src=new URL(source.getAttribute('src'),url);
  if(!['http:','https:'].includes(src.protocol)&&!/^data:image\/(png|jpeg|webp);base64,/.test(src.href))throw Error('unsupported image');
  image=el('img');image.alt=`Прийнятий вигляд: ${unitName(target)}`;
  image.onload=()=>{if(token!==request)return;status.textContent='';retry.hidden=true};image.onerror=()=>{if(token!==request)return;image.remove();imageLink?.remove();status.textContent='Зображення для порівняння поки недоступне. Можна спробувати ще раз або залишити питання відкритим.';retry.hidden=false};
  d.append(image);image.src=src.href;if(src.protocol!=='data:'){imageLink=link(src.href,'Відкрити зображення більшим');d.append(imageLink)}
 }catch{if(token!==request)return;status.textContent='Зображення для порівняння поки недоступне. Це не заважає відповідати на питання чи додавати коментар.';retry.hidden=false}
 }load();
}
function optionalComment(parent,item){const info=commentInfo(item,overrides),key=commentKey(item),storageKey='t084-comment:'+key;
 const d=disclosure('Додати коментар (необов’язково)');
 const label=el('label','','Коментар до відповіді');const input=el('textarea');input.maxLength=1200;input.placeholder='Наприклад: цей корабель має залишитися пристикованим.';
 input.value=info.text;label.append(input);d.append(label);
 const status=el('p','comment-state',info.text?'Коментар збережено':'');status.setAttribute('role','status');d.append(status);
 d.append(el('p','muted','Зауваження про зайві чи відсутні частини зберігаються разом із відповіддю та потребують окремої перевірки.'));
 if(item.row.case_ids?.length>1)d.append(el('p','muted','Цей коментар стосується всіх однакових порівнянь у цьому питанні.'));
 if(info.mixed){const previous=disclosure('Попередні коментарі збережено окремо');for(const entry of info.entries)if(entry.text){const row=data.part_cases.find(x=>x.id===entry.id);previous.append(el('p','',`Набори ${row?.sets.join(', ')||''}: ${entry.text}`))}d.append(previous)}
 const again=button('Зберегти мій коментар',async()=>{try{const response=await fetch('/api/overrides');if(!response.ok)throw Error('unavailable');overrides=await response.json();
  expectedComment=overrides.review_comments?.[key]??null;expectedDecisions=decisionSnapshot(item,overrides);conflicted=false;saved=null;backup();await flush();
 }catch{status.className='comment-state error';status.textContent='Не вдалося зберегти коментар. Ваш текст збережено тут; спробуйте ще раз.'}});again.hidden=true;d.append(again);parent.append(d);
 let saved=info.text,timer=null,pending=null,conflicted=false;
 let expectedComment=overrides.review_comments?.[key]??null,expectedDecisions=decisionSnapshot(item,overrides);
 const backup=()=>{try{localStorage.setItem(storageKey,JSON.stringify({text:input.value,expectedComment,expectedDecisions}))}catch{/* navigation still waits for server save */}};
 const clearBackup=()=>{try{localStorage.removeItem(storageKey)}catch{}};
 async function flush(){clearTimeout(timer);if(pending){await pending;return flush()}
  if(conflicted)return false;if(input.value===saved){clearBackup();return true}
  const text=input.value;backup();status.className='comment-state';status.textContent='Зберігаємо коментар…';
  pending=(async()=>{try{const response=await fetch('/api/comment',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({kind:reviewKind(item),id:item.row.id,text,expected_comment:expectedComment,expected_decisions:expectedDecisions})});
   if(response.status===409){conflicted=true;throw Error('conflict')}if(!response.ok)throw Error('save failed');
   overrides=await response.json();saved=text;expectedComment=overrides.review_comments?.[key]??null;expectedDecisions=decisionSnapshot(item,overrides);
   if(input.value===text){clearBackup();status.textContent='Коментар збережено';again.hidden=true}else backup();return true;
  }catch{status.className='comment-state error';status.textContent=conflicted?'Коментар або відповідь змінилися в іншій вкладці. Ваш текст збережено тут. Натисніть «Зберегти мій коментар», якщо хочете використати його.':
   'Коментар ще не збережено на сервері. Ваш текст збережено тут; спробуйте ще раз.';again.hidden=false;d.open=true;return false}
  })();const ok=await pending;pending=null;return ok&&input.value!==saved?flush():ok;
 }
 input.oninput=()=>{backup();clearTimeout(timer);if(conflicted){status.textContent='Ваш текст збережено тут. Натисніть «Зберегти мій коментар», щоб використати його після змін в іншій вкладці.';return}
  status.textContent='Зберігаємо коментар…';timer=setTimeout(flush,450)};
 input.onblur=()=>flush();
 try{const recovered=JSON.parse(localStorage.getItem(storageKey)||'null');if(recovered&&recovered.text!==saved){input.value=recovered.text;expectedComment=recovered.expectedComment;expectedDecisions=recovered.expectedDecisions;d.open=true;status.textContent='Відновлено незбережений коментар';timer=setTimeout(flush,450)}else clearBackup()}catch{}
 if(info.text)d.open=true;
 const controller={flush,dispose(){clearTimeout(timer)}};activeComment=controller;return controller;
}
function addDecisions(parent,item,{available=true,target=null,candidate=null,choices=null,scope=null}={}){
 const old=savedDecision(item,overrides),state=el('p','saved',old?`Попередня відповідь: ${labels[old.choice]||'Збережено'}`:'');parent.append(state);
 const helper=el('p','decision-help','Оберіть відповідь — вона збережеться, і відкриється наступне питання.');parent.append(helper);
 const actions=el('div','actions');parent.append(actions);
 for(const message of inputWarnings(item,overrides))parent.append(el('p','warning',message));
 const comment=optionalComment(parent,item);
 const options=choices||(item.kind==='assembly'?['PRODUCTION_UNIT','CREW','SECONDARY_UNIT','INCLUDED_EQUIPMENT','SEPARATE_EQUIPMENT','SOURCE_ARTIFACT','UNSURE']:
  ['ACCEPTABLE_MODERN_MOLD','WRONG_SINGLE_PART_PROXY','SOURCE_OFFICIAL','UNSURE']);
 const actionButtons=[];
 const needsTarget=choice=>['PRODUCTION_UNIT','CREW','SECONDARY_UNIT','INCLUDED_EQUIPMENT'].includes(choice);
 const canChoose=choice=>choice==='UNSURE'||available&&(!needsTarget(choice)||item.kind!=='assembly'||(typeof target==='function'?target():target));
 for(const choice of options){const b=button(labels[choice],async()=>{
  if(busy)return;busy=true;for(const x of actionButtons)x.disabled=true;
  const row=item.row;
  try{if(!await comment.flush())throw Error('comment not saved');const response=await fetch('/api/override',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({
   kind:row.case_ids?'part_group':item.kind,id:row.id,choice,
   target:needsTarget(choice)?(typeof target==='function'?target():target):null,
   canonical_part:typeof candidate==='function'?candidate():candidate,set_scope:scope,
   expected_decisions:decisionSnapshot(item,overrides),expected_comment:overrides.review_comments?.[commentKey(item)]??null
  })});if(response.status===409){overrides=await(await fetch('/api/overrides')).json();busy=false;render();notify('Відповідь змінилась в іншій вкладці. Перегляньте її та оберіть відповідь ще раз.');return}if(!response.ok)throw Error(await response.text());
  overrides=await(await fetch('/api/overrides')).json();notify(`Збережено: ${labels[choice]}. Змінити відповідь можна кнопкою «Назад».`);busy=false;index++;render();
  }catch{busy=false;state.className='error';state.textContent='Відповідь не збережено. Спробуйте ще раз; якщо не виходить, залиште питання відкритим.';
   for(const x of actionButtons)x.disabled=!canChoose(x.dataset.choice)}
 },(choice==='UNSURE'?'uncertain ':'')+(old?.choice===choice?'picked':''));
 if(old?.choice===choice){b.prepend(el('span','selected-mark','✓ '));b.setAttribute('aria-label',labels[choice])}
 b.dataset.choice=choice;b.setAttribute('aria-pressed',String(old?.choice===choice));b.disabled=!canChoose(choice);actions.append(b);actionButtons.push(b)}
 const refresh=()=>{helper.textContent=available?'Оберіть відповідь — вона збережеться, і відкриється наступне питання.':
  'Без повного зображення можна лише обрати «Не впевнений» або пропустити питання. Воно залишиться відкритим.';
  for(const b of actionButtons){b.disabled=busy||!canChoose(b.dataset.choice);b.setAttribute('aria-disabled',String(b.disabled))}};
 refresh();return {setAvailable(value){available=value;refresh()},refresh};
}
function renderAssembly(item,layout){const row=item.row,visualColumn=el('div'),decision=el('section');layout.append(visualColumn,decision);
 const old=savedDecision(item,overrides);let target=row.targets.find(x=>x.id===old?.target)||(row.targets.length===1?row.targets[0]:null);
 const title=el('h1','',target?assemblyQuestion(row,target):'До якого юніта належить ця виділена частина?');title.tabIndex=-1;decision.append(title);
 let targetSelect=null;if(row.targets.length>1){const label=el('label','','Про який юніт ідеться?');targetSelect=el('select');
  const empty=el('option','','Оберіть юніт');empty.value='';targetSelect.append(empty);
  for(const t of row.targets){const o=el('option','',unitName(t));o.value=t.id;targetSelect.append(o)}targetSelect.value=target?.id||'';
  targetSelect.onchange=()=>{target=row.targets.find(x=>x.id===targetSelect.value);title.textContent=target?assemblyQuestion(row,target):'До якого юніта належить ця виділена частина?';actions.refresh();referenceArea.replaceChildren();if(target)reference(row,referenceArea,target.id)};label.append(targetSelect);decision.append(label)}
 const warning=el('p','warning');warning.setAttribute('role','status');warning.hidden=row.preview_ready;warning.textContent='Зображення цієї частини ще не готове. Оберіть «Не впевнений» або пропустіть питання — воно залишиться відкритим.';visualColumn.append(warning);
 if(!row.preview_ready)visualColumn.append(el('div','unavailable-visual','Зображення ще потрібно підготувати'));
 const actions=addDecisions(decision,item,{available:false,target:()=>targetSelect?.value||target?.id});
 const referenceArea=el('div');
 if(row.preview_ready){const visual=el('section','visual'),toolbar=el('div','visual-toolbar');toolbar.append(el('span','visual-label','Зараз перевіряємо лише цю частину'));
  const canvas=el('canvas','canvas');canvas.setAttribute('aria-label','Виділена частина LEGO-моделі. Обертайте мишкою.');
  const reset=button('Повернути ракурс',()=>view.fit()),toggle=button('Показати весь набір',async()=>{
   toggle.disabled=true;try{await view.showContext(!shown);shown=!shown;toggle.textContent=shown?'Показати тільки цю частину':'Показати весь набір';
    toolbar.firstChild.textContent=shown?'Виділена частина — у рамці':'Зараз перевіряємо лише цю частину';toggle.setAttribute('aria-pressed',String(shown))
   }catch{notify('Весь набір поки недоступний. Поточну частину видно окремо.')}finally{toggle.disabled=false}});toggle.setAttribute('aria-pressed','false');
  toolbar.append(toggle,reset);visual.append(toolbar,canvas,el('p','viewer-state','Завантажуємо виділену частину…'));visualColumn.append(visual);
  let shown=false;const token=generation;
  const view=liveView(canvas,`/api/assembly?id=${encodeURIComponent(row.id)}`,{highlight:true,contextUrl:`/api/assembly?id=${encodeURIComponent(row.id)}&context=1`,
   onReady:()=>{if(token===generation)actions.setAvailable(true)},onFailure:()=>{if(token===generation)warning.hidden=false}});views.push(view);
 }
 decision.append(referenceArea);if(target)reference(row,referenceArea,target.id);decision.append(technical(row));
}
function renderPart(item,layout){const row=item.row,left=el('div'),decision=el('section');layout.append(left,decision);
 decision.append(el('h1','',row.finding==='composite_multi_part_proxy'?'Ці кілька деталей замінюють одну справжню LEGO-деталь?':'Це просто сучасна версія тієї самої LEGO-деталі?'));
 const candidates=row.candidate_ldraw||[],old=savedDecision(item,overrides);let candidateFile=candidates.find(x=>x===old?.canonical_part+'.dat')||candidates[0];
 const warning=el('p','warning');warning.setAttribute('role','status');warning.hidden=true;left.append(warning);
 const comparison=el('div','compare');left.append(comparison);
 const panels=['Що зараз є в цифровій моделі','Що, ймовірно, має бути в офіційному наборі'].map(title=>{const panel=el('section','visual');panel.append(el('h2','',title));comparison.append(panel);return panel});
 let candidateSelect=null;if(candidates.length>1){const label=el('label','','Варіант праворуч');candidateSelect=el('select');
  candidates.forEach((value,i)=>{const o=el('option','',`Варіант ${i+1}`);o.value=value;candidateSelect.append(o)});candidateSelect.value=candidateFile;label.append(candidateSelect);decision.append(label)}
 const composite=row.finding==='composite_multi_part_proxy';
 // Set-specific composite choices are deliberately excluded from a reusable group.
 const options=composite?['COMPOSITE_PROXY','UNSURE']:['ACCEPTABLE_MODERN_MOLD','WRONG_SINGLE_PART_PROXY','SOURCE_OFFICIAL','UNSURE'];
 const actions=addDecisions(decision,item,{available:false,candidate:()=>candidateFile?.replace(/\.dat$/,''),
  choices:options,scope:composite&&row.sets.length===1?row.sets[0]:null});
 let pair=[];
 async function loadPair(){for(const v of pair)v.dispose();pair=[];actions.setAvailable(false);warning.hidden=true;
  const paths=[row.source_ldraw,candidateFile];
  // A single library part is not a rendering of a multi-part source cluster.
  // Such deferred questions need real cluster evidence before definite choices.
  const same=paths[0]===paths[1],missing=paths.some(x=>!x),unsupportedComposite=composite;
  if(same||missing||unsupportedComposite){warning.hidden=false;warning.textContent=same?'Обидва зображення показують одну й ту саму цифрову деталь. Цього недостатньо для відповіді — залиште питання відкритим.':
   'Для цього питання поки немає достатніх зображень. Залиште його відкритим.'}
  const token=generation;
  paths.forEach((path,i)=>{panels[i].querySelector('canvas')?.remove();panels[i].querySelector('.viewer-state')?.remove();if(!path)return;
   const canvas=el('canvas','canvas');canvas.setAttribute('aria-label',i?'Ймовірна деталь офіційного набору':'Деталь цифрової моделі');panels[i].append(canvas,el('p','viewer-state','Завантажуємо деталь…'));
   const v=liveView(canvas,'/overlay/parts/'+encodeURIComponent(path),{onFailure:()=>{if(token===generation){warning.hidden=false;warning.textContent='Не вдалося показати обидві деталі повністю. Залиште питання відкритим.'}}});pair.push(v);views.push(v)
  });
  const ownPair=pair;const sizes=await Promise.all(ownPair.map(v=>v.ready));if(token!==generation||ownPair!==pair)return;
  if(sizes.length===2&&sizes.every(x=>x!==null)){const radius=Math.max(...sizes);for(const v of pair)v.setComparisonRadius(radius);
   if(!same&&!unsupportedComposite)actions.setAvailable(true)}
 }
 if(candidateSelect)candidateSelect.onchange=()=>{candidateFile=candidateSelect.value;loadPair()};loadPair();
 left.append(el('p','muted','Показано цифрові зображення деталей. Якщо їх недостатньо для впевненої відповіді, оберіть «Не впевнений».'));decision.append(technical(row));
}
function render(){activeComment?.dispose();activeComment=null;dispose();progress();window.scrollTo(0,0);const main=$('#review');main.replaceChildren();$('#jump').value=String(index);
 if(index>=queue.length){const done=el('section','complete');done.append(el('h1','','Цю сесію завершено'),el('p','','Ваші відповіді збережено. Пропущені питання та відповіді «Не впевнений» залишаються відкритими.'),
  button('Переглянути відповіді',()=>navigate(()=>{index=0;render()})),button('Продовжити інші питання',()=>navigate(()=>{$('#session').value='all';start('all')})));main.append(done);return}
 const item=queue[index];main.append(el('p','eyebrow',item.kind==='assembly'?`LEGO ${item.row.set} · ${item.row.targets.length>1?'Набір для двох юнітів':unitName(item.row.targets[0])}`:'Порівняння LEGO-деталей'));
 const layout=el('div','review-layout');main.append(layout);item.kind==='assembly'?renderAssembly(item,layout):renderPart(item,layout);footer(main);
 // Keyboard focus follows the question without scrolling the large viewport away.
 const heading=main.querySelector('h1');heading.tabIndex=-1;heading.focus({preventScroll:true});
}
try{[data,reduction,overrides]=await Promise.all(['/api/data','/api/reduction','/api/overrides'].map(async url=>{
 const response=await fetch(url);if(!response.ok)throw Error('data unavailable');return response.json()}));
 $('#session').onchange=()=>{const selected=$('#session').value;$('#session').value=mode;navigate(()=>{$('#session').value=selected;start(selected)})};
 $('#input-check button').onclick=()=>navigate(()=>{$('#session').value='check';start('check')});
 $('#jump').onchange=()=>{const selected=Number($('#jump').value);$('#jump').value=String(index);navigate(()=>{index=selected;render()})};start('short');
}catch{$('#review').replaceChildren(el('p','warning','Не вдалося завантажити питання. Оновіть сторінку; ваші попередні відповіді збережені.'))}
