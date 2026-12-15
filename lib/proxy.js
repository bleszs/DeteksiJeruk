// The browser only calls its own origin. All backend credentials stay in this function.
const MAX_BODY = 3 * 1024 * 1024 + 65536;

export async function proxyRequest(request, env = process.env, fetcher = fetch) {
  const source = new URL(request.url);
  let backend;
  try { backend = new URL(env.JERUK_BACKEND_URL); } catch {
    return Response.json({detail: 'Alamat backend cloud belum dikonfigurasi.'}, {status: 503});
  }
  if (backend.protocol !== 'https:' || backend.username || backend.password || !env.JERUK_PROXY_SECRET || env.JERUK_PROXY_SECRET.length < 32) {
    return Response.json({detail: 'Konfigurasi koneksi server belum lengkap.'}, {status: 503});
  }
  if (!source.pathname.startsWith('/api/') || /%2f|%5c|\.\./i.test(source.pathname)) {
    return Response.json({detail: 'Jalur API tidak valid.'}, {status: 400});
  }
  if (!['GET', 'POST', 'DELETE'].includes(request.method)) return new Response(null, {status: 405});
  const headers = new Headers();
  for (const name of ['content-type', 'cookie', 'origin']) {
    const value = request.headers.get(name);
    if (value) headers.set(name, value);
  }
  headers.set('x-jeruk-proxy-key', env.JERUK_PROXY_SECRET);
  headers.set('x-jeruk-client-ip', request.headers.get('x-vercel-forwarded-for') || request.headers.get('x-forwarded-for') || 'unknown');
  let body;
  if (request.method === 'POST') {
    if (Number(request.headers.get('content-length') || 0) > MAX_BODY) {
      return Response.json({detail: 'Gambar terlalu besar; maksimal 3 MB.'}, {status: 413});
    }
    const chunks = []; let total = 0;
    if (request.body) {
      const reader = request.body.getReader();
      while (true) {
        const {done, value} = await reader.read();
        if (done) break;
        total += value.byteLength;
        if (total > MAX_BODY) { await reader.cancel(); return Response.json({detail: 'Gambar terlalu besar; maksimal 3 MB.'}, {status: 413}); }
        chunks.push(value);
      }
    }
    body = Buffer.concat(chunks, total);
  }
  try {
    const response = await fetcher(new URL(source.pathname + source.search, backend.origin), {
      method: request.method, headers, body, redirect: 'manual', signal: AbortSignal.timeout(55000)
    });
    const contentType=response.headers.get('content-type') || '';
    if (!contentType.includes('application/json') && !contentType.includes('text/csv')) {
      return Response.json({detail:'Server deteksi sedang aktif kembali atau mengalami gangguan. Tunggu sebentar lalu coba lagi.'},{status:503});
    }
    const resultHeaders = new Headers({'cache-control': 'no-store'});
    for (const name of ['content-type', 'content-disposition']) {
      const value = response.headers.get(name); if (value) resultHeaders.set(name, value);
    }
    for (const cookie of response.headers.getSetCookie()) resultHeaders.append('set-cookie', cookie);
    if (response.status >= 300 && response.status < 400) {
      return Response.json({detail: 'Backend mengalihkan koneksi; periksa alamat deployment.'}, {status: 502});
    }
    return new Response(response.body, {status: response.status, headers: resultHeaders});
  } catch {
    return Response.json({detail: 'Server deteksi belum terjangkau. Periksa internet atau tunggu server aktif kembali.'}, {status: 503});
  }
}
