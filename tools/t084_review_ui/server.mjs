// Local-only T084 workbench. Existing Three.js and packed MPDs stay read-only.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {isDeepStrictEqual} from 'node:util';
import {commentKey,decisionSnapshot,userComment,labels} from './session.mjs';

const here=path.dirname(fileURLToPath(import.meta.url));
const root=process.env.T084_REVIEW_ROOT||path.resolve(here,'../../..');
const dataDir=process.env.T084_REVIEW_DATA_DIR||here;
const library=path.join(root,'Artifacts/T084-Library-QA/library-viewer');
const data=JSON.parse(fs.readFileSync(path.join(dataDir,'review-data.json')));
const reduction=JSON.parse(fs.readFileSync(path.join(dataDir,'queue-reduction.json')));
if(reduction.input_sha256.review_data!==crypto.createHash('sha256').update(fs.readFileSync(path.join(dataDir,'review-data.json'))).digest('hex'))
 throw Error('stale queue reduction; rerun tools/t084_reduce_review_queue.py');
const isolation=JSON.parse(fs.readFileSync(path.join(dataDir,'isolation-map.json'))).models;
const overridePath=path.join(dataDir,'review-overrides.v1.json');
const partIds=new Set(data.part_cases.map(x=>x.id));
const partCases=new Map(data.part_cases.map(x=>[x.id,x]));
const partGroups=new Map(reduction.part_groups.map(x=>[x.id,x]));
const assemblies=new Map(data.assembly_cases.map(x=>[x.id,x]));
const port=Number(process.env.T084_REVIEW_PORT||8784);
const mime={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8',
 '.mjs':'text/javascript; charset=utf-8','.json':'application/json; charset=utf-8','.png':'image/png','.jpg':'image/jpeg',
 '.dat':'text/plain; charset=utf-8','.ldr':'text/plain; charset=utf-8','.mpd':'text/plain; charset=utf-8',
 '.glb':'model/gltf-binary','.css':'text/css; charset=utf-8','.webp':'image/webp','.gif':'image/gif'};
const assemblyChoices=new Set(['PRODUCTION_UNIT','CREW','SECONDARY_UNIT','INCLUDED_EQUIPMENT',
 'SEPARATE_EQUIPMENT','SOURCE_ARTIFACT','UNSURE']);
const partChoices=new Set(['SOURCE_OFFICIAL','ACCEPTABLE_MODERN_MOLD','WRONG_SINGLE_PART_PROXY',
 'DECORATION_PROXY','COMPOSITE_PROXY','SOURCE_ARTIFACT','UNSURE']);
// Only images explicitly referenced by the existing approved review pages.
// Some accepted pages point outside T083, into earlier Preproduction folders.
const referenceImages=new Set();
for(const row of assemblies.values())for(const target of row.targets){
 if(!target.target)continue;
 const page=path.resolve(root,target.target);if(!page.startsWith(root+path.sep)||!fs.existsSync(page))continue;
 for(const match of fs.readFileSync(page,'utf8').matchAll(/<img\b[^>]*\bsrc\s*=\s*["']([^"']+)["']/gi)){
  try{const url=new URL(match[1],'http://127.0.0.1/repo/'+target.target);
   if(url.origin==='http://127.0.0.1'&&url.pathname.startsWith('/repo/')){
    const rel=decodeURIComponent(url.pathname.slice('/repo/'.length));const file=path.resolve(root,rel);
    if(file.startsWith(root+path.sep)&&/\.(png|jpe?g|webp|gif)$/i.test(file))referenceImages.add('/repo/'+rel);
   }
  }catch{/* malformed references remain unavailable */}
 }
}

