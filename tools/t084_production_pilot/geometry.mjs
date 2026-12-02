// CPU-only official LDrawLoader. Uses the existing preserved Three.js bytes.
// No renderer, downloaded code, package installation or proximity allocation.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {bakedCornerOrder,assertFacing} from './bake_surface.mjs';

const [inputPath, outputPath, vendorPath] = process.argv.slice(2);
const input=JSON.parse(fs.readFileSync(inputPath,'utf8'));
if(input.geometryWorkAuthorized!==true||input.globalProductionAuthorized!==false) throw Error('Missing scoped geometry authorization or illegal global authorization');
if(input.key!=='4910:unit.rock_raiders.hover_scout'){
 const authorization=JSON.parse(fs.readFileSync(new URL('../../Content/Presentation/t084-production-geometry-authorization.json',import.meta.url),'utf8'));
 const readinessBytes=fs.readFileSync(new URL('../../Artifacts/T084-Reconciliation/workbench/dependency-cluster-pass/manifest-readiness.json',import.meta.url));
 if(crypto.createHash('sha256').update(readinessBytes).digest('hex')!==authorization.readinessSha256) throw Error('Readiness changed');
 const stage=JSON.parse(readinessBytes).manifests[input.key];
 if(!authorization.geometryWorkKeys.includes(input.key)||!stage?.ready_for_production_geometry_work||stage.reconciliation_stage!=='RECONCILIATION_COMPLETE'||authorization.globalProductionAuthorized!==false) throw Error('Blocked or unauthorized manifest');
}
const vendorHashes={
 'package.json':'296b459c74ef1c8f8b355ecbbb28cd403510884a1af6ddfea8b6c93306aa288d',
 'build/three.module.js':'9052042d676cb0fdc1ddfefe193053f34b7ac0513a616fdac4535d49987812ea',
 'build/three.core.js':'9edde002b066a9a05676a6127f67735b62baf399bdea529f2f7e31657da769e6',
 'examples/jsm/loaders/LDrawLoader.js':'dbc5877629f24f8a740152cc25b4d2acb1adae698278d4b380338626186451d5',
 'examples/jsm/materials/LDrawConditionalLineMaterial.js':'efc0b194f69d2cb9e364f203754181e28c6dd645604a0b3d282c56c0f0c7fe40'
};
for(const [file,expected] of Object.entries(vendorHashes))
 if(crypto.createHash('sha256').update(fs.readFileSync(path.join(vendorPath,file))).digest('hex')!==expected)
  throw Error('Preserved loader dependency changed: '+file);
