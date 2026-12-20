'use strict';
const $ = id => document.getElementById(id);
const labels = {mentah:'Mentah', setengah_matang:'Setengah matang', matang:'Matang'};
const simulatedAngles = {mentah:30, setengah_matang:90, matang:150};
let choosingCalibrationPhoto=false;
let liveTimer, liveRunning=false;
const state = {paired:false, stream:null, photo:null, photoUrl:null, cameraKey:'upload', ready:false,
  busy:false, current:null, calibration:null, marking:false, points:[], page:0, pending:null, generation:0, cameraStarting:false,
  cloudMode:false,maxUploadBytes:5*1024*1024,refreshing:false,savingCalibration:false,checkingScale:false,
  manualAnalysis:false,committing:false,sessionChecked:false,connectionPending:false,connectionFailed:false,analysisFailed:false,
  dashboardKey:null};
const titles = {dashboard:['Ringkasan','Ringkasan sortir jeruk','Pantau hasil deteksi, jumlah per kategori, dan pengiriman ke Blynk.'],
  measure:['Deteksi','Stasiun sortir jeruk','Deteksi warna kulit dan estimasi diameter satu jeruk setiap kali.'],
  dataset:['Koleksi foto','Koleksi foto jeruk','Beri label pada foto untuk pengujian dan pelatihan model.'],
  history:['Riwayat','Riwayat pengukuran','Lihat hasil per buah, status Blynk, dan ekspor CSV.'],
  guide:['Panduan','Panduan penggunaan','Siapkan kamera, atur skala, lalu catat hasil.']};

const sidebarToggle=$('sidebar-toggle');
const sidebarPreference='jeruk-sidebar-collapsed';
function setSidebarCollapsed(collapsed){
  document.body.classList.toggle('sidebar-collapsed',collapsed);
  const label=collapsed?'Buka menu samping':'Ciutkan menu samping';
  sidebarToggle.setAttribute('aria-expanded',String(!collapsed));
  sidebarToggle.setAttribute('aria-label',label);
  sidebarToggle.title=label;
  document.querySelectorAll('#primary-navigation button').forEach(button=>{
    if(collapsed)button.title=button.getAttribute('aria-label');else button.removeAttribute('title');
  });
}
try{setSidebarCollapsed(localStorage.getItem(sidebarPreference)==='true');}catch{}
sidebarToggle.addEventListener('click',()=>{
  const collapsed=sidebarToggle.getAttribute('aria-expanded')==='true';
  setSidebarCollapsed(collapsed);
  try{localStorage.setItem(sidebarPreference,String(collapsed));}catch{}
});

