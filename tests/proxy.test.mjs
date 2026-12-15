import test from 'node:test';
import assert from 'node:assert/strict';
import {proxyRequest} from '../lib/proxy.js';

const env={JERUK_BACKEND_URL:'https://backend.example',JERUK_PROXY_SECRET:'test-only-'.repeat(5)};

test('proxy preserves multipart bytes and secure cookie while replacing forged secret',async()=>{
  const form=new FormData();form.append('file',new Blob([new Uint8Array([0,255,17,200])]),'fruit.jpg');
  const request=new Request('https://dashboard.example/api/analyze?check=1',{
    method:'POST',body:form,headers:{cookie:'jeruk_session=test-session','x-jeruk-proxy-key':'forged',origin:'https://dashboard.example'}
  });
  const original=new Uint8Array(await request.clone().arrayBuffer());
  const response=await proxyRequest(request,env,async(url,options)=>{
    assert.equal(url.href,'https://backend.example/api/analyze?check=1');
    assert.equal(options.headers.get('x-jeruk-proxy-key'),env.JERUK_PROXY_SECRET);
    assert.equal(options.headers.get('cookie'),'jeruk_session=test-session');
    assert.match(options.headers.get('content-type'),/^multipart\/form-data; boundary=/);
    assert.deepEqual(new Uint8Array(options.body),original);
    return new Response('{"ok":true}',{headers:{'content-type':'application/json','set-cookie':'jeruk_session=new; Secure; HttpOnly; SameSite=Strict; Path=/'}});
  });
  assert.equal(response.status,200);
  assert.match(response.headers.get('set-cookie'),/Secure/);
  assert.equal(response.headers.get('cache-control'),'no-store');
  assert.equal(await response.text(),'{"ok":true}');
});

test('proxy rejects oversize data and hides upstream credential-bearing errors',async()=>{
  const request=new Request('https://dashboard.example/api/analyze',{method:'POST',body:'x',headers:{'content-length':'9999999'}});
  assert.equal((await proxyRequest(request,env,()=>assert.fail('must not send'))).status,413);
  const failed=await proxyRequest(new Request('https://dashboard.example/api/status'),env,()=>{throw new Error(env.JERUK_PROXY_SECRET)});
  assert.equal(failed.status,503);
  assert.ok(!(await failed.text()).includes(env.JERUK_PROXY_SECRET));
});
