/* =====================================================================
   ARTVERSE Interactive Multi-Layer Practice Studio + Image Metrics Engine
   Supports: Pencil, Charcoal, Brush, Ink Pen, Eraser, Line/Ellipse/Rect,
   Color Palette, Multiple Layers, Undo/Redo, Zoom, Reference Overlay,
   Grid Overlay (Rule of Thirds / Loomis), Save to Portfolio, PNG Export,
   and Physical Artwork Upload + Real Client-side Pixel Metrics Analyzer.
   ===================================================================== */

window.AV = window.AV || {};

AV.analyzeImageFile = function (fileOrImg) {
  return new Promise((resolve) => {
    const compute = (img) => {
      try {
        const maxDim = 256;
        const scale = Math.min(1, maxDim / Math.max(img.naturalWidth || img.width || 1, img.naturalHeight || img.height || 1));
        const w = Math.max(16, Math.round((img.naturalWidth || img.width || 256) * scale));
        const h = Math.max(16, Math.round((img.naturalHeight || img.height || 256) * scale));
        const c = document.createElement("canvas");
        c.width = w;
        c.height = h;
        const ctx = c.getContext("2d", { willReadFrequently: true });
        ctx.fillStyle = "#ffffff";
        ctx.fillRect(0, 0, w, h);
        ctx.drawImage(img, 0, 0, w, h);
        const data = ctx.getImageData(0, 0, w, h).data;
        const total = w * h;
        const lums = new Float32Array(total);
        const hist = new Array(16).fill(0);
        let sum = 0, minL = 255, maxL = 0;
        let shadows = 0, mids = 0, highs = 0;
        let satSum = 0;
        let leftWeight = 0, rightWeight = 0, topWeight = 0, bottomWeight = 0;

        for (let y = 0; y < h; y++) {
          for (let x = 0; x < w; x++) {
            const idx = y * w + x;
            const p = idx * 4;
            const r = data[p], g = data[p + 1], b = data[p + 2];
            const lum = 0.299 * r + 0.587 * g + 0.114 * b;
            lums[idx] = lum;
            sum += lum;
            if (lum < minL) minL = lum;
            if (lum > maxL) maxL = lum;
            const bin = Math.min(15, Math.floor(lum / 16));
            hist[bin]++;
            if (lum < 85) shadows++;
            else if (lum < 175) mids++;
            else highs++;
            const mx = Math.max(r, g, b), mn = Math.min(r, g, b);
            satSum += mx > 0 ? ((mx - mn) / mx) * 100 : 0;
            const ink = 255 - lum;
            if (x < w / 2) leftWeight += ink; else rightWeight += ink;
            if (y < h / 2) topWeight += ink; else bottomWeight += ink;
          }
        }
        const mean = sum / total;
        let varSum = 0;
        for (let i = 0; i < total; i++) {
          const d = lums[i] - mean;
          varSum += d * d;
        }
        const std = Math.sqrt(varSum / total);

        // Edge density via simple gradient magnitude
        let edges = 0;
        for (let y = 1; y < h - 1; y++) {
          for (let x = 1; x < w - 1; x++) {
            const i = y * w + x;
            const gx = Math.abs(lums[i + 1] - lums[i - 1]);
            const gy = Math.abs(lums[i + w] - lums[i - w]);
            if (gx + gy > 34) edges++;
          }
        }
        const lrTotal = leftWeight + rightWeight + 1;
        const tbTotal = topWeight + bottomWeight + 1;
        const lrImbalance = Math.abs(leftWeight - rightWeight) / lrTotal;
        const tbImbalance = Math.abs(topWeight - bottomWeight) / tbTotal;
        const balance = Math.max(20, Math.min(100, 100 - (lrImbalance * 70 + tbImbalance * 45)));

        resolve({
          width: img.naturalWidth || img.width || w,
          height: img.naturalHeight || img.height || h,
          mean_luminance: Math.round(mean * 10) / 10,
          contrast_std: Math.round(std * 10) / 10,
          dynamic_range: Math.round(maxL - minL),
          shadow_pct: Math.round((shadows / total) * 1000) / 10,
          midtone_pct: Math.round((mids / total) * 1000) / 10,
          highlight_pct: Math.round((highs / total) * 1000) / 10,
          edge_density: Math.round((edges / total) * 1000) / 10,
          avg_saturation: Math.round((satSum / total) * 10) / 10,
          balance_score: Math.round(balance * 10) / 10,
          histogram: hist,
          analysis_source: "browser_canvas_scan",
        });
      } catch (_) {
        resolve({});
      }
    };

    if (fileOrImg instanceof File || fileOrImg instanceof Blob) {
      const url = URL.createObjectURL(fileOrImg);
      const img = new Image();
      img.onload = () => {
        const out = compute(img);
        URL.revokeObjectURL(url);
        resolve(out);
      };
      img.onerror = () => { URL.revokeObjectURL(url); resolve({}); };
      img.src = url;
    } else if (fileOrImg && (fileOrImg.tagName === "CANVAS" || fileOrImg.tagName === "IMG")) {
      compute(fileOrImg);
    } else {
      resolve({});
    }
  });
};