function message(text, success=false) {
  const box=$('global-message'); box.textContent=text; box.hidden=!text; box.classList.toggle('success',success);
}
function feedback(id,text=''){
  const box=$(id);
  setReadout(id,text);
  box.hidden=!text;
}
async function api(path, options={}) {
  let response;
  try { response=await fetch(path,{credentials:'same-origin',...options}); }
  catch { throw new Error(state.cloudMode?'Server tidak terjangkau. Periksa internet; server gratis dapat memerlukan waktu untuk aktif kembali.':'Laptop tidak terjangkau. Periksa sambungan HP ke laptop, lalu hubungkan kembali.'); }
  if (!response.ok) {
    const data=await response.json().catch(()=>({}));
    if(response.status===401){
      const wasPaired=state.paired;
      state.paired=false;$('pairing-panel').hidden=!state.sessionChecked;$('auto-mode').checked=false;
      state.dashboardKey=null;
      if(wasPaired)clearResult('Akses berakhir','Masuk kembali untuk melanjutkan deteksi.');
      else updateControls();
    }
    const sessionRequired=response.status===401 && !['/api/login','/api/pair'].includes(path);
    const error=new Error(sessionRequired && state.cloudMode?'Masuk dengan kode proyek untuk melanjutkan.':
      typeof data.detail==='string'?data.detail:`Permintaan gagal (${response.status}). Periksa isian atau koneksi.`);
    error.status=response.status;
    throw error;
  }
  return response.json();
}
function jsonBody(data){return {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)};}
function detectionStatus(calibrating){
  if(state.connectionFailed)return ['warning','Server belum terhubung','Coba sambungkan lagi untuk memeriksa deteksi.'];
  if(!state.sessionChecked)return ['waiting','Menghubungkan ke server','Tunggu hingga status akses perangkat selesai diperiksa.'];
  if(!state.paired)return ['warning','Pratinjau saja','Masuk sekali di perangkat ini agar YOLO dapat menganalisis gambar.'];
  if(calibrating)return ['waiting','Kalibrasi sedang berlangsung','Selesaikan atau batalkan penandaan untuk melanjutkan deteksi.'];
  if(!state.ready)return ['warning','Model belum siap','Periksa status server sebelum melanjutkan.'];
  if(state.analysisFailed)return ['warning','Analisis gagal',state.stream?'Kamera akan mencoba lagi. Periksa sambungan internet.':'Periksa sambungan internet, lalu tekan Analisis foto lagi.'];
  const result=state.current;
  if(result?.status==='wait_removal' || result?.gate==='WAIT_REMOVAL')return ['warning','Angkat jeruk','Arahkan kamera ke alas kosong selama beberapa detik sebelum memakai jeruk berikutnya.'];
  if(result?.status==='multiple_objects')return ['warning','Lebih dari satu objek','Sisakan satu jeruk utuh di dalam bingkai.'];
  if(result?.already_recorded)return ['warning','Foto publik '+result.sample_id,'Sudah tercatat. Jumlah tetap sama.'];
  if(result?.sample_id && result.status==='rejected')return ['warning','Skor di bawah ambang','Foto publik ini tidak akan dicatat.'];
  if(result?.status==='color_conflict')return ['warning','Periksa warna jeruk',result.message];
  if(result?.status==='no_object')return ['waiting','Jeruk belum terdeteksi','Dekatkan satu jeruk ke tengah bingkai dengan alas polos dan cahaya merata.'];
  if(result?.status==='detected' || result?.status==='rejected'){
    const title=result.class_name ? (result.ready_to_commit?'':'Perkiraan · ')+labels[result.class_name] : 'Skor di bawah ambang';
    return result.ready_to_commit?['ready',title,'Hasil stabil. Buka panel hasil untuk mencatat.']:
      ['waiting',title,'Pertahankan posisi jeruk hingga hasil stabil.'];
  }
  if(!$('save-feedback').hidden && !state.stream)return ['ready','Hasil tersimpan','Lihat catatan di Riwayat.'];
  if(state.stream)return ['waiting','Mencari jeruk','Letakkan satu jeruk utuh di dalam bingkai. Jaga posisi HP beberapa detik.'];
  if(state.manualAnalysis)return ['waiting','Menganalisis foto','Tunggu hasil dari model.'];
  return ['waiting','Foto siap','Tekan Analisis foto untuk melihat hasil.'];
}
function updateDetectionStrip(hasFrame,calibrating){
  const strip=$('detection-strip');
  strip.hidden=!hasFrame && !state.connectionFailed;
  $('connection-retry').hidden=!state.connectionFailed;
  $('camera-login').hidden=!hasFrame || !state.sessionChecked || state.paired;
  if(strip.hidden)return;
  const [tone,title,hint]=detectionStatus(calibrating);
  strip.dataset.tone=tone;
  setReadout('detection-title',title);
  setReadout('detection-hint',hint);
  if(state.stream && hasFrame)setReadout('camera-status',state.paired?'Kamera aktif':'Pratinjau aktif');
}
function updateControls(){
  if(!state.paired){
    const text=state.connectionFailed?'Server belum terhubung.':state.sessionChecked?'Masuk untuk melihat hasil tersimpan.':'Menghubungkan ke server…';
    Dashboard.reset(text,state.connectionFailed);
  }
  const hasFrame=!!(state.photo || (state.stream && $('video').videoWidth));
  const calibrating=state.marking || state.points.length>0;
  const hasReference=state.points.length===2;
  const canAnalyzePhoto=state.paired && !!state.photo && !calibrating;
  $('analysis-controls').hidden=!hasFrame;
  $('analyze-button').hidden=!canAnalyzePhoto;
  $('analyze-button').disabled=!canAnalyzePhoto || !state.ready || state.busy || state.manualAnalysis || state.savingCalibration;
  $('start-camera').hidden=!!state.stream;
  $('start-camera').disabled=state.cameraStarting || state.savingCalibration;
  $('choose-file').disabled=state.savingCalibration;
  setReadout('start-camera-label',state.cameraStarting?'Menunggu izin kamera…':'Aktifkan kamera');
  setReadout('analyze-button',state.manualAnalysis?'Menganalisis…':'Analisis foto');
  updateDetectionStrip(hasFrame,calibrating);
  $('stop-camera').hidden=!state.stream;
  $('stop-camera').disabled=!state.stream;
  $('auto-option').hidden=!state.paired || !state.ready || !state.stream || state.marking;
  $('auto-mode').disabled=!state.paired || !state.ready || !state.stream;
  $('mark-reference').disabled=!state.paired || !hasFrame || state.savingCalibration;
  $('mark-reference').hidden=!state.paired || !hasFrame || state.marking;
  setReadout('mark-reference',hasReference?'Ulangi penandaan':'Tandai dua garis penggaris');
  $('calibration-photo').hidden=!state.paired;
  $('calibration-photo').disabled=state.savingCalibration;
  $('calibration-camera').hidden=!state.paired || hasFrame;
  $('calibration-camera').disabled=state.cameraStarting;
  $('reference-status').hidden=!state.paired || !hasFrame || !$('reference-status').textContent;
  $('calibration-form').hidden=!state.paired || !calibrating;
  $('reference-coordinates').hidden=hasReference;
  $('calibration-distance').hidden=!hasReference;
  $('reference-cm').disabled=!hasReference;
  $('save-calibration').disabled=!state.paired || !hasReference || state.savingCalibration || state.checkingScale;
  $('save-calibration').hidden=state.checkingScale;
  $('invalidate-calibration').hidden=!state.paired || !state.calibration;
  $('invalidate-calibration').disabled=state.savingCalibration;
  $('calibration-next').hidden=!(state.paired && state.photo && hasReference);
  $('cancel-reference').hidden=!calibrating;
  $('cancel-reference').disabled=state.savingCalibration;
  $('capture-form').querySelector('button[type="submit"]').disabled=!state.paired || !hasFrame;
  $('capture-source').hidden=hasFrame && state.paired;
  $('review-frame').hidden=!state.paired || !hasFrame || !state.current?.reviewImage || calibrating || state.committing;
  $('capture-preview').hidden=!state.photoUrl || !state.paired;
  if(state.photoUrl && state.paired && $('capture-preview').src!==state.photoUrl)$('capture-preview').src=state.photoUrl;
  if(!state.photoUrl || !state.paired)$('capture-preview').removeAttribute('src');
  setReadout('capture-source-status',hasFrame?'Masuk untuk menyimpan gambar yang sudah dibuka.':'Buka kamera atau pilih foto di Pengukuran, lalu kembali ke sini.');
  $('export-csv').setAttribute('aria-disabled',String(!state.paired));
  $('commit-button').disabled=!state.paired || !state.current?.ready_to_commit || state.busy || state.manualAnalysis || state.committing || state.savingCalibration || calibrating;
  setReadout('commit-button',state.committing?'Mencatat…':'Catat hasil');
  $('result-shortcut').hidden=!(state.current?.ready_to_commit || !$('save-feedback').hidden) || calibrating;
  updateCalibrationReadout();
}
const scaleNumber=new Intl.NumberFormat('id-ID',{maximumFractionDigits:2});
function activeCalibration(){
  const saved=state.paired?state.calibration:null;
  return saved && saved.geometry===geometry() && Number.isFinite(saved.pixels_per_cm) && saved.pixels_per_cm>0?saved:null;
}
function updateCalibrationReadout(){
  const saved=state.paired?state.calibration:null;
  const active=activeCalibration();
  const source=geometry();
  const sameSource=!source || !!active;
  const unavailable=state.connectionFailed?'Server belum terhubung':state.sessionChecked?'Masuk untuk melihat':'Memeriksa acuan';
  const badgeText=!state.paired?unavailable:!saved?'Acuan belum disimpan':sameSource?'Acuan tersimpan':'Acuan berbeda';
  setReadout('calibration-badge',badgeText);
  $('calibration-badge').dataset.state=!saved?'unset':sameSource?'ready':'mismatch';
  setReadout('calibration-setup',!state.paired?'Masuk untuk memeriksa atau menyimpan acuan penggaris. Kalibrasi hanya diperlukan untuk diameter dalam cm.':
    state.stream?'Arahkan kamera ke penggaris sampai garis sentimeternya terlihat. Jaga posisi HP sebelum menandai.':
    'Pakai foto yang sudah ada atau arahkan kamera ke penggaris. Pilih dua garis sentimeter pada gambar.');
  setReadout('diameter-help',!state.paired?'Masuk untuk melihat status acuan.':!saved?'Simpan acuan penggaris untuk diameter cm. Deteksi warna bisa langsung digunakan.':!sameSource?
    'Kamera atau foto ini memerlukan kalibrasi ulang untuk membaca cm.':
    state.current?.measurement_reason || 'Pertahankan posisi kamera dan bidang ukur yang dipakai saat kalibrasi.');
  $('check-scale').hidden=!active || state.marking || state.points.length>0;
  $('check-scale').disabled=state.savingCalibration;
  $('calibration-scale').hidden=!saved;
  if(saved)setReadout('calibration-scale',`Skala tersimpan: ${scaleNumber.format(saved.pixels_per_cm)} px/cm.`);
  $('calibration-options').hidden=state.checkingScale;
  showScalePreview(active);
}
function showScalePreview(active=activeCalibration()){
  const preview=$('scale-preview');
  const input=$('reference-cm');
  const length=input.valueAsNumber;
  const [a,b]=state.points;
  $('finish-check').hidden=!state.checkingScale || !a || !b || !input.validity.valid;
  if(!a || !b || !Number.isFinite(length) || !input.validity.valid){preview.hidden=true;return;}
  const pixels=Math.hypot(a[0]-b[0],a[1]-b[1]);
  let text;
  if(state.checkingScale && active){
    const estimated=pixels/active.pixels_per_cm;
    text=`Skala tersimpan membaca ${scaleNumber.format(estimated)} cm. Panjang acuan ${scaleNumber.format(length)} cm. Selisih ${scaleNumber.format(Math.abs(estimated-length))} cm.`;
  }else if(state.checkingScale)text='Skala tersimpan tidak cocok dengan gambar ini. Tandai acuan baru.';
  else text=`Skala yang akan disimpan: ${scaleNumber.format(pixels/length)} px/cm.`;
  setReadout('scale-preview',text);preview.hidden=false;
}
function setModel(model){
  state.ready=model.ready;
  $('model-badge').textContent=model.ready?(model.version==='jeruk-light'?'Uji YOLO11n · lokal':'YOLO11n siap'):'Model belum siap';
  $('model-badge').classList.toggle('is-ready',model.ready);
  $('model-badge').classList.toggle('is-unavailable',!model.ready);
  $('model-badge').title=model.ready?'Model klasifikasi warna kulit siap digunakan':model.reason;
  $('model-message').textContent=model.ready?`Model tiga kelas aktif · ${model.version}. Validasi pada jeruk sendiri tetap diperlukan.`:model.reason;
  updateControls();
}
async function refresh(initialData){
  if(!state.paired || state.refreshing)return;
  state.refreshing=true;
  const calibrationAtRequest=state.calibration;
  try{
    const data=initialData || await api('/api/status');
    if(!state.savingCalibration && state.calibration===calibrationAtRequest)state.calibration=data.calibration;
    setModel(data.model);
    $('sort-sources').textContent=Dashboard.sources(data.summary);
    for(const name of Object.keys(labels)){
      $(`count-${name}`).textContent=data.summary.counts[name];
      $(`capture-count-${name}`).textContent=`${data.captures[name]} foto`;
    }
    $('rejection-count').textContent=`Tidak terklasifikasi: ${data.summary.counts.tolak} catatan`;
    const cloud=data.cloud;
    $('cloud-footer').textContent=!cloud.configured?'Blynk belum dikonfigurasi':cloud.status==='synced'?
      `Blynk tersinkron · ${data.summary.pending} catatan menunggu`:cloud.error?
      `${cloud.error} ${data.summary.pending} catatan menunggu.`:data.summary.total===0?
      'Blynk terkonfigurasi · menunggu hasil pertama':
      `Blynk menunggu · ${data.summary.pending} catatan lokal`;
    $('server-status').textContent=state.cloudMode?'Terhubung ke server':'Terhubung ke laptop'; $('server-dot').className='dot online';
    if(!$('view-dashboard').hidden)await loadDashboard(data);
    if(!$('view-history').hidden)await loadHistory();
  }catch(error){
    $('server-status').textContent='Koneksi terputus';$('server-dot').className='dot error';$('auto-mode').checked=false;
    if(state.paired && !$('view-dashboard').hidden){
      state.dashboardKey=null;
      Dashboard.reset('Ringkasan belum bisa dimuat.',true);
    }else message(error.message);
  }
  finally{state.refreshing=false;}
}
async function loadDashboard(status){
  const { total, pending } = status.summary;
  const key = `${total}:${pending}:${status.cloud.status}:${new Date().toLocaleDateString('id-ID',{timeZone:'Asia/Jakarta'})}`;
  if(state.dashboardKey===key)return;
  const data=total ? await api('/api/events?limit=200') : {events:[],summary:status.summary};
  if(state.paired){
    Dashboard.update(data,status.cloud);
    state.dashboardKey=key;
  }
}
async function initialize(){
  if(state.connectionPending)return;
  state.connectionPending=true;state.connectionFailed=false;
  setReadout('server-status','Menghubungkan…');$('server-dot').className='dot';updateControls();
  try{const health=await api('/api/health');state.cloudMode=health.auth_mode==='access_code';state.maxUploadBytes=health.max_upload_bytes||state.maxUploadBytes;
    if(state.cloudMode){
      const input=$('pair-code');input.type='password';input.removeAttribute('pattern');input.removeAttribute('inputmode');input.maxLength=128;input.minLength=16;input.autocomplete='current-password';
      $('pairing-help').textContent='Gunakan kode proyek dari pengelola kelompok. Sesi berlaku hingga 24 jam di browser ini.';
      document.querySelector('#pairing-panel h2').textContent='Masuk untuk memulai deteksi';
      document.querySelector('label[for="pair-code"]').textContent='Kode proyek';
      document.querySelector('#pair-form button').textContent='Masuk';
      const datasetPanels=document.querySelectorAll('#view-dataset .padded');
      datasetPanels[0].querySelector('p').textContent='Pilih label untuk gambar yang dibuka di Pengukuran. Foto disimpan di koleksi privat.';
      datasetPanels[1].querySelector('h2').textContent='Koleksi cloud';
      const guideSteps=document.querySelectorAll('.guide-steps li');
      guideSteps[0].querySelector('h3').textContent='Masuk melalui dashboard HTTPS';
      guideSteps[0].querySelector('p').textContent='Buka alamat dashboard di Android, masukkan kode akses kelompok, lalu izinkan kamera. Laptop tidak perlu menjadi server.';
      const connectionParagraphs=document.querySelectorAll('#view-guide .guide-layout > section:nth-child(2) > p');
      connectionParagraphs[0].textContent='Server aplikasi mengirim hasil dan penghitung ke Blynk. Token disimpan pada server dan tidak ditampilkan di halaman ini.';
      connectionParagraphs[1].textContent='Deteksi cloud memerlukan internet. Jika sambungan putus, tidak ada inferensi atau catatan baru. Hasil yang sudah tersimpan tetap ada di database cloud.';
    }
    setModel(health.model); $('server-status').textContent=state.cloudMode?'Server tersedia':'Laptop tersedia';$('server-dot').className='dot online';}
  catch{
    state.connectionPending=false;state.connectionFailed=true;
    setReadout('server-status','Tidak terhubung');$('server-dot').className='dot error';updateControls();return;
  }
  try{
    const status=await api('/api/status'); state.paired=true; $('pairing-panel').hidden=true; await refresh(status);
  }catch(error){
    if(error.status!==401){
      state.connectionPending=false;state.connectionFailed=true;
      setReadout('server-status','Tidak terhubung');$('server-dot').className='dot error';updateControls();return;
    }
    // Pairing code is only available through localhost on the laptop.
    if(!state.cloudMode)try{const response=await fetch('/api/local-pairing');if(response.ok){const data=await response.json();$('local-code').textContent=`Kode perangkat: ${data.code}`;$('local-code').hidden=false;$('pair-code').value=data.code;$('pairing-help').textContent='Gunakan kode ini di HP. Klik Hubungkan untuk memakai laptop ini.';}}catch{}
  }
  state.sessionChecked=true;state.connectionPending=false;$('pairing-panel').hidden=state.paired;
  updateControls();analyzeLive();
}
$('connection-retry').addEventListener('click',initialize);
$('dashboard-retry').addEventListener('click',()=>state.paired?refresh():initialize());
$('pair-form').addEventListener('submit',async event=>{
  event.preventDefault();const button=event.submitter,input=$('pair-code'),label=button.textContent;
  button.disabled=true;button.textContent='Memeriksa kode…';
  feedback('pair-error');input.removeAttribute('aria-invalid');
  try{
    await api(state.cloudMode?'/api/login':'/api/pair',jsonBody(state.cloudMode?{access_code:input.value}:{code:input.value}));
    input.value='';state.paired=true;state.analysisFailed=false;updateControls();$('pairing-panel').hidden=true;
    const confirmation=state.cloudMode?'Berhasil masuk.':'Perangkat terhubung.';
    message(confirmation,true);
    const next=$('view-measure').hidden?'page-title':state.stream || (state.photo && !state.ready)?'camera-heading':state.photo?'analyze-button':'start-camera';
    $(next).focus();
    setTimeout(()=>{const box=$('global-message');if(box.textContent===confirmation)box.hidden=true;},4500);
    analyzeLive();
    await refresh();
  }catch(error){
    feedback('pair-error',error.message);
    if(error.status===401 || error.status===422)input.setAttribute('aria-invalid','true');
    input.focus();
  }finally{button.disabled=false;button.textContent=label;updateControls();}
});
$('pair-code').addEventListener('input',()=>{feedback('pair-error');$('pair-code').removeAttribute('aria-invalid');});
function showView(view){
  if((state.stream || state.cameraStarting) && ['dashboard','history','guide'].includes(view))stopCamera();
  document.querySelectorAll('.view').forEach(section=>section.hidden=section.id!==`view-${view}`);
  document.querySelectorAll('[data-view]').forEach(button=>{
    const active=button.dataset.view===view;
    button.classList.toggle('active',active);
    if(active)button.setAttribute('aria-current','page');else button.removeAttribute('aria-current');
  });
  [$('page-name').textContent,$('page-title').textContent,$('page-subtitle').textContent]=titles[view];
  $('dashboard-start').hidden=view!=='dashboard';
  $('page-title').focus({preventScroll:true});
  window.scrollTo(0,0);
  if(view==='history' && state.paired)loadHistory().catch(error=>message(error.message));
  if(view==='dashboard')refresh();
  updateControls();
}
document.querySelectorAll('[data-view], [data-open-view]').forEach(button=>button.addEventListener('click',()=>showView(button.dataset.view || button.dataset.openView)));
function setReadout(id,text){
  const node=$(id);
  if(node.textContent!==text)node.textContent=text;
}
function clearResult(title='Belum ada hasil',description='Buka kamera atau pilih foto untuk mulai.'){
  state.current=null;
  for(const id of ['result-confidence','result-rgb','result-diameter','result-size'])$(id).textContent='—';
  $('result-route-row').hidden=true;
  delete $('result-state').dataset.category;
  $('result-dot').className='dot neutral';
  setReadout('result-class',title);setReadout('result-message',description);
  updateControls();
}
function stopCamera(){
  state.generation++;
  clearTimeout(liveTimer);liveTimer=null;
  if(state.stream)state.stream.getTracks().forEach(track=>track.stop());
  state.stream=null;$('video').srcObject=null;$('video').hidden=true;$('auto-mode').checked=false;
  setReadout('camera-status','Kamera dihentikan');
  if(!state.photo){$('camera-empty').hidden=false;$('viewport').classList.remove('has-image');drawOverlay();}
  updateControls();
}
function resetReference(){
  state.marking=false;state.points=[];state.checkingScale=false;
  $('viewport').classList.remove('calibrating');
  for(const id of ['reference-x1','reference-y1','reference-x2','reference-y2'])$(id).value='';
  $('reference-cm').value='';
  $('calibration-note').value='';
  $('reference-coordinates').open=false;
  $('calibration-options').open=false;
  feedback('reference-status');
  showCalibrationError();
}
$('start-camera').addEventListener('click',async()=>{
  feedback('camera-error');
  if(!window.isSecureContext || !navigator.mediaDevices?.getUserMedia){feedback('camera-error',state.cloudMode?'Kamera memerlukan HTTPS. Buka dashboard dengan alamat HTTPS atau pilih foto.':'Buka alamat HTTPS dari laptop atau pilih foto. Langkahnya ada di Panduan.');return;}
  if(state.cameraStarting)return;
  const generation=++state.generation;state.cameraStarting=true;updateControls();
  try{
    const stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:'environment'},width:{ideal:1280},height:{ideal:960}},audio:false});
    if(generation!==state.generation || document.hidden){stream.getTracks().forEach(track=>track.stop());return;}
    state.stream=stream;
    const settings=state.stream.getVideoTracks()[0].getSettings();
    state.cameraKey=`camera:${settings.deviceId||'default'}:${settings.zoom||1}`.slice(0,100);
    state.photo=null;if(state.photoUrl)URL.revokeObjectURL(state.photoUrl);state.photoUrl=null;resetReference();
    $('uploaded-image').hidden=true;$('video').hidden=false;$('video').srcObject=state.stream;
    await $('video').play();$('camera-empty').hidden=true;
    $('viewport').classList.add('has-image');$('camera-status').textContent='Kamera aktif';$('frame-label').textContent='Kamera langsung';
    $('frame-size').textContent=`${$('video').videoWidth} × ${$('video').videoHeight}`;
    state.analysisFailed=false;feedback('save-feedback');feedback('result-error');
    clearResult('Menunggu jeruk',state.paired?'Kamera akan menganalisis saat satu jeruk terlihat.':'Masukkan kode kelompok untuk menganalisis gambar.');drawOverlay();
    // Keep keyboard focus on a visible camera control after the start button is hidden.
    if(document.activeElement===document.body)$('stop-camera').focus({preventScroll:true});
  }catch(error){stopCamera();const reasons={NotAllowedError:'Izin kamera ditolak. Buka pengaturan situs, izinkan kamera, lalu coba lagi atau pilih foto.',NotFoundError:'Kamera tidak ditemukan. Hubungkan kamera atau pilih foto.',NotReadableError:'Kamera sedang dipakai atau diblokir. Tutup aplikasi lain yang memakai kamera, lalu coba lagi.',OverconstrainedError:'Resolusi kamera tidak tersedia. Coba kamera lain atau pilih foto.'};feedback('camera-error',reasons[error.name]||'Kamera belum bisa dibuka. Periksa izin situs atau pilih foto.');}
  finally{state.cameraStarting=false;updateControls();analyzeLive();}
});
$('stop-camera').addEventListener('click',()=>{stopCamera();$('start-camera').focus({preventScroll:true});});
$('calibration-camera').addEventListener('click',()=>{
  $('start-camera').focus();
  $('start-camera').click();
});
$('calibration-photo').addEventListener('click',()=>{
  choosingCalibrationPhoto=true;
  $('image-file').click();
});
$('camera-login').addEventListener('click',event=>{event.preventDefault();$('pair-code').focus();});
$('calibration-shortcut').addEventListener('click',event=>{
  event.preventDefault();
  const details=$('calibration-panel');details.open=true;
  details.querySelector('summary').focus();details.scrollIntoView({block:'nearest'});
});
$('calibration-next').addEventListener('click',event=>{
  event.preventDefault();
  $('calibration-panel').open=true;
  $('reference-cm').scrollIntoView({block:'center'});
  $('reference-cm').focus({preventScroll:true});
});
$('result-shortcut').addEventListener('click',event=>{event.preventDefault();$('result-heading').focus();$('result-heading').scrollIntoView({block:'start'});});
$('export-csv').addEventListener('click',event=>{if(!state.paired)event.preventDefault();});
$('choose-file').addEventListener('click',()=>{
  choosingCalibrationPhoto=false;
  $('image-file').click();
});
async function showPhoto(blob,key=`upload:${crypto.randomUUID()}`){
  const generation=state.generation,url=URL.createObjectURL(blob),preview=new Image();
  preview.src=url;
  try{
    await preview.decode();
    if(Math.min(preview.naturalWidth,preview.naturalHeight)<48)throw new Error('Resolusi gambar terlalu kecil.');
    if(generation!==state.generation)throw new Error('Sumber gambar berubah. Coba lagi.');
  }catch(error){URL.revokeObjectURL(url);throw error;}
  stopCamera();state.photo=blob;state.cameraKey=key;resetReference();
  if(state.photoUrl)URL.revokeObjectURL(state.photoUrl);
  state.photoUrl=url;const image=$('uploaded-image');image.src=url;await image.decode();
  image.hidden=false;$('camera-empty').hidden=true;$('viewport').classList.add('has-image');
  const cameraFrame=key.startsWith('camera:');
  $('camera-status').textContent=cameraFrame?'Kamera dijeda':'Foto siap dianalisis';
  $('frame-label').textContent=cameraFrame?'Tangkapan kamera':'Foto unggahan';
  $('frame-size').textContent=`${image.naturalWidth} × ${image.naturalHeight}`;
  state.analysisFailed=false;feedback('save-feedback');feedback('result-error');
  const photoStatus=!state.paired?'Masukkan kode kelompok untuk menganalisis gambar.':
    state.ready?'Pilih Analisis foto untuk melihat kategori.':'Tunggu model siap sebelum menganalisis foto.';
  clearResult('Foto siap',photoStatus);drawOverlay();
}
$('image-file').addEventListener('change',async event=>{
  const forCalibration=choosingCalibrationPhoto;
  choosingCalibrationPhoto=false;
  const file=event.target.files[0];if(!file)return;
  event.target.value='';
  const errorBox=forCalibration?'calibration-error':'camera-error';
  feedback(errorBox);
  if(file.size>state.maxUploadBytes){feedback(errorBox,`Ukuran foto maksimal ${Math.floor(state.maxUploadBytes/1024/1024)} MB. Pilih foto yang lebih kecil.`);return;}
  try{
    await showPhoto(file);
    if(forCalibration)await markReference(false);
    else if(state.paired && state.ready)$('analyze-button').focus();
  }catch{feedback(errorBox,'Foto gagal dibaca. Pilih gambar JPG, PNG, atau WebP.');}
});
const cameraCanvas=document.createElement('canvas');
async function frame(quality=.9){
  if(state.photo)return state.photo;
  const video=$('video');if(!state.stream || !video.videoWidth)throw new Error('Aktifkan kamera atau pilih foto terlebih dahulu.');
  if(Math.min(video.videoWidth,video.videoHeight)<48)throw new Error('Gambar kamera belum siap. Coba lagi.');
  const ratio=Math.min(1,1280/video.videoWidth), width=Math.round(video.videoWidth*ratio), height=Math.round(video.videoHeight*ratio);
  if(cameraCanvas.width!==width || cameraCanvas.height!==height){cameraCanvas.width=width;cameraCanvas.height=height;}
  cameraCanvas.getContext('2d').drawImage(video,0,0,width,height);
  return new Promise((resolve,reject)=>cameraCanvas.toBlob(blob=>blob?resolve(blob):reject(new Error('Gambar kamera belum siap.')),'image/jpeg',quality));
}
function geometry(){
  if(!state.photo && !state.stream)return null;
  const [width,height]=dimensions();
  if(!width || !height)return null;
  const ratio=state.photo?1:Math.min(1,1280/width);
  return `${state.cameraKey}:${Math.round(width*ratio)}x${Math.round(height*ratio)}`;
}
async function analyze(){
  if(state.busy || !state.paired || !state.ready || state.marking || state.points.length || state.savingCalibration)return;
  state.busy=true;const generation=state.generation,cameraKey=state.cameraKey;updateControls();
  try{
    const image=await frame(.82);if(generation!==state.generation || state.marking)return;
    const data=new FormData();data.append('file',image,'frame.jpg');data.append('camera_key',cameraKey);data.append('captured_at',new Date().toISOString());
    const result=await api('/api/analyze',{method:'POST',body:data});
    if(generation!==state.generation || state.marking)return;
    if(state.analysisFailed)feedback('result-error');
    state.analysisFailed=false;
    state.current=result;
    if(['detected','rejected'].includes(result.status)){
      if(result.ready_to_commit)feedback('save-feedback');
      $('result-state').dataset.category=result.class_name||'tolak';
      setReadout('result-class',labels[result.class_name]||'Tidak terklasifikasi');
      $('result-dot').className=result.status==='rejected'?'dot error':'dot online';
      setReadout('result-message',result.status==='rejected'?'Skor di bawah ambang. Hasil stabil dapat dicatat sebagai tolak.':
        result.ready_to_commit?'Hasil stabil. Siap dicatat.':'Perkiraan awal. Jaga posisi jeruk hingga siap dicatat.');
      const modelScore=`${(result.confidence*100).toFixed(1)}%`;
      $('result-confidence').textContent=result.classification_method==='yolo_color_check'?
        `${modelScore} (YOLO: ${labels[result.raw_class_name]}). Kategori akhir mengikuti pemeriksaan warna kulit.`:modelScore;
      $('result-rgb').textContent=result.rgb_mean?result.rgb_mean.join(' / '):'Tidak tersedia';
      $('result-diameter').textContent=result.diameter_cm===null?'Tidak tersedia':`${result.diameter_cm.toFixed(2)} cm`;
      $('result-size').textContent=result.size_class||'—';
      $('result-route-row').hidden=!result.class_name || !result.ready_to_commit;
      if(result.class_name && result.ready_to_commit)
        setReadout('result-route',`${labels[result.class_name]} · ${simulatedAngles[result.class_name]}°`);
      if(result.sample_id){
        const stateText=result.already_recorded?'Sudah tercatat. Jumlah tetap sama.':result.status==='rejected'?'Skor rendah. Tidak dicatat.':$('result-message').textContent;
        setReadout('result-message','Foto publik '+result.sample_id+' · '+stateText);
      }
      drawOverlay(result.bbox);
    }else{
      const title={model_not_ready:'Model belum siap',no_object:'Jeruk belum terdeteksi',wait_removal:'Angkat jeruk terlebih dahulu',multiple_objects:'Lebih dari satu objek',color_conflict:'Periksa warna jeruk'}[result.status]||'Belum terklasifikasi';
      clearResult(title,result.message);state.current=result;drawOverlay();
    }
    if(['detected','rejected','color_conflict','no_object'].includes(result.status))result.reviewImage=image;
    if(result.ready_to_commit && $('auto-mode').checked)await commit(result);
  }catch(error){
    if(generation===state.generation && error.status!==401){
      state.analysisFailed=true;$('auto-mode').checked=false;
      clearResult('Analisis belum berhasil','Periksa koneksi, lalu coba lagi.');drawOverlay();feedback('result-error',error.message);
    }
  }
  finally{state.busy=false;updateControls();}
}
$('analyze-button').addEventListener('click',async()=>{
  if(state.manualAnalysis)return;
  const generation=state.generation;
  state.manualAnalysis=true;state.analysisFailed=false;feedback('result-error');updateControls();
  try{
    for(let i=0;i<3 && generation===state.generation;i++){
      await analyze();
      if(state.current?.already_recorded || (state.current?.sample_id && state.current.status==='rejected') || !state.current || !['detected','rejected'].includes(state.current.status) || state.current.ready_to_commit)break;
      await new Promise(resolve=>setTimeout(resolve,400));
    }
  }finally{
    state.manualAnalysis=false;updateControls();
    if(generation===state.generation && !$('view-measure').hidden && [document.body,$('analyze-button')].includes(document.activeElement)){
      $('result-heading').focus();$('result-heading').scrollIntoView({block:'nearest'});
    }
  }
});
async function commit(result){
  if(!state.pending || state.pending.analysis_id!==result.analysis_id){state.pending={analysis_id:result.analysis_id,event_id:crypto.randomUUID()};sessionStorage.setItem('jeruk_pending',JSON.stringify(state.pending));}
  const event=await api('/api/events',jsonBody(state.pending));state.pending=null;sessionStorage.removeItem('jeruk_pending');
  state.current=null;
  feedback('save-feedback',state.stream?'Hasil tersimpan. Angkat jeruk sebelum mengukur buah berikutnya.':'Hasil tersimpan. Buka Riwayat untuk melihat catatannya.');
  setReadout('result-message','Hasil ini sudah dicatat.');
  $('simulation-message').textContent=event.virtual_bin==='tolak'?'Simulasi: hasil ditolak; tidak ada sudut servo untuk kategori ini.':`Simulasi: ${labels[event.class_name]} → wadah ${labels[event.virtual_bin].toLowerCase()} · sudut ${event.simulated_servo_angle_deg}°.`;
  const bin=document.querySelector(`[data-bin="${event.virtual_bin}"]`);if(bin){bin.classList.add('highlight');setTimeout(()=>bin.classList.remove('highlight'),2200);}
  await refresh();updateControls();
}
$('commit-button').addEventListener('click',async()=>{
  if(!state.current?.ready_to_commit || state.savingCalibration)return;
  state.busy=true;state.committing=true;feedback('result-error');updateControls();
  try{await commit(state.current);}
  catch(error){
    if(error.status===409){clearResult();drawOverlay();feedback('result-error',error.message);}
    else feedback('result-error',`${error.message} Tekan Catat hasil lagi untuk mencoba catatan yang sama.`);
  }finally{state.busy=false;state.committing=false;updateControls();}
});
function dimensions(){const img=$('uploaded-image'),video=$('video');return state.photo?[img.naturalWidth,img.naturalHeight]:[video.videoWidth,video.videoHeight];}
function drawDetectionArea(ctx,left,top,width,height){
  const length=Math.min(18,width*.2,height*.2);
  ctx.beginPath();
  for(const [x,directionX] of [[left,1],[left+width,-1]]){
    for(const [y,directionY] of [[top,1],[top+height,-1]]){
      ctx.moveTo(x+directionX*length,y);ctx.lineTo(x,y);ctx.lineTo(x,y+directionY*length);
    }
  }
  ctx.strokeStyle='#182124';ctx.lineWidth=4;ctx.stroke();
  ctx.strokeStyle='#e4f3b5';ctx.lineWidth=2;ctx.stroke();
}
function drawOverlay(bbox){
  const canvas=$('overlay'),rect=$('viewport').getBoundingClientRect();canvas.width=rect.width*devicePixelRatio;canvas.height=rect.height*devicePixelRatio;
  const ctx=canvas.getContext('2d');ctx.scale(devicePixelRatio,devicePixelRatio);ctx.clearRect(0,0,rect.width,rect.height);
  if(!state.photo && !state.stream)return;
  const [w,h]=dimensions();if(!w || !h)return;const scale=Math.min(rect.width/w,rect.height/h),ox=(rect.width-w*scale)/2,oy=(rect.height-h*scale)/2;
  if(!state.marking && !state.points.length)drawDetectionArea(ctx,ox+.10*w*scale,oy+.10*h*scale,.80*w*scale,.80*h*scale);
  if(bbox && state.current?.image_width){
    const sx=w/state.current.image_width*scale, sy=h/state.current.image_height*scale;
    const left=ox+bbox[0]*sx, top=oy+bbox[1]*sy;
    ctx.strokeStyle={mentah:'#c7eaa7',setengah_matang:'#ffe28a',matang:'#ffba86'}[state.current.class_name]||'#ece7da';
    ctx.lineWidth=2;
    ctx.strokeRect(left,top,(bbox[2]-bbox[0])*sx,(bbox[3]-bbox[1])*sy);
    const label=labels[state.current.class_name]||'Periksa posisi / cahaya';
    ctx.font='bold 13px sans-serif';ctx.textAlign='left';ctx.textBaseline='middle';
    const width=ctx.measureText(label).width+16, x=Math.min(left,Math.max(0,rect.width-width)), y=Math.max(0,top-24);
    ctx.fillStyle='#202722';ctx.fillRect(x,y,width,24);
    ctx.fillStyle=ctx.strokeStyle;ctx.fillText(label,x+8,y+12);
  }
  const points=state.points.map(([x,y])=>[ox+x*scale,oy+y*scale]);
  if(points.length===2){
    ctx.strokeStyle='#ffcf7d';ctx.lineWidth=3;
    ctx.beginPath();ctx.moveTo(...points[0]);ctx.lineTo(...points[1]);ctx.stroke();
  }
  for(const [index,[x,y]] of points.entries()){
    ctx.beginPath();ctx.arc(x,y,9,0,Math.PI*2);ctx.fillStyle='#ffcf7d';ctx.fill();
    ctx.strokeStyle='#29241e';ctx.lineWidth=2;ctx.stroke();
    ctx.fillStyle='#29241e';ctx.font='bold 11px sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';
    ctx.fillText(String(index+1),x,y);
  }
}
async function markReference(checkingScale){
  if(!state.paired || state.savingCalibration || state.marking)return;
  if(checkingScale && !activeCalibration())return;
  const generation=++state.generation;
  try{
    $('viewport').scrollIntoView({block:'center'});
    if(state.stream){
      const key=state.cameraKey;
      state.marking=true;updateControls();
      // Give the visible player a rendering cycle before freezing the frame.
      await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
      if(generation!==state.generation || !state.marking)return;
      const still=await frame();
      if(generation!==state.generation || !state.marking)return;
      await showPhoto(still,key);
    }
    if(checkingScale && !activeCalibration())throw new Error('Skala tersimpan tidak cocok dengan gambar yang dibekukan. Tandai acuan baru.');
    resetReference();state.checkingScale=checkingScale;state.marking=true;
    $('viewport').classList.add('calibrating');
    setReadout('reference-status',checkingScale?'0 dari 2 tanda. Pilih dua garis lain untuk memeriksa skala.':'0 dari 2 tanda. Klik garis sentimeter pertama pada gambar.');
    setReadout('marking-instruction','0/2 · Klik garis sentimeter pertama');
    drawOverlay();updateControls();
  }catch(error){state.marking=false;updateControls();showCalibrationError(error.message);}
}
$('mark-reference').addEventListener('click',()=>markReference(false));
$('check-scale').addEventListener('click',()=>markReference(true));
$('cancel-reference').addEventListener('click',()=>{
  state.generation++;resetReference();drawOverlay();updateControls();
  $('mark-reference').focus();
});
$('finish-check').addEventListener('click',()=>{
  const text=$('scale-preview').textContent;
  resetReference();drawOverlay();updateControls();
  feedback('reference-status',text);
  $(state.cameraKey.startsWith('camera:')?'start-camera':'analyze-button').focus();
});
$('reference-cm').addEventListener('input',()=>showScalePreview());
$('overlay').addEventListener('click',event=>{
  if(!state.marking)return;const rect=$('overlay').getBoundingClientRect();const [w,h]=dimensions();const scale=Math.min(rect.width/w,rect.height/h),ox=(rect.width-w*scale)/2,oy=(rect.height-h*scale)/2;
  const x=(event.clientX-rect.left-ox)/scale,y=(event.clientY-rect.top-oy)/scale;if(x<0||y<0||x>w||y>h)return;
  const first=state.points[0];
  if(first && Math.hypot(x-first[0],y-first[1])<=5){
    setReadout('reference-status','Tanda terlalu dekat. Pilih garis kedua yang lebih jauh.');
    setReadout('marking-instruction','1/2 · Pilih garis yang lebih jauh');
    return;
  }
  state.points.push([x,y]);
  if(state.points.length===2){
    state.marking=false;$('viewport').classList.remove('calibrating');
    ['reference-x1','reference-y1','reference-x2','reference-y2'].forEach((id,i)=>$(id).value=state.points.flat()[i].toFixed(1));
    setReadout('reference-status','2 dari 2 tanda. Isi jaraknya dalam cm.');
  }else{
    setReadout('reference-status','1 dari 2 tanda. Klik garis sentimeter kedua pada gambar.');
    setReadout('marking-instruction','1/2 · Klik garis sentimeter kedua');
  }
  drawOverlay();updateControls();
});
function applyReference(){
  if(!state.photo)throw new Error('Pilih foto atau bekukan gambar dengan tombol Tandai dua garis penggaris.');
  const inputs=['reference-x1','reference-y1','reference-x2','reference-y2'].map(id=>$(id).value);
  if(inputs.some(value=>value.trim()===''))throw new Error('Isi empat koordinat titik acuan terlebih dahulu.');
  const [x1,y1,x2,y2]=inputs.map(Number),[w,h]=dimensions();
  if(![x1,y1,x2,y2].every(Number.isFinite) || Math.min(x1,y1,x2,y2)<0 || Math.max(x1,x2)>w || Math.max(y1,y2)>h)throw new Error(`Koordinat harus berada dalam foto ${w} × ${h} piksel.`);
  const span=Math.hypot(x1-x2,y1-y2);if(span<=5)throw new Error('Jarak acuan harus lebih dari 5 piksel.');
  state.points=[[x1,y1],[x2,y2]];state.marking=false;$('viewport').classList.remove('calibrating');
  $('reference-coordinates').open=false;
  setReadout('reference-status','2 dari 2 tanda. Isi jaraknya dalam cm.');drawOverlay();updateControls();
  $('reference-cm').focus();
}
function showCalibrationError(text=''){
  const hint=$('calibration-error');hint.textContent=text;hint.hidden=!text;
  if(text)hint.scrollIntoView({block:'nearest'});
}
$('apply-reference').addEventListener('click',()=>{try{applyReference();showCalibrationError();}catch(error){showCalibrationError(error.message);}});
$('calibration-form').addEventListener('invalid',event=>{
  const details=event.target.closest('details.advanced');
  if(details)details.open=true;
},true);
$('calibration-form').addEventListener('submit',async event=>{
  event.preventDefault();if(!state.paired || state.savingCalibration || state.checkingScale || state.points.length!==2)return;
  showCalibrationError();
  const [a,b]=state.points;
  const small=Number($('small-cm').value),large=Number($('large-cm').value);
  if(small>=large){
    $('large-cm').closest('details').open=true;
    showCalibrationError('Batas besar harus lebih tinggi daripada batas kecil.');
    $('large-cm').focus();return;
  }
  state.savingCalibration=true;updateControls();
  const isUpload=state.cameraKey.startsWith('upload:');
  const note=$('calibration-note').value.trim() || (isUpload?'Foto unggahan dengan penggaris':'Tangkapan kamera dengan penggaris');
  const savedNote=note.length>=8?note:`Catatan: ${note}`;
  try{
    state.calibration=await api('/api/calibrations',jsonBody({geometry:geometry(),pixel_span:Math.hypot(a[0]-b[0],a[1]-b[1]),reference_cm:Number($('reference-cm').value),small_cm:small,large_cm:large,note:savedNote}));
    state.generation++;resetReference();clearResult('Kalibrasi tersimpan','Analisis ulang untuk memakai skala baru.');drawOverlay();
    feedback('reference-status',isUpload?'Acuan tersimpan. Tekan Analisis foto.':'Acuan tersimpan. Aktifkan kamera kembali tanpa menggeser HP.');
    await refresh();
  }catch(error){showCalibrationError(error.message);}
  finally{
    state.savingCalibration=false;updateControls();
    if(!state.points.length && !$('view-measure').hidden)$(isUpload && state.ready?'analyze-button':'start-camera').focus();
  }
});
$('invalidate-calibration').addEventListener('click',async()=>{
  if(!state.paired || state.savingCalibration)return;
  state.savingCalibration=true;updateControls();
  try{
    await api('/api/calibrations/current',{method:'DELETE'});
    state.calibration=null;state.generation++;resetReference();clearResult();drawOverlay();
    setReadout('reference-status','Acuan dihapus. Tandai dua titik untuk kalibrasi ulang.');
    await refresh();
  }catch(error){showCalibrationError(error.message);}
  finally{state.savingCalibration=false;updateControls();}
});
$('review-frame').addEventListener('click',async()=>{
  const image=state.current?.reviewImage, key=state.cameraKey;
  if(!image || !state.paired || state.committing)return;
  // Invalidate any later in-flight result. Only an explicit form submit stores the reviewed frame.
  stopCamera();
  clearResult('Meninjau foto','Pilih label di Koleksi foto.');
  try{
    await showPhoto(image,key);
    $('capture-class').value='';
    showView('dataset');
  }catch(error){feedback('result-error',error.message);}
});
$('capture-form').addEventListener('submit',async event=>{
  event.preventDefault();if(!state.paired){message('Hubungkan perangkat terlebih dahulu.');return;}event.submitter.disabled=true;
  try{const data=new FormData();data.append('file',await frame(),'capture.jpg');data.append('class_id',$('capture-class').value);data.append('fruit_id',$('fruit-id').value);data.append('note',$('capture-note').value);await api('/api/captures',{method:'POST',body:data});message(state.cloudMode?'Foto tersimpan di penyimpanan cloud privat. Bounding box perlu ditinjau sebelum training.':'Foto dan label manual tersimpan di laptop. Bounding box perlu ditinjau sebelum training.',true);await refresh();}
  catch(error){message(error.message);}finally{event.submitter.disabled=false;}
});
function dateText(value){const date=new Date(value);return Number.isNaN(date.getTime())?'—':new Intl.DateTimeFormat('id-ID',{timeZone:'Asia/Jakarta',day:'2-digit',month:'short',hour:'2-digit',minute:'2-digit',second:'2-digit'}).format(date);}
async function loadHistory(){
  const data=await api(`/api/events?limit=20&offset=${state.page*20}`);const body=$('history-body');body.replaceChildren();
  if(!data.events.length){const row=body.insertRow();const cell=row.insertCell();cell.colSpan=6;cell.className='table-empty';cell.textContent='Belum ada hasil. Catatan muncul setelah pengukuran disimpan.';}
  for(const event of data.events){const row=body.insertRow();[dateText(event.committed_at),Dashboard.sourceLabel(event),labels[event.class_name]||'Ditolak',`${(event.confidence*100).toFixed(1)}%`,event.diameter_cm===null?'Tidak tersedia':`${event.diameter_cm.toFixed(2)} cm`,event.cloud_status==='synced'?'Tercakup snapshot':'Menunggu'].forEach((text,i)=>{const cell=row.insertCell();cell.textContent=text;if(i===5){const span=document.createElement('span');span.textContent=text;span.className=`tag ${event.cloud_status==='synced'?'':'pending'}`;cell.replaceChildren(span);}});}
  $('history-page').textContent=`Halaman ${state.page+1}`;$('history-prev').disabled=state.page===0;$('history-next').disabled=(state.page+1)*20>=data.summary.total;
}
$('history-prev').addEventListener('click',()=>{state.page=Math.max(0,state.page-1);loadHistory().catch(error=>message(error.message));});
$('history-next').addEventListener('click',()=>{state.page++;loadHistory().catch(error=>message(error.message));});
new ResizeObserver(()=>drawOverlay(state.current?.bbox)).observe($('viewport'));
$('video').addEventListener('resize',()=>{
  const video=$('video');
  if(!state.stream || !video.videoWidth)return;
  setReadout('frame-size',`${video.videoWidth} × ${video.videoHeight}`);
  drawOverlay();updateControls();
});
window.addEventListener('pagehide',()=>{stopCamera();if(state.photoUrl)URL.revokeObjectURL(state.photoUrl);});
document.addEventListener('visibilitychange',()=>{if(document.hidden && state.stream)stopCamera();});
async function analyzeLive(){
  clearTimeout(liveTimer);
  liveTimer=null;
  if(liveRunning || !state.paired || !state.ready || !state.stream || document.hidden || $('view-measure').hidden)return;
  liveRunning=true;
  const start=performance.now();
  try{await analyze();}
  finally{
    liveRunning=false;
    if(state.stream && !document.hidden && !$('view-measure').hidden)
      liveTimer=setTimeout(analyzeLive,state.analysisFailed?1200:Math.max(160,360-(performance.now()-start)));
  }
}
// Recover after login, a model health refresh, or returning to the measurement view.
setInterval(()=>{if(!liveTimer && !liveRunning)analyzeLive();},1000);
setInterval(()=>{if(!document.hidden)refresh();},8000);
initialize();