const {LDrawLoader}=await import(pathToFileURL(path.join(vendorPath,'examples/jsm/loaders/LDrawLoader.js')));
const {LDrawConditionalLineMaterial}=await import(pathToFileURL(path.join(vendorPath,'examples/jsm/materials/LDrawConditionalLineMaterial.js')));
const {Vector3,Matrix3}=await import(pathToFileURL(path.join(vendorPath,'build/three.module.js')));
const deps={};
globalThis.ProgressEvent=class {constructor(type,props){this.type=type;Object.assign(this,props)}};
// FileLoader uses fetch; map only this private pseudo-host to recorded files.
globalThis.fetch=async request=>{
 const u=new URL(typeof request==='string'?request:request.url);
 if(u.hostname!=='t084-pinned.invalid')throw Error('Network fetch prohibited');
 const n=decodeURIComponent(u.pathname).slice(1).replaceAll('\\','/');
 if(n.includes('..'))throw Error('Unsafe dependency path');
 let file=path.join(input.official,n);
 if(!fs.existsSync(file))file=input.verifiedFallbackFiles[n];
 if(!file||!fs.existsSync(file))return new Response('missing',{status:404});
 const bytes=fs.readFileSync(file),sha=crypto.createHash('sha256').update(bytes).digest('hex');
 const expected=input.expectedDependencies[file];
 if(!expected||expected!==sha)throw Error('Pinned dependency missing from lock or changed: '+file);
 deps[file]={sha256:sha,source:file.startsWith(input.official+path.sep)?'LDRAW_OFFICIAL_2026_08':'PRESERVED_STUDIO_LDD_SHAPE'};
 return new Response(bytes,{status:200});
};
const loader=new LDrawLoader();loader.setConditionalLineMaterial(LDrawConditionalLineMaterial);
loader.setPartsLibraryPath('https://t084-pinned.invalid/');
await loader.preloadMaterials('https://t084-pinned.invalid/LDConfig.ldr');
const parts=[],bakeAudit=[];
for(const p of input.parts){
 const loaded=await new Promise((resolve,reject)=>loader.parse('0 FILE Pilot.ldr\n'+p.row+'\n',resolve,reject));
 loaded.updateMatrixWorld(true);const surfaces=[];
 loaded.traverse(mesh=>{
  if(!mesh.isMesh)return;
  const g=mesh.geometry,a=g.attributes.position,normal=g.attributes.normal;
  const mats=Array.isArray(mesh.material)?mesh.material:[mesh.material];
  const groups=g.groups.length?g.groups:[{start:0,count:g.index?.count||a.count,materialIndex:0}];
  for(const group of groups){
   const mat=mats[group.materialIndex];if(!mat?.color||mat.name==='__DEFAULT')throw Error('Missing material');
   const vertices=[],normals=[];
   const determinant=mesh.matrixWorld.determinant();
   const corners=bakedCornerOrder(determinant);
   const normalMatrix=new Matrix3().getNormalMatrix(mesh.matrixWorld);
   for(let i=group.start;i<group.start+group.count;i+=3){
    for(const corner of corners){
     const j=g.index?g.index.getX(i+corner):i+corner;
     vertices.push(...new Vector3().fromBufferAttribute(a,j).applyMatrix4(mesh.matrixWorld).toArray());
     normals.push(...new Vector3().fromBufferAttribute(normal,j).applyNormalMatrix(normalMatrix).toArray());
    }
   }
   let bfcNormalRepairs=0;
   try { assertFacing(vertices,normals); }
   catch(error){
    // Pinned47844 is BFC CERTIFY CCW. Its thin canopy produces opposed
    // interpolated normals in Loader smoothing. Preserve every certified
    // triangle/vertex and repair only the invalid smooth corner normals.
    if(input.key==='4910:unit.rock_raiders.hover_scout'||p.file!=='47844.dat'||p.normalPolicy!=='BFC_FACE_FOR_OPPOSED_SMOOTH_NORMALS')
     throw Error(p.sourcePart+' '+p.file+' '+mesh.name+' determinant='+determinant+': '+error.message);
    const header=fs.readFileSync(path.join(input.official,'parts/47844.dat'),'utf8');
    if(!header.includes('0 BFC CERTIFY CCW')) throw Error('Uncertified normal fallback');
    for(let j=0;j<vertices.length;j+=9){
     const a=new Vector3(...vertices.slice(j,j+3)),b=new Vector3(...vertices.slice(j+3,j+6)),c=new Vector3(...vertices.slice(j+6,j+9));
     const face=b.sub(a).cross(c.sub(a));
     const average=new Vector3(...normals.slice(j,j+3)).add(new Vector3(...normals.slice(j+3,j+6))).add(new Vector3(...normals.slice(j+6,j+9)));
     if(face.dot(average)<-1e-8){face.normalize();for(let k=0;k<3;k++)normals.splice(j+k*3,3,...face.toArray());bfcNormalRepairs++;}
    }
    assertFacing(vertices,normals);
   }
   bakeAudit.push({sourcePart:p.sourcePart,mesh:mesh.name,worldDeterminant:determinant,
     triangles:vertices.length/9,reorientedTriangles:determinant<0?vertices.length/9:0,bfcNormalRepairs});
   surfaces.push({vertices,normals,colour:mat.name,linearRGBA:[mat.color.r,mat.color.g,mat.color.b,mat.opacity],doubleSided:mat.side===2});
  }
 });
 if(!surfaces.length)throw Error('Empty physical part '+p.sourcePart);
 parts.push({...p,surfaces});
}
fs.writeFileSync(outputPath,JSON.stringify({schema:'t084-4910-official-loader-surfaces.v1',parts,dependencies:deps,bakeAudit},null,2)+'\n');
console.log('PASS: '+parts.length+' scoped source component geometries, official Loader BFC/normals, '+Object.keys(deps).length+' hashed dependencies');
