import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=path.dirname(fileURLToPath(import.meta.url));
const port=Number(process.env.PORT||8791);
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.dat':'text/plain; charset=utf-8','.ldr':'text/plain; charset=utf-8','.png':'image/png','.json':'application/json; charset=utf-8'};
http.createServer((req,res)=>{
 const url=new URL(req.url,'http://127.0.0.1');
 if(req.method==='POST'&&/^\/(capture|report)\/[a-z0-9-]+\.(png|json)$/i.test(url.pathname)){
  const file=path.join(root,url.pathname.startsWith('/capture/')?'captures':'reports',path.basename(url.pathname));
  const chunks=[];let size=0;req.on('data',chunk=>{size+=chunk.length;if(size>16000000)req.destroy();else chunks.push(chunk)});
  req.on('end',()=>{fs.mkdirSync(path.dirname(file),{recursive:true});fs.writeFileSync(file,Buffer.concat(chunks));res.writeHead(200);res.end('ok')});return;
 }
 if(req.method!=='GET'){res.writeHead(405);res.end('method not allowed');return}
 let request;try{request=decodeURIComponent(url.pathname)}catch{res.writeHead(400);res.end('bad path');return}
 const file=path.resolve(root,'.'+(request==='/'?'/index.html':request));
 if(!file.startsWith(root+path.sep)){res.writeHead(403);res.end('outside root');return}
 fs.readFile(file,(error,bytes)=>{if(error){res.writeHead(404);res.end('not found');return}res.writeHead(200,{'Content-Type':types[path.extname(file).toLowerCase()]||'application/octet-stream'});res.end(bytes)});
}).listen(port,'127.0.0.1',()=>console.log(`T084 LDraw QA viewer http://127.0.0.1:${port}/`));
