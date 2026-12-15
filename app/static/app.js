'use strict';
const $ = id => document.getElementById(id);
const labels = {mentah:'Mentah', setengah_matang:'Setengah matang', matang:'Matang'};
const state = {paired:false, stream:null, photo:null, photoUrl:null, cameraKey:'upload', ready:false,
  busy:false, current:null, calibration:null, marking:false, points:[], page:0, pending:null, generation:0, cameraStarting:false,
  cloudMode:false,maxUploadBytes:5*1024*1024,refreshing:false};
const titles = {measure:['Pengukuran','Ruang pengukuran','Amati warna, ukur buah, catat hasilnya.'],
  dataset:['Koleksi foto','Koleksi foto jeruk','Kumpulkan contoh nyata untuk model yang lebih sesuai.'],
  history:['Riwayat hasil','Riwayat pengukuran','Setiap keputusan tersimpan dan dapat ditelusuri.'],
  guide:['Panduan','Panduan penggunaan','Dari kamera hingga catatan yang dapat dipertanggungjawabkan.']};

function message(text, success=false) {
  const box=$('global-message'); box.textContent=text; box.hidden=!text; box.classList.toggle('success',success);
}
async function api(path, options={}) {
  let response;
  try { response=await fetch(path,{credentials:'same-origin',...options}); }
  catch { throw new Error(state.cloudMode?'Server tidak terjangkau. Periksa internet; server gratis dapat memerlukan waktu untuk aktif kembali.':'Laptop tidak terjangkau. Periksa sambungan HP ke laptop, lalu hubungkan kembali.'); }
  if (!response.ok) {
    const data=await response.json().catch(()=>({}));
    if(response.status===401){state.paired=false; $('pairing-panel').hidden=false; updateControls();}
    throw new Error(typeof data.detail==='string'?data.detail:`Permintaan gagal (${response.status}). Periksa isian atau koneksi.`);
  }
  return response.json();
}
function jsonBody(data){return {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)};}
function updateControls(){
  const hasFrame=!!(state.photo || (state.stream && $('video').videoWidth));
  $('analyze-button').disabled=!state.paired || !hasFrame || state.busy;
  // Camera preview is local to the browser. Login is required only for server analysis and saving.
  $('start-camera').disabled=!!state.stream || state.cameraStarting;
  $('analyze-button').textContent=state.paired?'Analisis foto':'Masuk untuk analisis';
  $('camera-access-hint').hidden=state.paired;
  $('stop-camera').disabled=!state.stream;
  $('auto-mode').disabled=!state.paired || !state.ready || !state.stream;
  $('mark-reference').disabled=!state.paired || !hasFrame;
  $('commit-button').disabled=!state.paired || !state.current?.ready_to_commit || state.busy;
}
function setModel(model){
  state.ready=model.ready;
  $('model-badge').textContent=model.ready?'Checkpoint siap':'Belum dilatih';
  $('model-message').textContent=model.ready?`Model tiga kelas aktif · ${model.version}. Validasi pada jeruk sendiri tetap diperlukan.`:model.reason;
  updateControls();
}
async function refresh(){
  if(!state.paired || state.refreshing)return;
  state.refreshing=true;
  try{
    const data=await api('/api/status');
    setModel(data.model); state.calibration=data.calibration;
    for(const name of Object.keys(labels)){
      $(`count-${name}`).textContent=data.summary.counts[name];
      $(`capture-count-${name}`).textContent=`${data.captures[name]} foto`;
    }
    $('calibration-badge').textContent=data.calibration?'Acuan tersimpan':'Belum diatur';
    $('diameter-help').textContent=data.calibration?
      'Acuan tersimpan. Diameter tetap kosong jika posisi kamera, resolusi, atau batas kulit buah tidak valid.':
      'Diameter cm memerlukan kalibrasi. Blynk V3 juga menunggu hasil buah yang sudah terukur dan dicatat.';
    $('rejection-count').textContent=`Tidak terklasifikasi: ${data.summary.counts.tolak} catatan`;
    const cloud=data.cloud;
    $('cloud-footer').textContent=!cloud.configured?'Blynk belum dikonfigurasi':cloud.status==='synced'?
      `Blynk tersinkron · ${data.summary.pending} catatan menunggu`:cloud.error?
      `${cloud.error} ${data.summary.pending} catatan menunggu.`:data.summary.total===0?
      'Blynk terkonfigurasi · menunggu hasil pertama':
      `Blynk menunggu · ${data.summary.pending} catatan lokal`;
    $('server-status').textContent=state.cloudMode?'Terhubung ke server':'Terhubung ke laptop'; $('server-dot').className='dot online';
    if(!$('view-history').hidden)await loadHistory();
  }catch(error){$('server-status').textContent='Koneksi terputus';$('server-dot').className='dot error';$('auto-mode').checked=false;message(error.message);}
  finally{state.refreshing=false;}
}
async function initialize(){
  try{const health=await api('/api/health');state.cloudMode=health.auth_mode==='access_code';state.maxUploadBytes=health.max_upload_bytes||state.maxUploadBytes;
    if(state.cloudMode){
      const input=$('pair-code');input.type='password';input.removeAttribute('pattern');input.removeAttribute('inputmode');input.maxLength=128;input.minLength=16;input.placeholder='Kode akses kelompok';input.autocomplete='current-password';
      $('pairing-help').textContent='Masukkan kode akses kelompok untuk memakai kamera dan melihat catatan. Kode diberikan oleh pengelola proyek.';
      document.querySelector('#pairing-panel h2').textContent='Masuk ke JerukDeteksi';
      document.querySelector('label[for="pair-code"]').textContent='Kode akses kelompok';
      document.querySelector('#pair-form button').textContent='Masuk';
      const datasetPanels=document.querySelectorAll('#view-dataset .padded');
      datasetPanels[0].querySelector('p').textContent='Tambahkan foto dari kamera demo. Gambar disimpan pada bucket cloud privat dengan label manual; bounding box tetap perlu ditinjau sebelum training.';
      datasetPanels[1].querySelector('h2').textContent='Koleksi cloud';
      const guideSteps=document.querySelectorAll('.guide-steps li');
      guideSteps[0].querySelector('h3').textContent='Masuk melalui dashboard HTTPS';
      guideSteps[0].querySelector('p').textContent='Buka alamat dashboard di Android, masukkan kode akses kelompok, lalu izinkan kamera. Laptop tidak perlu menjadi server.';
      guideSteps[1].querySelector('h3').textContent='Periksa model tiga kelas';
      guideSteps[1].querySelector('p').textContent='Status model terlihat pada Pengukuran. Model dilatih melalui notebook eksperimen, kemudian dipasang pada server untuk membaca gambar kamera.';
      const connectionParagraphs=document.querySelectorAll('#view-guide .guide-layout > section:nth-child(2) > p');
      connectionParagraphs[0].textContent='Server aplikasi mengirim hasil dan penghitung ke Blynk. Token disimpan pada server dan tidak ditampilkan di halaman ini.';
      connectionParagraphs[1].textContent='Deteksi cloud memerlukan internet. Jika sambungan putus, tidak ada inferensi atau catatan baru. Hasil yang sudah tersimpan tetap ada di database cloud.';
    }
    setModel(health.model); $('server-status').textContent=state.cloudMode?'Server tersedia':'Laptop tersedia';$('server-dot').className='dot online';}
  catch(error){message(error.message);$('server-status').textContent=state.cloudMode?'Server tidak terjangkau':'Laptop tidak terjangkau';return;}
  try{
    await api('/api/status'); state.paired=true; $('pairing-panel').hidden=true; await refresh();
  }catch{
    // Pairing code is only available through localhost on the laptop.
    if(!state.cloudMode)try{const response=await fetch('/api/local-pairing');if(response.ok){const data=await response.json();$('local-code').textContent=`Kode perangkat: ${data.code}`;$('local-code').hidden=false;$('pair-code').value=data.code;$('pairing-help').textContent='Gunakan kode ini di HP. Klik Hubungkan untuk memakai laptop ini.';}}catch{}
  }
  updateControls();
}
$('pair-form').addEventListener('submit',async event=>{
  event.preventDefault();const button=event.submitter;button.disabled=true;
  try{await api(state.cloudMode?'/api/login':'/api/pair',jsonBody(state.cloudMode?{access_code:$('pair-code').value}:{code:$('pair-code').value}));$('pair-code').value='';state.paired=true;updateControls();$('pairing-panel').hidden=true;const confirmation=state.cloudMode?'Berhasil masuk. Aktifkan kamera atau pilih foto.':'Perangkat terhubung. Aktifkan kamera atau pilih foto.';message(confirmation,true);setTimeout(()=>{const box=$('global-message');if(box.textContent===confirmation)box.hidden=true;},4500);await refresh();}
  catch(error){message(error.message);}finally{button.disabled=false;updateControls();}
});
document.querySelectorAll('[data-view]').forEach(button=>button.addEventListener('click',()=>{
  const view=button.dataset.view;
  document.querySelectorAll('.view').forEach(section=>section.hidden=section.id!==`view-${view}`);
  document.querySelectorAll('[data-view]').forEach(b=>{b.classList.toggle('active',b===button);if(b===button)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current');});
  [$('page-name').textContent,$('page-title').textContent,$('page-subtitle').textContent]=titles[view];
  if(view==='history' && state.paired)loadHistory().catch(error=>message(error.message));
}));
function clearResult(){
  state.current=null;
  for(const id of ['result-confidence','result-rgb','result-diameter','result-size'])$(id).textContent='—';
  $('result-icon').textContent='—';$('result-dot').className='dot neutral';
  $('result-class').textContent='Belum ada pengukuran';$('result-message').textContent='Hasil akan muncul setelah gambar dianalisis.';
  updateControls();
}
function stopCamera(){
  state.generation++;
  if(state.stream)state.stream.getTracks().forEach(track=>track.stop());
  state.stream=null;$('video').srcObject=null;$('video').hidden=true;$('auto-mode').checked=false;
  $('camera-status').textContent='Kamera dihentikan';
  if(!state.photo){$('camera-empty').hidden=false;$('roi').hidden=true;$('viewport').classList.remove('has-image');}
  updateControls();
}
$('start-camera').addEventListener('click',async()=>{
  if(!window.isSecureContext || !navigator.mediaDevices?.getUserMedia){message(state.cloudMode?'Kamera memerlukan HTTPS. Gunakan alamat HTTPS dashboard dan izinkan akses kamera.':'Kamera memerlukan HTTPS yang dipercaya HP. Buka alamat HTTPS dari laptop; panduan tersedia pada tab Panduan.');return;}
  if(state.cameraStarting)return;
  const generation=++state.generation;state.cameraStarting=true;updateControls();
  try{
    const stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:'environment'},width:{ideal:1280},height:{ideal:960}},audio:false});
    if(generation!==state.generation || document.hidden){stream.getTracks().forEach(track=>track.stop());return;}
    state.stream=stream;
    const settings=state.stream.getVideoTracks()[0].getSettings();
    state.cameraKey=`camera:${settings.deviceId||'default'}:${settings.zoom||1}`.slice(0,100);
    state.photo=null;if(state.photoUrl)URL.revokeObjectURL(state.photoUrl);state.photoUrl=null;
    $('uploaded-image').hidden=true;$('video').hidden=false;$('video').srcObject=state.stream;
    await $('video').play();$('camera-empty').hidden=true;$('roi').hidden=false;
    $('viewport').classList.add('has-image');$('camera-status').textContent='Kamera aktif';$('frame-label').textContent='Kamera langsung';
    $('frame-size').textContent=`${$('video').videoWidth} × ${$('video').videoHeight}`;
    clearResult();message(state.paired?'Kamera aktif. Jaga posisi HP dan cahaya tetap.':'Kamera aktif. Masuk dengan kode akses untuk menganalisis dan mencatat hasil.',true);updateControls();
  }catch(error){stopCamera();const reasons={NotAllowedError:'Izin kamera ditolak. Di browser, buka pengaturan situs untuk alamat ini, izinkan Kamera, lalu muat ulang halaman.',NotFoundError:'Tidak ada kamera yang terdeteksi. Hubungkan kamera atau coba perangkat lain.',NotReadableError:'Kamera sedang dipakai aplikasi lain atau diblokir sistem. Tutup aplikasi kamera/rapat, lalu coba lagi.',OverconstrainedError:'Resolusi kamera tidak tersedia. Coba kamera lain atau pilih foto.'};message(reasons[error.name]||'Kamera belum bisa dibuka. Coba browser Chrome/Edge biasa, periksa izin situs, atau pilih foto.');}
  finally{state.cameraStarting=false;updateControls();}
});
$('stop-camera').addEventListener('click',stopCamera);
$('calibration-shortcut').addEventListener('click',()=>{const details=$('calibration-panel');details.open=true;});
$('choose-file').addEventListener('click',()=>$('image-file').click());
async function showPhoto(blob,key=`upload:${crypto.randomUUID()}`){
  stopCamera();state.photo=blob;state.cameraKey=key;state.marking=false;state.points=[];
  if(state.photoUrl)URL.revokeObjectURL(state.photoUrl);
  state.photoUrl=URL.createObjectURL(blob);const image=$('uploaded-image');image.src=state.photoUrl;await image.decode();
  image.hidden=false;$('camera-empty').hidden=true;$('roi').hidden=false;$('viewport').classList.add('has-image');
  $('camera-status').textContent='Foto siap dianalisis';$('frame-label').textContent='Gambar diam';
  $('frame-size').textContent=`${image.naturalWidth} × ${image.naturalHeight}`;
  clearResult();drawOverlay();updateControls();
}
$('image-file').addEventListener('change',async event=>{
  const file=event.target.files[0];if(!file)return;
  if(file.size>state.maxUploadBytes){message(`Ukuran foto maksimal ${Math.floor(state.maxUploadBytes/1024/1024)} MB. Pilih foto yang lebih kecil.`);return;}
  try{await showPhoto(file);message('Foto siap. Klik Analisis foto; model tiga kelas diperlukan untuk hasil prediksi.',true);}catch{message('Foto gagal dibaca. Gunakan JPG, PNG, atau WebP.');}
  event.target.value='';
});
async function frame(){
  if(state.photo)return state.photo;
  const video=$('video');if(!state.stream || !video.videoWidth)throw new Error('Aktifkan kamera atau pilih foto terlebih dahulu.');
  const canvas=$('capture-canvas');const ratio=Math.min(1,1280/video.videoWidth);
  canvas.width=Math.round(video.videoWidth*ratio);canvas.height=Math.round(video.videoHeight*ratio);
  canvas.getContext('2d').drawImage(video,0,0,canvas.width,canvas.height);
  return new Promise((resolve,reject)=>canvas.toBlob(blob=>blob?resolve(blob):reject(new Error('Gambar kamera belum siap.')),'image/jpeg',.9));
}
function geometry(){
  if(state.photo)return `${state.cameraKey}:${$('uploaded-image').naturalWidth}x${$('uploaded-image').naturalHeight}`;
  const video=$('video');const ratio=Math.min(1,1280/video.videoWidth);
  return `${state.cameraKey}:${Math.round(video.videoWidth*ratio)}x${Math.round(video.videoHeight*ratio)}`;
}
async function analyze(){
  if(state.busy || !state.paired)return;
  state.busy=true;const generation=state.generation,cameraKey=state.cameraKey;updateControls();
  try{
    const image=await frame();if(generation!==state.generation)return;
    const data=new FormData();data.append('file',image,'frame.jpg');data.append('camera_key',cameraKey);data.append('captured_at',new Date().toISOString());
    const result=await api('/api/analyze',{method:'POST',body:data});
    if(generation!==state.generation)return;
    clearResult();state.current=result;
    if(['detected','rejected'].includes(result.status)){
      $('result-class').textContent=labels[result.class_name]||'Tidak terklasifikasi';$('result-icon').textContent='Y';$('result-dot').className=result.status==='rejected'?'dot error':'dot online';
      $('result-message').textContent=result.ready_to_commit?'Hasil stabil. Siap dicatat.':`Menunggu kestabilan · ${result.stable_frames} frame teramati.`;
      if(result.status==='rejected')$('result-message').textContent='Confidence di bawah ambang. Dicatat sebagai tolak jika sudah stabil.';
      $('result-confidence').textContent=`${(result.confidence*100).toFixed(1)}%`;
      $('result-rgb').textContent=result.rgb_mean?result.rgb_mean.join(' / '):'Tidak tersedia';
      $('result-diameter').textContent=result.diameter_cm===null?'Tidak tersedia':`${result.diameter_cm.toFixed(2)} cm`;
      $('result-size').textContent=result.size_class||'—';
      $('camera-guidance').textContent=result.measurement_reason;
      drawOverlay(result.bbox);
    }else{
      $('result-class').textContent={model_not_ready:'Model belum siap',no_object:'Area belum siap',wait_removal:'Angkat jeruk terlebih dahulu',multiple_objects:'Lebih dari satu objek'}[result.status]||'Belum terklasifikasi';
      $('result-message').textContent=result.message;drawOverlay();
    }
    if(result.ready_to_commit && $('auto-mode').checked)await commit(result);
  }catch(error){if(generation===state.generation){$('auto-mode').checked=false;clearResult();drawOverlay();message(error.message);}}
  finally{state.busy=false;updateControls();}
}
$('analyze-button').addEventListener('click',async()=>{
  // Still photos use the same stability gate as live frames; no fabricated model result.
  for(let i=0;i<3;i++){
    await analyze();
    if(!state.current || !['detected','rejected'].includes(state.current.status) || state.current.ready_to_commit)break;
    await new Promise(resolve=>setTimeout(resolve,400));
  }
});
async function commit(result){
  if(!state.pending || state.pending.analysis_id!==result.analysis_id){state.pending={analysis_id:result.analysis_id,event_id:crypto.randomUUID()};sessionStorage.setItem('jeruk_pending',JSON.stringify(state.pending));}
  const event=await api('/api/events',jsonBody(state.pending));state.pending=null;sessionStorage.removeItem('jeruk_pending');
  state.current=null;$('result-message').textContent='Tersimpan. Angkat jeruk hingga area kosong sebelum buah berikutnya.';
  $('simulation-message').textContent=event.virtual_bin==='tolak'?'Simulasi: hasil ditolak; tidak ada sudut servo untuk kategori ini.':`Simulasi: ${labels[event.class_name]} → wadah ${labels[event.virtual_bin].toLowerCase()} · sudut ${event.simulated_servo_angle_deg}°.`;
  const bin=document.querySelector(`[data-bin="${event.virtual_bin}"]`);if(bin){bin.classList.add('highlight');setTimeout(()=>bin.classList.remove('highlight'),2200);}
  message(state.cloudMode?'Hasil tersimpan di database cloud. Status pengiriman Blynk terlihat di bawah.':'Hasil tersimpan di laptop. Status pengiriman Blynk terlihat di bawah.',true);await refresh();updateControls();
}
$('commit-button').addEventListener('click',async()=>{if(!state.current?.ready_to_commit)return;state.busy=true;updateControls();try{await commit(state.current);}catch(error){message(`${error.message} Jika respons terputus, coba tombol ini lagi untuk ID catatan yang sama.`);}finally{state.busy=false;updateControls();}});
function dimensions(){const img=$('uploaded-image'),video=$('video');return state.photo?[img.naturalWidth,img.naturalHeight]:[video.videoWidth,video.videoHeight];}
function drawOverlay(bbox){
  const canvas=$('overlay'),rect=$('viewport').getBoundingClientRect();canvas.width=rect.width*devicePixelRatio;canvas.height=rect.height*devicePixelRatio;
  const ctx=canvas.getContext('2d');ctx.scale(devicePixelRatio,devicePixelRatio);ctx.clearRect(0,0,rect.width,rect.height);
  let [w,h]=dimensions();if(!w || !h)return;const scale=Math.min(rect.width/w,rect.height/h),ox=(rect.width-w*scale)/2,oy=(rect.height-h*scale)/2;
  if(bbox){const modelScale=w/state.current.image_width;ctx.strokeStyle='#dcf0a4';ctx.lineWidth=2;ctx.strokeRect(ox+bbox[0]*modelScale*scale,oy+bbox[1]*modelScale*scale,(bbox[2]-bbox[0])*modelScale*scale,(bbox[3]-bbox[1])*modelScale*scale);}
  if(state.points.length){ctx.strokeStyle='#f1bd74';ctx.fillStyle='#f1bd74';ctx.lineWidth=3;state.points.forEach(p=>{ctx.beginPath();ctx.arc(ox+p[0]*scale,oy+p[1]*scale,5,0,Math.PI*2);ctx.fill();});if(state.points.length===2){ctx.beginPath();ctx.moveTo(ox+state.points[0][0]*scale,oy+state.points[0][1]*scale);ctx.lineTo(ox+state.points[1][0]*scale,oy+state.points[1][1]*scale);ctx.stroke();}}
}
$('mark-reference').addEventListener('click',async()=>{
  try{if(state.stream){const key=state.cameraKey;await showPhoto(await frame(),key);}
    state.marking=true;state.points=[];['reference-x1','reference-y1','reference-x2','reference-y2'].forEach(id=>$(id).value='');$('viewport').classList.add('calibrating');$('roi').hidden=true;
    $('reference-status').textContent='Klik dua ujung acuan pada foto. Aktifkan kamera kembali setelah menyimpan.';drawOverlay();
  }catch(error){message(error.message);}
});
$('overlay').addEventListener('click',event=>{
  if(!state.marking)return;const rect=$('overlay').getBoundingClientRect();const [w,h]=dimensions();const scale=Math.min(rect.width/w,rect.height/h),ox=(rect.width-w*scale)/2,oy=(rect.height-h*scale)/2;
  const x=(event.clientX-rect.left-ox)/scale,y=(event.clientY-rect.top-oy)/scale;if(x<0||y<0||x>w||y>h)return;
  state.points.push([x,y]);if(state.points.length===2){state.marking=false;$('viewport').classList.remove('calibrating');const [a,b]=state.points;['reference-x1','reference-y1','reference-x2','reference-y2'].forEach((id,i)=>$(id).value=state.points.flat()[i].toFixed(1));$('reference-status').textContent=`Acuan terpilih: ${Math.hypot(a[0]-b[0],a[1]-b[1]).toFixed(1)} piksel.`;}drawOverlay();
});
function applyReference(){
  if(!state.photo)throw new Error('Bekukan gambar melalui Tandai dua titik acuan, atau pilih foto terlebih dahulu.');
  const inputs=['reference-x1','reference-y1','reference-x2','reference-y2'].map(id=>$(id).value);
  if(inputs.some(value=>value.trim()===''))throw new Error('Isi empat koordinat titik acuan terlebih dahulu.');
  const [x1,y1,x2,y2]=inputs.map(Number),[w,h]=dimensions();
  if(![x1,y1,x2,y2].every(Number.isFinite) || Math.min(x1,y1,x2,y2)<0 || Math.max(x1,x2)>w || Math.max(y1,y2)>h)throw new Error(`Koordinat harus berada dalam foto ${w} × ${h} piksel.`);
  const span=Math.hypot(x1-x2,y1-y2);if(span<=5)throw new Error('Jarak acuan harus lebih dari 5 piksel.');
  state.points=[[x1,y1],[x2,y2]];state.marking=false;$('viewport').classList.remove('calibrating');
  $('reference-status').textContent=`Acuan terpilih: ${span.toFixed(1)} piksel.`;drawOverlay();
}
$('apply-reference').addEventListener('click',()=>{try{applyReference();}catch(error){message(error.message);}});
$('calibration-form').addEventListener('submit',async event=>{
  event.preventDefault();try{applyReference();}catch(error){message(error.message);return;}
  const [a,b]=state.points;
  try{await api('/api/calibrations',jsonBody({geometry:geometry(),pixel_span:Math.hypot(a[0]-b[0],a[1]-b[1]),reference_cm:Number($('reference-cm').value),small_cm:Number($('small-cm').value),large_cm:Number($('large-cm').value),note:$('calibration-note').value}));message('Kalibrasi tersimpan. Aktifkan kamera kembali tanpa menggeser HP, lalu bandingkan estimasi jeruk dengan penggaris.',true);await refresh();}
  catch(error){message(error.message);}
});
$('invalidate-calibration').addEventListener('click',async()=>{try{await api('/api/calibrations/current',{method:'DELETE'});message('Kalibrasi dibatalkan. Nilai diameter menunggu acuan baru.',true);await refresh();}catch(error){message(error.message);}});
$('capture-form').addEventListener('submit',async event=>{
  event.preventDefault();if(!state.paired){message('Hubungkan perangkat terlebih dahulu.');return;}event.submitter.disabled=true;
  try{const data=new FormData();data.append('file',await frame(),'capture.jpg');data.append('class_id',$('capture-class').value);data.append('fruit_id',$('fruit-id').value);data.append('note',$('capture-note').value);await api('/api/captures',{method:'POST',body:data});message(state.cloudMode?'Foto tersimpan di penyimpanan cloud privat. Bounding box perlu ditinjau sebelum training.':'Foto dan label manual tersimpan di laptop. Bounding box perlu ditinjau sebelum training.',true);await refresh();}
  catch(error){message(error.message);}finally{event.submitter.disabled=false;}
});
function dateText(value){const date=new Date(value);return Number.isNaN(date.getTime())?'—':new Intl.DateTimeFormat('id-ID',{timeZone:'Asia/Jakarta',day:'2-digit',month:'short',hour:'2-digit',minute:'2-digit',second:'2-digit'}).format(date);}
async function loadHistory(){
  const data=await api(`/api/events?limit=20&offset=${state.page*20}`);const body=$('history-body');body.replaceChildren();
  if(!data.events.length){const row=body.insertRow();const cell=row.insertCell();cell.colSpan=5;cell.className='table-empty';cell.textContent='Belum ada hasil. Catatan muncul setelah pengukuran disimpan.';}
  for(const event of data.events){const row=body.insertRow();[dateText(event.committed_at),labels[event.class_name]||'Ditolak',`${(event.confidence*100).toFixed(1)}%`,event.diameter_cm===null?'Tidak tersedia':`${event.diameter_cm.toFixed(2)} cm`,event.cloud_status==='synced'?'Tercakup snapshot':'Menunggu'].forEach((text,i)=>{const cell=row.insertCell();cell.textContent=text;if(i===4){const span=document.createElement('span');span.textContent=text;span.className=`tag ${event.cloud_status==='synced'?'':'pending'}`;cell.replaceChildren(span);}});}
  $('history-page').textContent=`Halaman ${state.page+1}`;$('history-prev').disabled=state.page===0;$('history-next').disabled=(state.page+1)*20>=data.summary.total;
}
$('history-prev').addEventListener('click',()=>{state.page=Math.max(0,state.page-1);loadHistory().catch(error=>message(error.message));});
$('history-next').addEventListener('click',()=>{state.page++;loadHistory().catch(error=>message(error.message));});
window.addEventListener('resize',()=>drawOverlay(state.current?.bbox));
window.addEventListener('pagehide',()=>{stopCamera();if(state.photoUrl)URL.revokeObjectURL(state.photoUrl);});
document.addEventListener('visibilitychange',()=>{if(document.hidden && state.stream)stopCamera();});
setInterval(()=>{if(state.stream && state.ready && !state.marking && !document.hidden)analyze();},1100);
setInterval(()=>{if(!document.hidden)refresh();},8000);
initialize();
