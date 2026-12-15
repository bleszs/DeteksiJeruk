// Local smoke-test adapter for the exact Vercel fetch handler. Never publishes a tunnel.
import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {resolve, extname} from 'node:path';
import {Readable} from 'node:stream';
import {proxyRequest} from '../lib/proxy.js';

const root=resolve('web-dist');
const types={'.html':'text/html; charset=utf-8','.js':'application/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.svg':'image/svg+xml','.woff2':'font/woff2'};
createServer(async(req,res)=>{
  try{
    const url=new URL(req.url,'http://localhost:4173');
    if(url.pathname.startsWith('/api/')){
      const init={method:req.method,headers:req.headers};
      if(req.method==='POST'){init.body=Readable.toWeb(req);init.duplex='half';}
      const response=await proxyRequest(new Request(url,init));
      res.statusCode=response.status;
      for(const [key,value] of response.headers)if(key!=='set-cookie')res.setHeader(key,value);
      const cookies=response.headers.getSetCookie();if(cookies.length)res.setHeader('set-cookie',cookies);
      res.end(Buffer.from(await response.arrayBuffer()));return;
    }
    const file=resolve(root,url.pathname==='/'?'index.html':'.'+url.pathname);
    if(!file.startsWith(root+'/') && !file.startsWith(root+'\\')){res.writeHead(403);res.end();return;}
    const body=await readFile(file);res.setHeader('Content-Type',types[extname(file)]||'application/octet-stream');res.end(body);
  }catch{res.writeHead(503,{'Content-Type':'application/json'});res.end('{"detail":"Preview belum tersedia."}');}
}).listen(4173,'127.0.0.1',()=>console.log('Local cloud-dashboard preview: http://localhost:4173'));
