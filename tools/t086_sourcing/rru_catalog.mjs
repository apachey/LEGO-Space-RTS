// Existing pinned T084/T086 loader and winding/normal baking, retaining source
// material regions instead of painting over native printed LEGO surfaces.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {bakedCornerOrder} from '../t084_production_pilot/bake_surface.mjs';
const [inputFile,outFile,vendor]=process.argv.slice(2);
const cfg=JSON.parse(fs.readFileSync(inputFile));
for(const [n,h] of Object.entries(cfg.vendorHashes))
 if(crypto.createHash('sha256').update(fs.readFileSync(path.join(vendor,n))).digest('hex')!==h)throw Error('Pinned loader changed '+n);
const {LDrawLoader}=await import(pathToFileURL(path.join(vendor,'examples/jsm/loaders/LDrawLoader.js')));
const {LDrawConditionalLineMaterial}=await import(pathToFileURL(path.join(vendor,'examples/jsm/materials/LDrawConditionalLineMaterial.js')));
const {Vector3,Matrix3}=await import(pathToFileURL(path.join(vendor,'build/three.module.js')));
const dependencies={};
globalThis.ProgressEvent=class {constructor(t,p){Object.assign(this,p)}};
globalThis.fetch=async request=>{
 const u=new URL(typeof request==='string'?request:request.url);
 if(u.hostname!=='t086-offline.invalid')throw Error('Network prohibited');
 const n=decodeURIComponent(u.pathname).slice(1).replaceAll('\\','/').toLowerCase();
 if(n.includes('..'))throw Error('Unsafe path');
 const f=path.join(cfg.official,n);if(!fs.existsSync(f))return new Response('missing',{status:404});
 const b=fs.readFileSync(f),h=crypto.createHash('sha256').update(b).digest('hex');
 if(cfg.expected[n]!==h)throw Error('Unpinned file '+n);
 dependencies[n]={sha256:h};return new Response(b,{status:200});
};
const loader=new LDrawLoader();loader.setConditionalLineMaterial(LDrawConditionalLineMaterial);
loader.setPartsLibraryPath('https://t086-offline.invalid/');await loader.preloadMaterials('https://t086-offline.invalid/LDConfig.ldr');
const moulds={},sourceMoulds={};
for(const file of cfg.moulds){
 const loaded=await new Promise((resolve,reject)=>loader.parse(`0 FILE T086.ldr\n1 16 0 0 0 1 0 0 0 1 0 0 0 1 ${file}.dat\n`,resolve,reject));
 loaded.updateMatrixWorld(true);const colours={};
 loaded.traverse(m=>{
  if(!m.isMesh)return;
  const g=m.geometry,a=g.attributes.position,ns=g.attributes.normal;
  const order=bakedCornerOrder(m.matrixWorld.determinant()),nm=new Matrix3().getNormalMatrix(m.matrixWorld);
  for(let i=0;i<(g.index?.count||a.count);i+=3){
   const group=g.groups.find(x=>i>=x.start&&i<x.start+x.count);
   const material=Array.isArray(m.material)?m.material[group?.materialIndex||0]:m.material;
   const code=String(material.userData.code);
   if(!/^\d+$/.test(code))throw Error('Unknown source material '+code+' in '+file);
   const v=order.map(k=>new Vector3().fromBufferAttribute(a,g.index?g.index.getX(i+k):i+k).applyMatrix4(m.matrixWorld));
   const face=v[1].clone().sub(v[0]).cross(v[2].clone().sub(v[0]));
   if(face.length()<1e-9)continue;face.normalize();
   const bucket=colours[code]??={vertices:[],normals:[],sourceMould:file,sourceColourCode:Number(code)};
   for(let k=0;k<3;k++){
    bucket.vertices.push(...v[k].toArray());
    const normal=ns?new Vector3().fromBufferAttribute(ns,g.index?g.index.getX(i+order[k]):i+order[k]).applyNormalMatrix(nm):face;
    bucket.normals.push(...(normal.dot(face)<0?face:normal).toArray());
   }
  }
 });
 sourceMoulds[file]=[];
 for(const code of Object.keys(colours).sort((a,b)=>Number(a)-Number(b))){
  const key=file+'__c'+code;moulds[key]=colours[code];sourceMoulds[file].push(key);
 }
 if(!sourceMoulds[file].length)throw Error('Empty mould '+file);
 console.log(file,Object.entries(colours).map(([c,b])=>c+':'+b.vertices.length/9).join(','));
}
fs.writeFileSync(outFile,JSON.stringify({schema:'t086-rru-native-material-moulds.v1',moulds,sourceMoulds,dependencies})+'\n');
