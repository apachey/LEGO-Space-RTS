// Small local host for the existing Three.js Loader/Exporter diagnostic page.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=path.dirname(fileURLToPath(import.meta.url));
const port=Number(process.env.T084_PORT||8774);
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.mpd':'text/plain; charset=utf-8','.dat':'text/plain; charset=utf-8','.glb':'model/gltf-binary','.json':'application/json','.png':'image/png'};
http.createServer((req,res)=>{
 const url=new URL(req.url,'http://127.0.0.1');
 if(req.method==='POST'&&/^\/output\/(4970|7646)-diagnostic\.(glb|png|json)$/.test(url.pathname)){
  const target=path.join(root,url.pathname),chunks=[];let size=0;
  req.on('data',c=>{size+=c.length;if(size>100_000_000){res.writeHead(413);res.end();req.destroy()}else chunks.push(c)});
  req.on('end',()=>{try{fs.writeFileSync(target,Buffer.concat(chunks));res.writeHead(200);res.end('saved')}catch(e){res.writeHead(500);res.end(String(e))}});return;
 }
 if(req.method!=='GET'){res.writeHead(405);return res.end('method')}
 const file=path.resolve(root,'.'+(url.pathname==='/'?'/batch_diagnostic.html':decodeURIComponent(url.pathname)));
 if(!file.startsWith(root+path.sep)){res.writeHead(403);return res.end('outside')}
 fs.readFile(file,(e,b)=>{if(e){res.writeHead(404);return res.end('missing')};res.writeHead(200,{'Content-Type':types[path.extname(file).toLowerCase()]||'application/octet-stream'});res.end(b)})
}).listen(port,'127.0.0.1',()=>console.log(`T084 diagnostic batch http://127.0.0.1:${port}/`));
