(() => {
  const canvas = document.getElementById('vk-activity-chart');
  const source = document.getElementById('vk-chart-data');
  if (!canvas || !source) return;
  const points = JSON.parse(source.textContent);
  const draw = () => {
    const box = canvas.getBoundingClientRect();
    const ratio = window.devicePixelRatio || 1;
    canvas.width = box.width * ratio; canvas.height = box.height * ratio;
    const ctx = canvas.getContext('2d'); ctx.scale(ratio, ratio);
    const w = box.width, h = box.height, left = 27, right = 8, top = 10, bottom = 25;
    const plotH = h - top - bottom, plotW = w - left - right;
    const max = Math.max(4, ...points.map(p => Math.max(p.events, p.news))); const step = Math.ceil(max / 4);
    ctx.font = '10px system-ui'; ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
    for (let i = 0; i <= 4; i++) { const y = top + plotH - plotH * i / 4; ctx.strokeStyle = '#edf0f2'; ctx.beginPath(); ctx.moveTo(left, y); ctx.lineTo(w-right, y); ctx.stroke(); ctx.fillStyle = '#8995a2'; ctx.fillText(String(step*i), left-8, y); }
    const group = plotW / points.length, bw = Math.min(16, group * .27);
    points.forEach((p, i) => { const cx = left + group*(i+.5); [[p.events,'#f3bd00',-bw*.65],[p.news,'#0c2b4b',bw*.65]].forEach(([v,color,offset]) => { const bh = plotH*v/(step*4); ctx.fillStyle=color; ctx.beginPath(); ctx.roundRect(cx+offset-bw/2,top+plotH-bh,bw,bh,4); ctx.fill(); }); ctx.fillStyle='#718092'; ctx.textAlign='center'; ctx.textBaseline='top'; ctx.fillText(p.label,cx,h-bottom+9); });
  };
  new ResizeObserver(draw).observe(canvas.parentElement); draw();
})();