AV.renderPracticeStudio = async function (container) {
  const mediums = await AV.ensureMediums();
  const mediumOptions = mediums.map((m) => `<option value="${m.id}">${AV.esc(m.name)}</option>`).join("");

  const palette = [
    "#111111", "#2e2e2e", "#525252", "#787878", "#a3a3a3", "#d4d4d4", "#f2f0ec", "#ffffff",
    "#4a2f22", "#8c5a3c", "#b88a5a", "#6e2c26", "#a83e32", "#1e3a5f", "#3a6b8c", "#2d5a43",
    "#6b8e4e", "#c99a2e", "#6d4675", "#d9c2a3",
  ];

  container.innerHTML = `
    <div class="page-header">
      <div>
        <div class="eyebrow">Interactive Digital Atelier</div>
        <h1>Practice Studio</h1>
        <p class="muted small" style="margin:6px 0 0;">Draw with multi-layer tools, trace references, export PNGs, or upload physical drawings straight into your portfolio.</p>
      </div>
      <div class="flex gap-2 wrap">
        <span class="badge badge-outline" id="studio-timer-badge">Session: 00:00</span>
        <button class="btn" id="studio-upload-physical-btn">${AV.icon("upload")} Upload Physical Work</button>
        <button class="btn" id="studio-export-btn">Export PNG</button>
        <button class="btn btn-primary" id="studio-save-btn">Save to Portfolio</button>
      </div>
    </div>

    <div class="studio-shell">
      <!-- Left Tool Dock -->
      <div class="card flex-col gap-3" style="padding:16px;">
        <div>
          <div class="eyebrow mb-2">Tools</div>
          <div class="grid" style="grid-template-columns:1fr 1fr;gap:6px;" id="studio-tools">
            <button class="btn btn-sm btn-primary" data-tool="pencil">Pencil</button>
            <button class="btn btn-sm" data-tool="charcoal">Charcoal</button>
            <button class="btn btn-sm" data-tool="brush">Brush</button>
            <button class="btn btn-sm" data-tool="ink">Ink Pen</button>
            <button class="btn btn-sm" data-tool="eraser">Eraser</button>
            <button class="btn btn-sm" data-tool="line">Line</button>
            <button class="btn btn-sm" data-tool="ellipse">Ellipse</button>
            <button class="btn btn-sm" data-tool="rect">Box</button>
          </div>
        </div>

        <div class="field">
          <label>Brush Size <span id="studio-size-val">4px</span></label>
          <input type="range" id="studio-size" min="1" max="60" value="4" />
        </div>

        <div class="field">
          <label>Opacity <span id="studio-opacity-val">90%</span></label>
          <input type="range" id="studio-opacity" min="5" max="100" value="90" />
        </div>

        <div>
          <div class="eyebrow mb-2">Colour Palette</div>
          <div style="display:flex;flex-wrap:wrap;gap:6px;" id="studio-palette">
            ${palette.map((c, i) => `<div class="swatch ${i === 0 ? "active" : ""}" data-color="${c}" style="background:${c};"></div>`).join("")}
          </div>
          <div class="flex items-center gap-2 mt-2">
            <input type="color" id="studio-custom-color" value="#111111" style="width:36px;height:28px;border:1px solid var(--border);background:none;cursor:pointer;" />
            <span class="tiny muted">Custom Hue</span>
          </div>
        </div>

        <div class="flex gap-2">
          <button class="btn btn-sm" style="flex:1;" id="studio-undo-btn">Undo</button>
          <button class="btn btn-sm" style="flex:1;" id="studio-redo-btn">Redo</button>
        </div>
        <button class="btn btn-sm btn-danger" id="studio-clear-btn">Clear Active Layer</button>
      </div>

      <!-- Center Canvas Viewport -->
      <div class="flex-col gap-2">
        <div class="card flex items-center justify-between wrap gap-2" style="padding:10px 14px;">
          <div class="flex items-center gap-2 wrap">
            <span class="tiny muted">Zoom</span>
            <button class="btn btn-sm" id="studio-zoom-out">−</button>
            <span class="small" id="studio-zoom-label" style="min-width:44px;text-align:center;">100%</span>
            <button class="btn btn-sm" id="studio-zoom-in">+</button>
            <button class="btn btn-sm" id="studio-zoom-reset">Fit</button>
          </div>
          <div class="flex items-center gap-2 wrap">
            <select class="select" id="studio-grid-select" style="width:auto;padding:5px 10px;font-size:12px;">
              <option value="none">No Grid</option>
              <option value="thirds">Rule of Thirds</option>
              <option value="loomis">Loomis Crosshair</option>
              <option value="square">Transfer Grid (6×4)</option>
            </select>
          </div>
        </div>
        <div class="studio-canvas-wrap" id="studio-viewport">
          <div class="studio-stage" id="studio-stage" style="width:820px;height:540px;">
            <img id="studio-ref-img" class="studio-ref-overlay" style="display:none;opacity:0.35;" alt="Reference overlay" />
            <svg id="studio-grid-svg" class="studio-overlay-grid" viewBox="0 0 820 540"></svg>
          </div>
        </div>
      </div>

      <!-- Right Layers & Reference Dock -->
      <div class="card flex-col gap-3" style="padding:16px;">
        <div>
          <div class="flex items-center justify-between mb-2">
            <div class="eyebrow">Layers</div>
            <button class="btn btn-sm" id="studio-add-layer">+ Add</button>
          </div>
          <div id="studio-layers-list" class="flex-col gap-1"></div>
        </div>

        <div style="border-top:1px solid var(--border);padding-top:14px;">
          <div class="eyebrow mb-2">Reference Image</div>
          <input type="file" id="studio-ref-input" accept="image/*" class="input" style="font-size:11.5px;padding:6px;" />
          <div class="field mt-2">
            <label>Overlay Opacity <span id="studio-ref-op-val">35%</span></label>
            <input type="range" id="studio-ref-opacity" min="0" max="100" value="35" />
          </div>
          <button class="btn btn-sm mt-2" id="studio-ref-clear" style="width:100%;">Remove Reference</button>
        </div>

        <div style="border-top:1px solid var(--border);padding-top:14px;">
          <div class="eyebrow mb-2">Quick Metadata</div>
          <div class="field mb-2">
            <label>Artwork Title</label>
            <input class="input" id="studio-title-input" placeholder="e.g. Sphere Value Study" />
          </div>
          <div class="field">
            <label>Medium</label>
            <select class="select" id="studio-medium-select">${mediumOptions}</select>
          </div>
        </div>
      </div>
    </div>
  `;

  // ---------- Canvas Studio Controller ----------
  const CW = 820, CH = 540;
  const stage = document.getElementById("studio-stage");
  const layersListEl = document.getElementById("studio-layers-list");
  let tool = "pencil";
  let color = "#111111";
  let brushSize = 4;
  let brushOpacity = 0.9;
  let zoom = 1.0;
  let layers = [];
  let activeLayerId = null;
  let layerSeq = 1;
  let drawing = false;
  let lastX = 0, lastY = 0;
  let startX = 0, startY = 0;
  let previewCanvas = document.createElement("canvas");
  previewCanvas.width = CW;
  previewCanvas.height = CH;
  previewCanvas.style.zIndex = 80;
  previewCanvas.style.pointerEvents = "none";
  stage.appendChild(previewCanvas);
  const pCtx = previewCanvas.getContext("2d");

  let undoStack = [];
  let redoStack = [];
  const startTime = Date.now();
  const timerInterval = setInterval(() => {
    const badge = document.getElementById("studio-timer-badge");
    if (!badge) { clearInterval(timerInterval); return; }
    const sec = Math.floor((Date.now() - startTime) / 1000);
    const mm = String(Math.floor(sec / 60)).padStart(2, "0");
    const ss = String(sec % 60).padStart(2, "0");
    badge.textContent = `Session: ${mm}:${ss}`;
  }, 1000);

  // Auto-scale stage nicely inside narrower viewports
  const viewport = document.getElementById("studio-viewport");
  const applyZoom = () => {
    const availW = Math.max(300, viewport.clientWidth - 20);
    const baseFit = Math.min(1, availW / CW);
    const eff = baseFit * zoom;
    stage.style.transform = `scale(${eff.toFixed(3)})`;
    viewport.style.height = `${Math.round(CH * eff + 24)}px`;
    document.getElementById("studio-zoom-label").textContent = `${Math.round(zoom * 100)}%`;
  };
  window.addEventListener("resize", applyZoom);
  AV.state.activeStudioCleanup = () => {
    clearInterval(timerInterval);
    window.removeEventListener("resize", applyZoom);
  };

  function getActiveLayer() {
    return layers.find((l) => l.id === activeLayerId) || layers[0];
  }

  function pushUndo(layer) {
    if (!layer) return;
    undoStack.push({ layerId: layer.id, data: layer.ctx.getImageData(0, 0, CW, CH) });
    if (undoStack.length > 25) undoStack.shift();
    redoStack = [];
  }

  function renderLayersUI() {
    layersListEl.innerHTML = layers.slice().reverse().map((l) => `
      <div class="layer-row ${l.id === activeLayerId ? "active" : ""}" data-lid="${l.id}">
        <div class="flex items-center gap-2" style="min-width:0;flex:1;">
          <input type="checkbox" ${l.visible ? "checked" : ""} data-toggle-vis="${l.id}" title="Toggle visibility" />
          <span class="small" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${AV.esc(l.name)}</span>
        </div>
        ${layers.length > 1 ? `<button class="btn btn-sm btn-ghost" data-del-layer="${l.id}" style="padding:2px 6px;">×</button>` : ""}
      </div>`).join("");

    layersListEl.querySelectorAll(".layer-row").forEach((row) => {
      row.addEventListener("click", (e) => {
        if (e.target.dataset.toggleVis || e.target.dataset.delLayer) return;
        activeLayerId = Number(row.dataset.lid);
        renderLayersUI();
      });
    });
    layersListEl.querySelectorAll("[data-toggle-vis]").forEach((cb) => {
      cb.addEventListener("change", () => {
        const lyr = layers.find((x) => x.id === Number(cb.dataset.toggleVis));
        if (lyr) { lyr.visible = cb.checked; lyr.canvas.style.display = lyr.visible ? "block" : "none"; }
      });
    });
    layersListEl.querySelectorAll("[data-del-layer]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = Number(btn.dataset.delLayer);
        if (layers.length <= 1) return;
        const idx = layers.findIndex((x) => x.id === id);
        if (idx >= 0) {
          layers[idx].canvas.remove();
          layers.splice(idx, 1);
          if (activeLayerId === id) activeLayerId = layers[layers.length - 1].id;
          renderLayersUI();
        }
      });
    });
  }

  function addLayer(name, fillWhite = false) {
    const id = layerSeq++;
    const canvas = document.createElement("canvas");
    canvas.width = CW;
    canvas.height = CH;
    canvas.style.zIndex = id;
    const ctx = canvas.getContext("2d", { willReadFrequently: true });
    if (fillWhite) {
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(0, 0, CW, CH);
    }
    stage.insertBefore(canvas, previewCanvas);
    const lyr = { id, name: name || `Layer ${id}`, canvas, ctx, visible: true };
    layers.push(lyr);
    activeLayerId = id;
    renderLayersUI();
    return lyr;
  }

  addLayer("Background Paper", true);
  addLayer("Sketch Layer");
  applyZoom();

  function getPointerPos(e) {
    const rect = stage.getBoundingClientRect();
    const x = ((e.clientX - rect.left) / rect.width) * CW;
    const y = ((e.clientY - rect.top) / rect.height) * CH;
    return [x, y];
  }

  function drawStrokeSegment(ctx, x0, y0, x1, y1) {
    ctx.save();
    if (tool === "eraser") {
      ctx.globalCompositeOperation = "destination-out";
      ctx.strokeStyle = "rgba(0,0,0,1)";
      ctx.lineWidth = brushSize * 2.2;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
    } else if (tool === "charcoal") {
      ctx.strokeStyle = color;
      ctx.globalAlpha = brushOpacity * 0.32;
      ctx.lineWidth = brushSize * 1.8;
      ctx.lineCap = "round";
      for (let k = 0; k < 3; k++) {
        const ox = (Math.random() - 0.5) * brushSize * 0.8;
        const oy = (Math.random() - 0.5) * brushSize * 0.8;
        ctx.beginPath(); ctx.moveTo(x0 + ox, y0 + oy); ctx.lineTo(x1 + ox, y1 + oy); ctx.stroke();
      }
    } else if (tool === "pencil") {
      ctx.strokeStyle = color;
      ctx.globalAlpha = brushOpacity * 0.65;
      ctx.lineWidth = Math.max(0.8, brushSize * 0.75);
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
    } else if (tool === "ink") {
      ctx.strokeStyle = color;
      ctx.globalAlpha = 1;
      ctx.lineWidth = Math.max(1, brushSize);
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
    } else {
      ctx.strokeStyle = color;
      ctx.globalAlpha = brushOpacity;
      ctx.lineWidth = brushSize * 1.4;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
    }
    ctx.restore();
  }

  function drawShape(ctx, x0, y0, x1, y1) {
    ctx.save();
    ctx.strokeStyle = color;
    ctx.globalAlpha = brushOpacity;
    ctx.lineWidth = Math.max(1, brushSize);
    ctx.beginPath();
    if (tool === "line") {
      ctx.moveTo(x0, y0); ctx.lineTo(x1, y1);
    } else if (tool === "rect") {
      ctx.rect(x0, y0, x1 - x0, y1 - y0);
    } else if (tool === "ellipse") {
      const rx = Math.abs(x1 - x0) / 2, ry = Math.abs(y1 - y0) / 2;
      ctx.ellipse((x0 + x1) / 2, (y0 + y1) / 2, Math.max(1, rx), Math.max(1, ry), 0, 0, Math.PI * 2);
    }
    ctx.stroke();
    ctx.restore();
  }

  const isShapeTool = () => tool === "line" || tool === "rect" || tool === "ellipse";

  stage.addEventListener("pointerdown", (e) => {
    const lyr = getActiveLayer();
    if (!lyr || !lyr.visible) { AV.toast("Select a visible layer first.", "error"); return; }
    drawing = true;
    stage.setPointerCapture(e.pointerId);
    [startX, startY] = getPointerPos(e);
    lastX = startX; lastY = startY;
    pushUndo(lyr);
    if (!isShapeTool()) {
      drawStrokeSegment(lyr.ctx, lastX, lastY, lastX + 0.1, lastY + 0.1);
    }
  });

  stage.addEventListener("pointermove", (e) => {
    if (!drawing) return;
    const [x, y] = getPointerPos(e);
    if (isShapeTool()) {
      pCtx.clearRect(0, 0, CW, CH);
      drawShape(pCtx, startX, startY, x, y);
    } else {
      const lyr = getActiveLayer();
      if (lyr) drawStrokeSegment(lyr.ctx, lastX, lastY, x, y);
      lastX = x; lastY = y;
    }
  });

  const endDraw = (e) => {
    if (!drawing) return;
    drawing = false;
    if (isShapeTool()) {
      const [x, y] = getPointerPos(e);
      pCtx.clearRect(0, 0, CW, CH);
      const lyr = getActiveLayer();
      if (lyr) drawShape(lyr.ctx, startX, startY, x, y);
    }
  };
  stage.addEventListener("pointerup", endDraw);
  stage.addEventListener("pointercancel", endDraw);

  // Tool controls
  document.getElementById("studio-tools").querySelectorAll("button").forEach((btn) => {
    btn.addEventListener("click", () => {
      tool = btn.dataset.tool;
      document.getElementById("studio-tools").querySelectorAll("button").forEach((b) => b.classList.remove("btn-primary"));
      btn.classList.add("btn-primary");
    });
  });

  document.getElementById("studio-size").addEventListener("input", (e) => {
    brushSize = Number(e.target.value);
    document.getElementById("studio-size-val").textContent = `${brushSize}px`;
  });
  document.getElementById("studio-opacity").addEventListener("input", (e) => {
    brushOpacity = Number(e.target.value) / 100;
    document.getElementById("studio-opacity-val").textContent = `${e.target.value}%`;
  });

  document.getElementById("studio-palette").querySelectorAll(".swatch").forEach((sw) => {
    sw.addEventListener("click", () => {
      color = sw.dataset.color;
      document.getElementById("studio-custom-color").value = color;
      document.getElementById("studio-palette").querySelectorAll(".swatch").forEach((s) => s.classList.remove("active"));
      sw.classList.add("active");
    });
  });
  document.getElementById("studio-custom-color").addEventListener("input", (e) => { color = e.target.value; });

  document.getElementById("studio-add-layer").addEventListener("click", () => addLayer());
  document.getElementById("studio-undo-btn").addEventListener("click", () => {
    const snap = undoStack.pop();
    if (!snap) return;
    const lyr = layers.find((l) => l.id === snap.layerId);
    if (!lyr) return;
    redoStack.push({ layerId: lyr.id, data: lyr.ctx.getImageData(0, 0, CW, CH) });
    lyr.ctx.putImageData(snap.data, 0, 0);
  });
  document.getElementById("studio-redo-btn").addEventListener("click", () => {
    const snap = redoStack.pop();
    if (!snap) return;
    const lyr = layers.find((l) => l.id === snap.layerId);
    if (!lyr) return;
    undoStack.push({ layerId: lyr.id, data: lyr.ctx.getImageData(0, 0, CW, CH) });
    lyr.ctx.putImageData(snap.data, 0, 0);
  });
  document.getElementById("studio-clear-btn").addEventListener("click", () => {
    const lyr = getActiveLayer();
    if (!lyr) return;
    pushUndo(lyr);
    lyr.ctx.clearRect(0, 0, CW, CH);
    if (lyr.id === layers[0].id) { lyr.ctx.fillStyle = "#ffffff"; lyr.ctx.fillRect(0, 0, CW, CH); }
  });

  // Zoom controls
  document.getElementById("studio-zoom-in").addEventListener("click", () => { zoom = Math.min(2.4, zoom + 0.15); applyZoom(); });
  document.getElementById("studio-zoom-out").addEventListener("click", () => { zoom = Math.max(0.5, zoom - 0.15); applyZoom(); });
  document.getElementById("studio-zoom-reset").addEventListener("click", () => { zoom = 1.0; applyZoom(); });

  // Grid overlay
  document.getElementById("studio-grid-select").addEventListener("change", (e) => {
    const svg = document.getElementById("studio-grid-svg");
    const v = e.target.value;
    if (v === "thirds") {
      svg.innerHTML = `<g stroke="#111" stroke-opacity="0.35" stroke-width="1" stroke-dasharray="6 4">
        <line x1="${CW/3}" y1="0" x2="${CW/3}" y2="${CH}"/><line x1="${2*CW/3}" y1="0" x2="${2*CW/3}" y2="${CH}"/>
        <line x1="0" y1="${CH/3}" x2="${CW}" y2="${CH/3}"/><line x1="0" y1="${2*CH/3}" x2="${CW}" y2="${2*CH/3}"/></g>`;
    } else if (v === "loomis") {
      svg.innerHTML = `<g stroke="#111" stroke-opacity="0.4" stroke-width="1.2">
        <circle cx="${CW/2}" cy="${CH/2 - 25}" r="145" fill="none" stroke-dasharray="5 4"/>
        <line x1="${CW/2}" y1="20" x2="${CW/2}" y2="${CH-20}"/>
        <line x1="${CW/2-180}" y1="${CH/2-25}" x2="${CW/2+180}" y2="${CH/2-25}"/>
        <line x1="${CW/2-135}" y1="${CH/2+55}" x2="${CW/2+135}" y2="${CH/2+55}" stroke-dasharray="4 4"/></g>`;
    } else if (v === "square") {
      let s = '<g stroke="#111" stroke-opacity="0.24" stroke-width="0.8">';
      for (let i = 1; i < 6; i++) s += `<line x1="${(CW/6)*i}" y1="0" x2="${(CW/6)*i}" y2="${CH}"/>`;
      for (let j = 1; j < 4; j++) s += `<line x1="0" y1="${(CH/4)*j}" x2="${CW}" y2="${(CH/4)*j}"/>`;
      svg.innerHTML = s + '</g>';
    } else svg.innerHTML = "";
  });

  // Reference image overlay
  let refFile = null;
  document.getElementById("studio-ref-input").addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (!file) return;
    refFile = file;
    const img = document.getElementById("studio-ref-img");
    img.src = URL.createObjectURL(file);
    img.style.display = "block";
  });
  document.getElementById("studio-ref-opacity").addEventListener("input", (e) => {
    document.getElementById("studio-ref-img").style.opacity = (Number(e.target.value) / 100).toFixed(2);
    document.getElementById("studio-ref-op-val").textContent = `${e.target.value}%`;
  });
  document.getElementById("studio-ref-clear").addEventListener("click", () => {
    refFile = null;
    const img = document.getElementById("studio-ref-img");
    img.style.display = "none"; img.src = "";
    document.getElementById("studio-ref-input").value = "";
  });

  function flattenCanvas() {
    const out = document.createElement("canvas");
    out.width = CW; out.height = CH;
    const ctx = out.getContext("2d");
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, CW, CH);
    layers.forEach((l) => { if (l.visible) ctx.drawImage(l.canvas, 0, 0); });
    return out;
  }

  // Export PNG
  document.getElementById("studio-export-btn").addEventListener("click", () => {
    const out = flattenCanvas();
    const link = document.createElement("a");
    link.download = `${(document.getElementById("studio-title-input").value.trim() || "artverse-practice").replace(/\s+/g, "_")}.png`;
    link.href = out.toDataURL("image/png");
    link.click();
    AV.toast("Artwork exported as PNG.", "ok");
  });

  // Save directly to portfolio + run optional AI heuristic scan
  document.getElementById("studio-save-btn").addEventListener("click", async () => {
    const btn = document.getElementById("studio-save-btn");
    const title = document.getElementById("studio-title-input").value.trim() || `Studio Study ${new Date().toLocaleDateString()}`;
    const mediumId = document.getElementById("studio-medium-select").value;
    const elapsedMin = Math.max(1, Math.round((Date.now() - startTime) / 60000));
    const flat = flattenCanvas();
    btn.disabled = true; btn.textContent = "Saving…";
    try {
      const metrics = await AV.analyzeImageFile(flat);
      const fd = new FormData();
      fd.append("title", title);
      fd.append("medium_id", mediumId);
      fd.append("source", "studio");
      fd.append("category_tag", "Practice Study");
      fd.append("practice_minutes", String(elapsedMin));
      fd.append("image_data_url", flat.toDataURL("image/png"));
      fd.append("image_metrics", JSON.stringify(metrics));
      fd.append("run_ai_feedback", "true");
      if (refFile) {
        fd.append("reference_image", refFile);
        const rm = await AV.analyzeImageFile(refFile);
        fd.append("reference_metrics", JSON.stringify(rm));
      }
      const res = await AV.api("/api/artworks/upload/", { method: "POST", body: fd });
      AV.toast(`Saved "${res.artwork.title}" to Portfolio with AI-assisted feedback.`, "ok");
      AV.showAchievements(res.new_achievements);
    } catch (err) {
      AV.toast(err.message, "error");
    } finally {
      btn.disabled = false; btn.textContent = "Save to Portfolio";
    }
  });

  // Upload Physical Artwork modal
  document.getElementById("studio-upload-physical-btn").addEventListener("click", () => {
    AV.openUploadArtworkModal(() => AV.toast("Physical artwork added to your Portfolio!", "ok"));
  });
};