function send(res,code,body,type='text/plain; charset=utf-8'){
 res.writeHead(code,{'Content-Type':type,'Cache-Control':'no-store'});res.end(body);
}
function safeFile(base,requested){
 const full=path.resolve(base,'.'+requested);
 return full.startsWith(base+path.sep)?full:null;
}
function readOverrides(){const record=JSON.parse(fs.readFileSync(overridePath));
 if(record.schema!=='t084-human-review-overrides.v1'||record.production_authorized!==false)throw Error('override file schema changed');
 return record;
}
function writeOverrides(record){const temp=overridePath+'.tmp';fs.writeFileSync(temp,JSON.stringify(record,null,2)+'\n');fs.renameSync(temp,overridePath)}
function itemFor(kind,id){
 const row=kind==='assembly'?assemblies.get(id):kind==='part_group'?partGroups.get(id):kind==='part'?partCases.get(id):null;
 if(!row)throw Error('invalid review item');return {kind:kind==='assembly'?'assembly':'part',row};
}
function conflict(){const error=Error('answer changed in another tab');error.status=409;throw error}
function checkExpected(body,item,record){
 if(Object.hasOwn(body,'expected_decisions')&&!isDeepStrictEqual(body.expected_decisions,decisionSnapshot(item,record)))conflict();
 if(Object.hasOwn(body,'expected_comment')&&!isDeepStrictEqual(body.expected_comment,record.review_comments?.[commentKey(item)]??null))conflict();
}
function editComment(decision,text,kind){
 return {...decision,user_comment:text,note:text||JSON.stringify({method:'review_button',kind,choice:decision.choice}),comment_updated_at:new Date().toISOString()};
}
function saveComment(body){
 const item=itemFor(body.kind,body.id);
 if(typeof body.text!=='string'||body.text.length>1200||!Object.hasOwn(body,'expected_decisions')||!Object.hasOwn(body,'expected_comment'))throw Error('invalid comment request');
 const record=readOverrides();checkExpected(body,item,record);
 record.review_comments??={};record.review_comments[commentKey(item)]={text:body.text.trim(),updated_at:new Date().toISOString()};
 const bucket=item.kind==='assembly'?'assembly_decisions':'part_decisions';
 for(const id of Object.keys(decisionSnapshot(item,record)))if(record[bucket][id])record[bucket][id]=editComment(record[bucket][id],body.text.trim(),body.kind);
 record.review_comments[commentKey(item)].comment_snapshot=Object.fromEntries(Object.entries(decisionSnapshot(item,record)).map(([id,d])=>[id,userComment(d)]));
 writeOverrides(record);return record;
}
function saveOverride(body){
 const {kind,id,choice,target,canonical_part,note,case_id,set_scope}=body;
 if(kind==='assembly'){
  const row=assemblies.get(id);
  if(!row||!assemblyChoices.has(choice))throw Error('invalid assembly decision');
  if(target && !row.targets.some(x=>x.id===target))throw Error('invalid T083 target');
  if(['PRODUCTION_UNIT','CREW','SECONDARY_UNIT','INCLUDED_EQUIPMENT'].includes(choice) && !target)
   throw Error('choose a T083 target for included assembly');
 }else if(kind==='part'||kind==='part_group'){
  if(kind==='part_group'&&!partGroups.has(id))throw Error('invalid reusable part group');
  if((kind==='part'&&!partIds.has(id))||!partChoices.has(choice))throw Error('invalid part decision');
  if(['ACCEPTABLE_MODERN_MOLD','WRONG_SINGLE_PART_PROXY','DECORATION_PROXY','COMPOSITE_PROXY'].includes(choice)
      && !/^[a-zA-Z0-9_-]{2,40}$/.test(canonical_part||''))throw Error('canonical part ID required');
 }else throw Error('invalid decision kind');
 if(note!==undefined&&(typeof note!=='string'||note.length>1200))throw Error('note too long');
 const item=itemFor(kind,id),record=readOverrides();
 if(!Object.hasOwn(body,'expected_decisions')||!Object.hasOwn(body,'expected_comment')){
  const error=Error('refresh review page before saving');error.status=428;throw error;
 }
 checkExpected(body,item,record);
 const selectedTarget=['SEPARATE_EQUIPMENT','SOURCE_ARTIFACT','UNSURE'].includes(choice)?null:(target||null);
 const bucket=kind==='assembly'?'assembly_decisions':'part_decisions';
 let ids=[id];
 if(kind==='part_group'){
  const group=partGroups.get(id);
  ids=case_id?[case_id]:group.case_ids;
  if(ids.some(x=>!group.case_ids.includes(x)))throw Error('case is not in reusable group');
  if(group.case_ids.length>1&&!case_id&&['SOURCE_ARTIFACT','COMPOSITE_PROXY'].includes(choice))
   throw Error('artifact/composite decisions require one source case; select a case first');
 }
 if(kind==='part'||kind==='part_group')for(const selectedId of ids){
  const row=partCases.get(selectedId);
  if(choice==='COMPOSITE_PROXY'&&row.finding!=='composite_multi_part_proxy')
   throw Error('composite choice requires an evidenced source proxy cluster');
  if(['SOURCE_ARTIFACT','COMPOSITE_PROXY'].includes(choice) && row.sets.length>1 && !set_scope)
   throw Error('choose one set for source artifact or composite decision');
  if(set_scope&&!row.sets.includes(set_scope))throw Error('set is outside this source case');
  if(['ACCEPTABLE_MODERN_MOLD','WRONG_SINGLE_PART_PROXY','DECORATION_PROXY','COMPOSITE_PROXY'].includes(choice)&&!row.canonical_candidates.includes(canonical_part))
   throw Error('part is not a candidate for this comparison');
 }
 for(const selectedId of ids){
  // An untouched group field must not erase different per-case comments.
  const comment=Object.hasOwn(body,'note')?(note||'').trim():record[bucket][selectedId]?userComment(record[bucket][selectedId]):record.review_comments?.[commentKey(item)]?.text??'';
  const identity=choice==='SOURCE_OFFICIAL'?String(partCases.get(selectedId).source_design_id):
   ['UNSURE','SOURCE_ARTIFACT'].includes(choice)?null:canonical_part||null;
  record[bucket][selectedId]={choice,target:selectedTarget,canonical_part:identity,
   note:comment||JSON.stringify({method:'review_button',kind,choice}),user_comment:comment,
   provenance:{method:'review_button',kind,choice,displayed_choice:labels[choice],presentation_version:2},set_scope:set_scope||null,
   recorded_at:new Date().toISOString(),reusable_group:kind==='part_group'?id:null};
 }
 writeOverrides(record);
 return {saved_case_ids:ids,choice};
}
function isolatedMpd(id,context=false){
 const row=assemblies.get(id);if(!row)throw Error('unknown assembly');
 const map=isolation[row.set];if(!map||map.status!=='PASS')throw Error('complete packed MPD unavailable');
 const source=path.join(root,map.packed_rel);
 const raw=fs.readFileSync(source);
 if(crypto.createHash('sha256').update(raw).digest('hex')!==map.packed_sha256)
  throw Error('packed MPD changed; regenerate isolation map');
 const lines=raw.toString('utf8').split(/\r?\n/);
 const kept=new Set();
 for(const [n,owner] of Object.entries(map.line_to_assembly)){
  if((owner===id)===context)lines[Number(n)]='0 // omitted for exact semantic-assembly review';
  if(owner===id)kept.add(map.line_to_source_part[n]);
 }
 if(kept.size!==row.source_part_count)throw Error(`isolation coverage ${kept.size}/${row.source_part_count}`);
 return lines.join('\n');
}

