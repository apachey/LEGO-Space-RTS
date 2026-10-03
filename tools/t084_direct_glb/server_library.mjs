// Local-only file host for the existing Three.js Loader and GLTFExporter.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const root=path.dirname(fileURLToPath(import.meta.url));
const port=Number(process.env.T084_PORT||8775);
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8',
 '.mpd':'text/plain; charset=utf-8','.dat':'text/plain; charset=utf-8',
 '.glb':'model/gltf-binary','.json':'application/json','.png':'image/png'};
http.createServer((req,res)=>{
 const url=new URL(req.url,'http://127.0.0.1');
 if(req.method==='POST'&&/^\/output\/[0-9]{4,5}-(?:front|three-quarter|side)\.png$/.test(url.pathname)
    ||req.method==='POST'&&/^\/output\/[0-9]{4,5}-(?:diagnostic\.glb|report\.json|error\.json)$/.test(url.pathname)){
  const target=path.join(root,url.pathname),chunks=[];let size=0;
  req.on('data',c=>{size+=c.length;if(size>250_000_000){res.writeHead(413);res.end();req.destroy()}else chunks.push(c)});
  req.on('end',()=>{try{fs.writeFileSync(target,Buffer.concat(chunks));res.writeHead(200);res.end('saved')}
    catch(e){res.writeHead(500);res.end(String(e))}});return;
 }
 if(req.method!=='GET'){res.writeHead(405);return res.end('method')}
 const file=path.resolve(root,'.'+(url.pathname==='/'?'/library_pass.html':decodeURIComponent(url.pathname)));
 if(!file.startsWith(root+path.sep)){res.writeHead(403);return res.end('outside')}
 fs.readFile(file,(e,b)=>{if(e){res.writeHead(404);return res.end('missing')}
   res.writeHead(200,{'Content-Type':types[path.extname(file).toLowerCase()]||'application/octet-stream'});res.end(b)})
}).listen(port,'127.0.0.1',()=>console.log(`T084 library diagnostic http://127.0.0.1:${port}/`));
