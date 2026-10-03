import * as THREE from 'three';
import {LDrawLoader} from 'three/addons/loaders/LDrawLoader.js';
import {LDrawConditionalLineMaterial} from 'three/addons/materials/LDrawConditionalLineMaterial.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';

export function liveView(canvas,url,{contextUrl=null,highlight=false,onReady=()=>{},onFailure=()=>{}}={}){
 const renderer=new THREE.WebGLRenderer({canvas,antialias:true});
 renderer.setPixelRatio(Math.min(devicePixelRatio,2));
 const scene=new THREE.Scene();scene.background=new THREE.Color(0xe5ebef);
 scene.add(new THREE.HemisphereLight(0xffffff,0x76818b,2));
 const light=new THREE.DirectionalLight(0xffffff,1.8);light.position.set(1,-2,3);scene.add(light);
 const camera=new THREE.PerspectiveCamera(38,1,.1,100000);camera.up.set(0,-1,0);
 const controls=new OrbitControls(camera,canvas);controls.enableDamping=!matchMedia('(prefers-reduced-motion: reduce)').matches;
 let active=true,frame=0,subject=null,context=null,contextPromise=null,radius=10,box=null,compareRadius=null,outline=null;
 const status=canvas.parentElement.querySelector('.viewer-state');
 const setStatus=text=>{if(active&&status)status.textContent=text};
 const resources=new Set();
 const own=object=>{object.traverse(n=>{if(n.geometry)resources.add(n.geometry);if(n.material)for(const m of [].concat(n.material))resources.add(m)});return object};
 async function load(address){
  const missing=[];const manager=new THREE.LoadingManager();manager.onError=u=>missing.push(u);
  const loader=new LDrawLoader(manager);loader.setConditionalLineMaterial(LDrawConditionalLineMaterial);
  loader.setPartsLibraryPath(new URL('/overlay/',location.href).href);
  await loader.preloadMaterials('/overlay/LDConfig.ldr');
  const object=own(await loader.loadAsync(address));
  if(missing.length)throw Error('incomplete geometry: '+missing.join(', '));
  return object;
 }
 function fit(){
  if(!box||!active)return;
  const center=box.getCenter(new THREE.Vector3());
  const halfFov=THREE.MathUtils.degToRad(camera.fov/2);
  const direction=new THREE.Vector3(1.25,-.85,1.4).normalize();
  const right=new THREE.Vector3().crossVectors(camera.up,direction).normalize();
  const up=new THREE.Vector3().crossVectors(direction,right).normalize();
  const limiting=Math.min(halfFov,Math.atan(Math.tan(halfFov)*camera.aspect));
  let distance=compareRadius?compareRadius*1.12/Math.sin(limiting):0;
  if(!compareRadius)for(const x of [box.min.x,box.max.x])for(const y of [box.min.y,box.max.y])for(const z of [box.min.z,box.max.z]){
   const offset=new THREE.Vector3(x,y,z).sub(center),depth=offset.dot(direction);
   distance=Math.max(distance,depth+Math.abs(offset.dot(up))*1.12/Math.tan(halfFov),
    depth+Math.abs(offset.dot(right))*1.12/(Math.tan(halfFov)*camera.aspect));
  }
  camera.position.copy(center).add(direction.multiplyScalar(distance));
  controls.target.copy(center);camera.near=Math.max(.01,radius/1000);camera.far=Math.max(distance*20,radius*100);
  camera.updateProjectionMatrix();camera.lookAt(center);controls.update();
 }
 function resize(){const w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return;
  renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()}
 const observer=new ResizeObserver(()=>{resize();fit()});observer.observe(canvas);resize();
 function loop(){if(!active)return;controls.update();renderer.render(scene,camera);frame=requestAnimationFrame(loop)}loop();
 const ready=(async()=>{
  try{
   subject=await load(url);if(!active){for(const r of resources)r.dispose();return null}
   box=new THREE.Box3().setFromObject(subject);
   if(box.isEmpty())throw Error('empty geometry');
   radius=Math.max(box.getBoundingSphere(new THREE.Sphere()).radius,1);scene.add(subject);
   if(highlight){outline=new THREE.Box3Helper(box.clone().expandByScalar(radius*.025),0x087b9c);
    outline.material.depthTest=false;outline.renderOrder=100;outline.visible=false;scene.add(own(outline))}
   fit();canvas.dataset.ready='true';setStatus('Перетягніть, щоб обертати. Прокрутіть, щоб наблизити.');onReady();return radius;
  }catch(error){if(active){canvas.dataset.ready='false';canvas.dataset.failure=String(error.message);setStatus('Цю частину поки не вдалося показати повністю. Залиште питання відкритим.');onFailure(error)}return null}
 })();
 return {ready,fit,
  setComparisonRadius(value){compareRadius=value;fit()},
  async showContext(show){
   if(!contextUrl)return;
   if(!show){if(context)context.visible=false;if(outline)outline.visible=false;return}
   if(!contextPromise)contextPromise=(async()=>{
    const object=await load(contextUrl);if(!active)return null;
    object.traverse(n=>{if(!n.material)return;
     n.material=[].concat(n.material).map(m=>{const c=m.clone();resources.add(c);
      if(c.color)c.color.set(0x657580);c.transparent=true;c.opacity=.2;c.depthWrite=false;return c});
     if(n.material.length===1)n.material=n.material[0];n.renderOrder=-1;
    });scene.add(object);context=object;return object;
   })();
   try{await contextPromise;if(context&&active){context.visible=true;if(outline)outline.visible=true}}
   catch{setStatus('Весь набір поки не вдалося показати. Поточна частина залишається видимою.');throw Error('context unavailable')}
  },
  dispose(){active=false;cancelAnimationFrame(frame);observer.disconnect();controls.dispose();
   for(const r of resources)r.dispose();renderer.dispose();renderer.forceContextLoss()}
 };
}
