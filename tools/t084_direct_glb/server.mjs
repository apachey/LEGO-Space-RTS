import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=path.dirname(fileURLToPath(import.meta.url));
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.mpd':'text/plain; charset=utf-8','.dat':'text/plain; charset=utf-8','.glb':'model/gltf-binary','.json':'application/json; charset=utf-8'};
http.createServer((req,res)=>{
 const url=new URL(req.url,'http://127.0.0.1');
 if(req.method==='POST' && (url.pathname==='/report'||url.pathname==='/structural-report'||url.pathname==='/diagnostic-report'||url.pathname==='/capture.png'||/^\/output\/(4910-(HoverScout|Station)|7310-MonoJet-diagnostic)\.glb$/.test(url.pathname))){
  const target=url.pathname==='/report'?path.join(root,'logs','browser-report.json'):(url.pathname==='/structural-report'?path.join(root,'logs','structural-report.json'):(url.pathname==='/diagnostic-report'?path.join(root,'logs','diagnostic-report.json'):(url.pathname==='/capture.png'?path.join(root,'output','4910-glb-comparison.png'):path.join(root,url.pathname))));
  const chunks=[];let size=0;req.on('data',c=>{size+=c.length;if(size>15_000_000){res.writeHead(413);res.end();req.destroy()}else chunks.push(c)});
  req.on('end',()=>{try{fs.writeFileSync(target,Buffer.concat(chunks));res.writeHead(200);res.end('saved')}catch(e){res.writeHead(500);res.end(String(e))}});return;
 }
 if(req.method!=='GET'){res.writeHead(405);return res.end('method');}
 const decoded=decodeURIComponent(url.pathname);const file=path.resolve(root,'.'+(decoded==='/'?'/export.html':decoded));
 if(!file.startsWith(root+path.sep)){res.writeHead(403);return res.end('outside');}
 fs.readFile(file,(e,b)=>{if(e){res.writeHead(404);return res.end('missing '+decoded)}res.writeHead(200,{'Content-Type':types[path.extname(file)]||'application/octet-stream'});res.end(b)})
}).listen(Number(process.env.T084_PORT||8767),'127.0.0.1',()=>console.log('T084 direct GLB experiment http://127.0.0.1:'+(process.env.T084_PORT||8767)+'/'));