http.createServer((req,res)=>{
 let url;try{url=new URL(req.url,'http://127.0.0.1')}catch{return send(res,400,'bad URL')}
 if(req.method==='GET'&&url.pathname==='/api/data')return send(res,200,JSON.stringify(data),'application/json');
 if(req.method==='GET'&&url.pathname==='/api/reduction')return send(res,200,JSON.stringify(reduction),'application/json');
 if(req.method==='GET'&&url.pathname==='/api/overrides')return send(res,200,fs.readFileSync(overridePath),'application/json');
 if(req.method==='GET'&&url.pathname==='/api/assembly'){
  try{return send(res,200,isolatedMpd(url.searchParams.get('id'),url.searchParams.get('context')==='1'),'text/plain; charset=utf-8')}
  catch(e){return send(res,422,String(e.message))}
 }
 if(req.method==='POST'&&['/api/override','/api/comment'].includes(url.pathname)){
  if(req.headers.origin!==`http://127.0.0.1:${port}`||
     !String(req.headers['content-type']||'').startsWith('application/json'))
   return send(res,403,'local JSON request required');
  let raw='';req.on('data',chunk=>{raw+=chunk;if(raw.length>65536)req.destroy()});
  req.on('end',()=>{try{const result=url.pathname==='/api/comment'?saveComment(JSON.parse(raw)):saveOverride(JSON.parse(raw));send(res,200,JSON.stringify(result),'application/json')}
   catch(e){send(res,e.status||400,String(e.message))}});return;
 }
 if(req.method!=='GET')return send(res,405,'method not allowed');
 let base=here,requested=url.pathname==='/'?'/index.html':url.pathname;
 let decoded;try{decoded=decodeURIComponent(requested)}catch{return send(res,400,'bad path')}
 if(requested.startsWith('/repo/') &&
    !['/repo/Docs/Development/M85UnitDesign/','/repo/ArtSource/M85/T083/'].some(x=>requested.startsWith(x))&&
    !referenceImages.has(decoded))
  return send(res,403,'only T083 review references are served');
 for(const [prefix,folder] of [['/library/',path.join(library)],['/overlay/',path.join(root,'Artifacts/T084-Library-QA/overlay')],
   ['/vendor/',path.join(library,'vendor')],['/repo/',root]]){
  if(requested.startsWith(prefix)){base=folder;requested=requested.slice(prefix.length-1);break}
 }
 try{requested=decodeURIComponent(requested)}catch{return send(res,400,'bad path')}
 const file=safeFile(base,requested);if(!file)return send(res,403,'outside');
 // Match LDrawLoader's parts→primitives lookup without reporting a recovered
 // primitive as missing. Serve the original library bytes unchanged.
 const overlay=path.join(root,'Artifacts/T084-Library-QA/overlay');
 let served=file;
 if(base===overlay&&!fs.existsSync(served)&&requested.startsWith('/parts/parts/')){
  const subpart=safeFile(overlay,requested.slice('/parts'.length));
  if(subpart&&fs.existsSync(subpart))served=subpart;
 }
 if(base===overlay&&requested.startsWith('/parts/')&&!fs.existsSync(served)){
  const primitive=safeFile(overlay,'/p/'+requested.slice('/parts/'.length));
  if(primitive&&fs.existsSync(primitive))served=primitive;
 }
 fs.readFile(served,(error,bytes)=>{
  if(error)return send(res,404,'missing');
  send(res,200,bytes,mime[path.extname(served).toLowerCase()]||'application/octet-stream');
 });
}).listen(port,'127.0.0.1',()=>console.log(`T084 review workbench http://127.0.0.1:${port}/`));