AV.openUploadArtworkModal = async function (onSuccess, parentArtwork = null) {
  const mediums = await AV.ensureMediums();
  AV.openModal(`
    <div class="flex items-center justify-between mb-3">
      <div>
        <div class="eyebrow">${parentArtwork ? "New Revision (Preserves History)" : "Upload Artwork"}</div>
        <h3>${parentArtwork ? `Revision for "${AV.esc(parentArtwork.title)}"` : "Add Artwork to Portfolio"}</h3>
      </div>
      <button class="btn btn-sm btn-ghost" onclick="AV.closeModal()">Close</button>
    </div>
    <form id="upload-art-form" class="flex-col gap-3">
      <div class="grid grid-2">
        <div class="field">
          <label>Artwork Title *</label>
          <input class="input" name="title" required value="${parentArtwork ? AV.esc(parentArtwork.title) : ""}" placeholder="e.g. Loomis 3/4 Portrait Study" />
        </div>
        <div class="field">
          <label>Medium</label>
          <select class="select" name="medium_id">
            ${mediums.map((m) => `<option value="${m.id}" ${parentArtwork && parentArtwork.medium_id === m.id ? "selected" : ""}>${AV.esc(m.name)}</option>`).join("")}
          </select>
        </div>
      </div>
      <div class="grid grid-2">
        <div class="field">
          <label>Artwork Image (JPG, PNG, WebP) *</label>
          <input class="input" type="file" name="image" accept="image/*" required />
        </div>
        <div class="field">
          <label>Reference Image (Optional, for AI comparison)</label>
          <input class="input" type="file" name="reference_image" accept="image/*" />
        </div>
      </div>
      <div class="grid grid-3">
        <div class="field">
          <label>Creation Date</label>
          <input class="input" type="date" name="creation_date" value="${new Date().toISOString().slice(0, 10)}" />
        </div>
        <div class="field">
          <label>Category</label>
          <select class="select" name="category_tag">
            <option>Study</option><option>Portrait</option><option>Shading</option>
            <option>Proportions</option><option>Landscape</option><option>Still Life</option>
            <option>Masterpiece</option><option>Assignment</option>
          </select>
        </div>
        <div class="field">
          <label>Difficulty Level</label>
          <select class="select" name="difficulty_level">
            <option>Level 1 – Absolute Beginner</option>
            <option>Level 2 – Basic Skills</option>
            <option>Level 3 – Foundation</option>
            <option>Level 4 – Intermediate</option>
            <option>Level 5 – Advanced</option>
            <option>Level 6 – Expert</option>
            <option>Level 7 – Professional Mastery</option>
          </select>
        </div>
      </div>
      <div class="field">
        <label>Description &amp; Notes</label>
        <textarea class="textarea" name="description" placeholder="What did you focus on? Paper stock, lighting, challenges..."></textarea>
      </div>
      <div class="flex gap-3 wrap">
        <label class="flex items-center gap-1 small"><input type="checkbox" name="is_portrait" value="true" /> Portrait artwork</label>
        <label class="flex items-center gap-1 small"><input type="checkbox" name="is_professional_project" value="true" /> Professional capstone</label>
        <label class="flex items-center gap-1 small"><input type="checkbox" name="run_ai_feedback" value="true" checked /> Run AI-assisted feedback</label>
      </div>
      <div class="flex justify-between mt-2">
        <button type="button" class="btn" onclick="AV.closeModal()">Cancel</button>
        <button type="submit" class="btn btn-primary" id="upload-art-submit">Save to Portfolio</button>
      </div>
    </form>
  `);

  document.getElementById("upload-art-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = e.target;
    const btn = document.getElementById("upload-art-submit");
    btn.disabled = true; btn.textContent = "Analyzing & Uploading…";
    try {
      const fd = new FormData(form);
      if (parentArtwork) fd.append("parent_artwork_id", String(parentArtwork.id));
      const imgFile = form.image.files[0];
      if (imgFile) {
        const m = await AV.analyzeImageFile(imgFile);
        fd.append("image_metrics", JSON.stringify(m));
      }
      const refFile = form.reference_image.files[0];
      if (refFile) {
        const rm = await AV.analyzeImageFile(refFile);
        fd.append("reference_metrics", JSON.stringify(rm));
      }
      const res = await AV.api("/api/artworks/upload/", { method: "POST", body: fd });
      AV.closeModal();
      AV.showAchievements(res.new_achievements);
      if (onSuccess) onSuccess(res.artwork);
    } catch (err) {
      AV.toast(err.message, "error");
    } finally {
      btn.disabled = false; btn.textContent = "Save to Portfolio";
    }
  });
};
