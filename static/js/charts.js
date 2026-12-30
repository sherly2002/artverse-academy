/* =====================================================================
   ARTVERSE Interactive SVG Charts (Zero external dependencies)
   Progress Ring, Bar Chart, Line Chart, Skill Radar, Histogram
   ===================================================================== */

window.AV = window.AV || {};

AV.charts = {
  progressRing(pct, size = 112, stroke = 8, label = "") {
    const p = Math.max(0, Math.min(100, Number(pct) || 0));
    const r = (size - stroke) / 2;
    const c = 2 * Math.PI * r;
    const dash = c * (1 - p / 100);
    return `
      <svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}" style="display:block;">
        <circle cx="${size/2}" cy="${size/2}" r="${r}" fill="none" stroke="var(--bg-subtle)" stroke-width="${stroke}"/>
        <circle cx="${size/2}" cy="${size/2}" r="${r}" fill="none" stroke="currentColor" stroke-width="${stroke}"
                stroke-linecap="round" stroke-dasharray="${c.toFixed(1)}" stroke-dashoffset="${dash.toFixed(1)}"
                transform="rotate(-90 ${size/2} ${size/2})"/>
        <text x="50%" y="${label ? "48%" : "54%"}" text-anchor="middle" font-family="Georgia,serif"
              font-size="${Math.round(size * 0.23)}" font-weight="700" fill="currentColor">${Math.round(p)}%</text>
        ${label ? `<text x="50%" y="66%" text-anchor="middle" font-size="9.5" fill="var(--muted)" letter-spacing="1">${AV.esc(label)}</text>` : ""}
      </svg>`;
  },

  barChart(items, opts = {}) {
    const w = opts.width || 620;
    const h = opts.height || 220;
    const padL = 40, padR = 16, padT = 18, padB = 42;
    const cw = w - padL - padR;
    const ch = h - padT - padB;
    const maxV = Math.max(opts.max || 0, ...items.map((x) => Number(x.value) || 0), 1);
    const barGap = 8;
    const bw = Math.max(8, (cw - barGap * (items.length - 1)) / Math.max(1, items.length));

    const gridLines = [0, 0.25, 0.5, 0.75, 1].map((t) => {
      const y = padT + ch * (1 - t);
      const val = Math.round(maxV * t);
      return `<line x1="${padL}" y1="${y}" x2="${w - padR}" y2="${y}" stroke="var(--border)" stroke-width="0.8"/>
              <text x="${padL - 8}" y="${y + 3}" text-anchor="end" font-size="10" fill="var(--muted)">${val}</text>`;
    }).join("");

    const bars = items.map((it, idx) => {
      const v = Math.max(0, Number(it.value) || 0);
      const bh = (v / maxV) * ch;
      const x = padL + idx * (bw + barGap);
      const y = padT + ch - bh;
      const lbl = String(it.label || "").slice(0, 10);
      return `
        <g>
          <rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${bw.toFixed(1)}" height="${Math.max(0, bh).toFixed(1)}"
                rx="3" fill="var(--accent)" opacity="${v > 0 ? 0.92 : 0.12}">
            <title>${AV.esc(it.label)}: ${v}${AV.esc(opts.unit || "")}</title>
          </rect>
          <text x="${(x + bw/2).toFixed(1)}" y="${h - 20}" text-anchor="middle" font-size="9.5" fill="var(--muted)">${AV.esc(lbl)}</text>
        </g>`;
    }).join("");

    return `<svg viewBox="0 0 ${w} ${h}" class="chart-svg">${gridLines}${bars}</svg>`;
  },

  lineChart(items, opts = {}) {
    const w = opts.width || 620;
    const h = opts.height || 220;
    const padL = 40, padR = 20, padT = 18, padB = 42;
    const cw = w - padL - padR;
    const ch = h - padT - padB;
    const maxV = Math.max(opts.max || 0, ...items.map((x) => Number(x.value) || 0), 1);

    const gridLines = [0, 0.25, 0.5, 0.75, 1].map((t) => {
      const y = padT + ch * (1 - t);
      return `<line x1="${padL}" y1="${y}" x2="${w - padR}" y2="${y}" stroke="var(--border)" stroke-width="0.8"/>
              <text x="${padL - 8}" y="${y + 3}" text-anchor="end" font-size="10" fill="var(--muted)">${Math.round(maxV * t)}</text>`;
    }).join("");

    const pts = items.map((it, i) => {
      const x = padL + (items.length <= 1 ? cw / 2 : (i / (items.length - 1)) * cw);
      const y = padT + ch * (1 - (Math.max(0, Number(it.value) || 0) / maxV));
      return { x, y, v: Number(it.value) || 0, label: it.label };
    });

    const linePath = pts.map((p, i) => `${i === 0 ? "M" : "L"}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
    const areaPath = pts.length ? `${linePath} L${pts[pts.length-1].x.toFixed(1)},${(padT+ch).toFixed(1)} L${pts[0].x.toFixed(1)},${(padT+ch).toFixed(1)} Z` : "";

    const dots = pts.map((p) => `<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="3.6" fill="var(--accent)"><title>${AV.esc(p.label)}: ${p.v}${AV.esc(opts.unit || "")}</title></circle>`).join("");
    const step = Math.max(1, Math.ceil(pts.length / 8));
    const labels = pts.filter((_, i) => i % step === 0 || i === pts.length - 1)
      .map((p) => `<text x="${p.x.toFixed(1)}" y="${h - 18}" text-anchor="middle" font-size="9.5" fill="var(--muted)">${AV.esc(p.label)}</text>`).join("");

    return `<svg viewBox="0 0 ${w} ${h}" class="chart-svg">
      ${gridLines}
      ${areaPath ? `<path d="${areaPath}" fill="var(--accent)" opacity="0.08"/>` : ""}
      ${linePath ? `<path d="${linePath}" fill="none" stroke="var(--accent)" stroke-width="2"/>` : ""}
      ${dots}${labels}
    </svg>`;
  },

  radarChart(skills, size = 340) {
    if (!skills || !skills.length) return `<div class="empty-state">No skill data yet</div>`;
    const cx = size / 2, cy = size / 2;
    const r = size * 0.34;
    const n = skills.length;

    const rings = [20, 40, 60, 80, 100].map((lvl) => {
      const rr = r * (lvl / 100);
      const pts = skills.map((_, i) => {
        const a = (Math.PI * 2 * i) / n - Math.PI / 2;
        return `${(cx + rr * Math.cos(a)).toFixed(1)},${(cy + rr * Math.sin(a)).toFixed(1)}`;
      }).join(" ");
      return `<polygon points="${pts}" fill="none" stroke="var(--border)" stroke-width="0.9"/>`;
    }).join("");

    const spokes = skills.map((s, i) => {
      const a = (Math.PI * 2 * i) / n - Math.PI / 2;
      const x = cx + r * Math.cos(a), y = cy + r * Math.sin(a);
      const lx = cx + (r + 22) * Math.cos(a), ly = cy + (r + 22) * Math.sin(a);
      const anchor = Math.abs(Math.cos(a)) < 0.25 ? "middle" : (Math.cos(a) > 0 ? "start" : "end");
      return `<line x1="${cx}" y1="${cy}" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}" stroke="var(--border)" stroke-width="0.8"/>
              <text x="${lx.toFixed(1)}" y="${(ly + 3).toFixed(1)}" text-anchor="${anchor}" font-size="9.5" fill="var(--ink-2)">${AV.esc(s.label)}</text>`;
    }).join("");

    const dataPts = skills.map((s, i) => {
      const v = Math.max(0, Math.min(100, Number(s.score) || 0)) / 100;
      const a = (Math.PI * 2 * i) / n - Math.PI / 2;
      return `${(cx + r * v * Math.cos(a)).toFixed(1)},${(cy + r * v * Math.sin(a)).toFixed(1)}`;
    }).join(" ");

    return `<svg viewBox="0 0 ${size} ${size}" style="width:100%;max-width:${size}px;margin:0 auto;display:block;">
      ${rings}${spokes}
      <polygon points="${dataPts}" fill="var(--accent)" fill-opacity="0.18" stroke="var(--accent)" stroke-width="2"/>
    </svg>`;
  },

  valueHistogram(hist, w = 280, h = 76) {
    if (!Array.isArray(hist) || !hist.length) return "";
    const maxV = Math.max(...hist, 1);
    const bw = w / hist.length;
    const bars = hist.map((v, i) => {
      const bh = (v / maxV) * (h - 10);
      const g = Math.round((i / (hist.length - 1)) * 225);
      return `<rect x="${(i * bw).toFixed(1)}" y="${(h - bh - 4).toFixed(1)}" width="${Math.max(1, bw - 1).toFixed(1)}" height="${bh.toFixed(1)}" fill="rgb(${g},${g},${g})" stroke="var(--border)" stroke-width="0.3"/>`;
    }).join("");
    return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:${h}px;border:1px solid var(--border);border-radius:4px;background:var(--surface);">${bars}</svg>`;
  },
};
