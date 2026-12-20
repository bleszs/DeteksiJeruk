'use strict';

const Dashboard = (() => {
  const get = id => document.getElementById(id);
  const number = new Intl.NumberFormat('id-ID');
  const percent = new Intl.NumberFormat('id-ID', { style: 'percent', maximumFractionDigits: 1 });
  const dateStandards = { timeZone: 'Asia/Jakarta' };
  const dayKey = new Intl.DateTimeFormat('sv-SE', { ...dateStandards, year: 'numeric', month: '2-digit', day: '2-digit' });
  const dayLabel = new Intl.DateTimeFormat('id-ID', { ...dateStandards, day: 'numeric', month: 'short' });
  const recentDate = new Intl.DateTimeFormat('id-ID', { ...dateStandards, dateStyle: 'medium', timeStyle: 'medium' });
  const categories = { mentah: 'Mentah', setengah_matang: 'Setengah matang', matang: 'Matang', tolak: 'Ditolak' };
  const dayMs = 86_400_000;
  const canvas = get('activity-chart');
  const periods = Array.from(document.querySelectorAll('[name="activity-range"]'));
  let payload = null;
  let series = [];
  let unavailable = '';

  function setText(id, text) {
    const node = get(id);
    if (node.textContent !== text) node.textContent = text;
  }

  function showChartMessage(text) {
    setText('activity-message', text);
    get('activity-state').hidden = !text;
    canvas.hidden = !!text;
  }

  function showDistribution(counts, total) {
    const list = get('distribution-rows');
    list.replaceChildren();
    for (const [key, label] of Object.entries(categories)) {
      const row = document.createElement('li');
      row.dataset.category = key;
      const name = document.createElement('span');
      name.textContent = label;
      const fraction = document.createElement('strong');
      const count = counts?.[key];
      fraction.textContent = count == null ? '—' : `${number.format(count)} · ${total ? percent.format(count / total) : '0%'}`;
      const bar = document.createElement('meter');
      bar.max = Math.max(1, total || 0);
      bar.value = count ?? 0;
      bar.setAttribute('aria-hidden', 'true');
      row.append(name, fraction, bar);
      list.append(row);
    }
  }

  function showRecent(event, cloud) {
    get('recent-details').hidden = !event;
    const when = event && new Date(event.committed_at);
    setText('recent-status', !event ? unavailable || 'Belum ada hasil tersimpan.' :
      Number.isFinite(when.getTime()) ? `${recentDate.format(when)} WIB · ${sourceLabel(event)}` : 'Waktu tidak tersedia');
    if (!event) return;
    setText('recent-class', categories[event.class_name] || categories.tolak);
    setText('recent-diameter', Number.isFinite(event.diameter_cm) ? `${number.format(event.diameter_cm)} cm` : 'Tidak tersedia');
    setText('recent-score', Number.isFinite(event.confidence) ? percent.format(event.confidence) : 'Tidak tersedia');
    setText('recent-sync', !cloud.configured ? 'Belum dikonfigurasi' : event.cloud_status === 'synced' ? 'Tersinkron' : 'Menunggu');
  }

  function makeSeries(events, days) {
    const counts = new Map();
    for (const event of events) {
      const date = new Date(event.committed_at);
      if (!Number.isFinite(date.getTime())) continue;
      const day = dayKey.format(date);
      counts.set(day, (counts.get(day) || 0) + 1);
    }
    const today = Date.parse(`${dayKey.format(new Date())}T00:00:00Z`);
    return Array.from({ length: days }, (_, i) => {
      const date = new Date(today - (days - 1 - i) * dayMs);
      const key = dayKey.format(date);
      return { label: dayLabel.format(date), value: counts.get(key) || 0 };
    });
  }

  function drawChart() {
    if (!series.length || canvas.hidden) return;
    const { width, height } = canvas.getBoundingClientRect();
    if (!width || !height) return;
    const pixelRatio = window.devicePixelRatio || 1;
    canvas.width = Math.round(width * pixelRatio);
    canvas.height = Math.round(height * pixelRatio);
    const ctx = canvas.getContext('2d');
    ctx.scale(pixelRatio, pixelRatio);
    const high = Math.max(...series.map(d => d.value));
    const steps = Math.min(4, Math.max(1, high));
    const step = Math.max(1, Math.ceil(high / steps));
    const left = 40, top = 20, right = width - 20, bottom = height - 34;
    const x = i => left + i * (right - left) / (series.length - 1);
    const y = value => bottom - value * (bottom - top) / (step * steps);
    ctx.font = '12px Manrope, sans-serif';
    ctx.lineWidth = 1;
    ctx.fillStyle = '#554e44';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    for (let i = 0; i <= steps; i++) {
      const level = y(i * step);
      ctx.beginPath(); ctx.moveTo(left, level); ctx.lineTo(right, level);
      ctx.strokeStyle = '#bbb1a3'; ctx.setLineDash([3, 4]); ctx.stroke();
      ctx.fillText(number.format(i * step), left - 8, level);
    }
    const labelEvery = Math.ceil((series.length - 1) / Math.max(1, Math.floor((right - left) / 70)));
    const shown = series.map((_, i) => i).filter(i => i % labelEvery === 0 && i < series.length - 1 - labelEvery / 2);
    shown.push(series.length - 1);
    for (const i of shown) {
      ctx.textAlign = i === series.length - 1 ? 'right' : i === 0 ? 'left' : 'center';
      ctx.fillText(series[i].label, x(i), bottom + 17);
    }
    ctx.setLineDash([]);
    const line = new Path2D();
    line.moveTo(x(0), y(series[0].value));
    series.slice(1).forEach((point, i) => line.lineTo(x(i + 1), y(point.value)));
    const area = new Path2D(line);
    area.lineTo(right, bottom); area.lineTo(left, bottom); area.closePath();
    ctx.fillStyle = '#176c611d'; ctx.fill(area);
    ctx.strokeStyle = '#176458'; ctx.lineWidth = 2.5; ctx.lineJoin = 'round'; ctx.stroke(line);
    ctx.fillStyle = '#176458';
    series.forEach((point, i) => {
      if (!point.value) return;
      ctx.beginPath(); ctx.arc(x(i), y(point.value), 3.5, 0, Math.PI * 2); ctx.fill();
    });
  }

  function showActivity() {
    const days = Number(periods.find(input => input.checked).value);
    series = payload ? makeSeries(payload.events, days) : [];
    const table = get('activity-rows');
    table.replaceChildren();
    for (const { label, value } of series) {
      const row = table.insertRow();
      row.insertCell().textContent = label;
      row.insertCell().textContent = number.format(value);
    }
    const recorded = series.some(point => point.value > 0);
    get('activity-details').hidden = !recorded;
    get('activity-note').hidden = !payload || payload.events.length >= payload.summary.total;
    setText('activity-note', !get('activity-note').hidden ? `Grafik memakai ${number.format(payload.events.length)} catatan terbaru. Hari yang lebih lama bisa belum tercakup.` : '');
    showChartMessage(unavailable || (recorded ? '' : 'Belum ada hasil yang tersimpan pada rentang ini.'));
    drawChart();
  }

  function sources(summary) {
    if(!Number.isInteger(summary.camera_count))return 'Termasuk hasil ditolak';
    const uploads=summary.total-summary.camera_count-summary.public_photos;
    return `${summary.camera_count} kamera · ${summary.public_photos} foto publik`+(uploads?` · ${uploads} unggahan`:'');
  }

  function sourceLabel(event) {
    if(event.sample_id)return 'Foto publik '+event.sample_id;
    return event.source==='camera' || event.geometry?.startsWith('camera:')?'Kamera':'Unggahan';
  }

  function update(data, cloud) {
    payload = data;
    unavailable = '';
    get('dashboard-retry').hidden = true;
    const { counts, total } = data.summary;
    setText('dash-total', number.format(total));
    setText('dash-sources', sources(data.summary));
    for (const name of ['mentah', 'setengah_matang', 'matang']) setText(`dash-${name}`, number.format(counts[name]));
    showDistribution(counts, total);
    showRecent(data.events[0], cloud);
    showActivity();
  }

  function reset(text, retry = false) {
    if (unavailable === text && !payload && get('dashboard-retry').hidden === !retry) return;
    unavailable = text;
    payload = null;
    for (const name of ['total', 'mentah', 'setengah_matang', 'matang']) setText(`dash-${name}`, '—');
    get('dashboard-retry').hidden = !retry;
    setText('dash-sources', 'Termasuk hasil ditolak');
    showDistribution(null, 0);
    showRecent(null, {});
    showActivity();
  }

  periods.forEach(input => input.addEventListener('change', showActivity));
  new ResizeObserver(drawChart).observe(canvas);
  reset('Masuk untuk melihat hasil tersimpan.');

  return { update, reset, sources, sourceLabel };
})();
