/* =====================================================================
   ARTVERSE Studio, Portfolio, Comparison, Progress & Skill Pages
   9. Practice Studio  10. Assignments  11. Daily Challenges
   12. Artwork Portfolio  13. Artwork Comparison
   14. Progress Dashboard  15. Skill Assessment
   ===================================================================== */

window.AV = window.AV || {};
AV.pages = AV.pages || {};

/* 9. PRACTICE STUDIO */
AV.pages.studio = function (el) {
  AV.renderPracticeStudio(el);
};

/* 10. ASSIGNMENTS PAGE */
AV.pages.assignments = async function (el) {
  const { assignments } = await AV.api("/api/assignments/");
  el.innerHTML = `
    <div class="page-header">
      <div>
        <div class="eyebrow">Homework &amp; Critique Queue</div>
        <h1>Assignments</h1>
        <p class="muted small mt-1">Submit physical photos or digital studies to earn verified instructor critiques (separate from AI-assisted feedback).</p>
      </div>
    </div>
    <div class="flex-col gap-3">
      ${assignments.length ? assignments.map((a) => `
        <div class="card">
          <div class="flex justify-between items-start wrap gap-3">
            <div style="flex:1;min-width:260px;">
              <div class="flex gap-2 items-center wrap">
                <span class="badge">${AV.esc(a.course_title)}</span>
                <span class="badge badge-outline">${AV.esc(a.medium_name)}</span>
                <span class="badge ${a.status === "reviewed" ? "badge-ok" : a.status === "submitted" ? "badge-warn" : ""}">${AV.esc(a.status)}</span>
              </div>
              <h3 class="mt-2">${AV.esc(a.assignment_title)}</h3>
              <p class="small muted mt-1">${AV.esc(a.brief)}</p>
              ${(a.criteria || []).length ? `<div class="flex gap-1 wrap mt-2">${a.criteria.map((c) => `<span class="tiny badge">✓ ${AV.esc(c)}</span>`).join("")}</div>` : ""}
            </div>
            <div class="flex gap-2">
              <button class="btn btn-sm" onclick="AV.navigate('/lesson/${a.lesson_id}')">Open Lesson</button>
              <button class="btn btn-sm btn-primary" onclick="AV.openAssignModal(${a.lesson_id}, '${AV.esc(a.assignment_title).replace(/'/g, "\\'")}')">Submit Work</button>
            </div>
          </div>
          ${(a.submissions || []).map((s) => `
            <div class="mt-2 ${s.teacher_feedback ? "notice notice-teacher" : "notice"}">
              <div class="flex justify-between tiny">
                <strong>${s.teacher_feedback ? "Verified Instructor Assessment" : "Submitted — Awaiting Instructor Review"}</strong>
                <span class="muted">${AV.formatDate(s.submitted_at)}${s.teacher_grade !== null ? ` · Grade: ${s.teacher_grade}/100` : ""}</span>
              </div>
              ${s.notes ? `<div class="small mt-1">Student note: ${AV.esc(s.notes)}</div>` : ""}
              ${s.teacher_feedback ? `<div class="small mt-1"><strong>Feedback:</strong> ${AV.esc(s.teacher_feedback)}</div>` : ""}
            </div>`).join("")}
        </div>`).join("") : `<div class="empty-state">Enroll in a course to unlock structured homework assignments.</div>`}
    </div>
  `;
};

AV.openAssignModal = function (lessonId, title) {
  AV.openModal(`
    <div class="flex justify-between items-center mb-3">
      <div><div class="eyebrow">Submit Assignment</div><h3>${AV.esc(title)}</h3></div>
      <button class="btn btn-sm btn-ghost" onclick="AV.closeModal()">Close</button>
    </div>
    <form id="assign-sub-form" class="flex-col gap-3">
      <div class="field"><label>Upload Finished Work (JPG/PNG/WebP)</label><input class="input" type="file" name="image" accept="image/*" required /></div>
      <div class="field"><label>Notes for Instructor</label><textarea class="textarea" name="notes" placeholder="Materials used, time taken, and areas where you want critique..."></textarea></div>
      <button class="btn btn-primary" type="submit">Submit for Review</button>
    </form>`);
  document.getElementById("assign-sub-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const fd = new FormData(e.target);
      const out = await AV.api(`/api/assignments/${lessonId}/submit/`, { method: "POST", body: fd });
      AV.closeModal();
      AV.toast("Assignment submitted!", "ok");
      AV.showAchievements(out.new_achievements);
      AV.pages.assignments(document.getElementById("page-content"));
    } catch (err) {
      AV.toast(err.message, "error");
    }
  });
};

/* 11. DAILY & WEEKLY CHALLENGES */
AV.pages.challenges = async function (el) {
  const data = await AV.api("/api/challenges/");
  const renderCard = (c) => `
    <div class="card flex-col justify-between">
      <div>
        <div class="plate-frame mb-2"><img src="/plates/${AV.esc(c.plate_key)}.svg?v=3" alt="${AV.esc(c.title)}"/></div>
        <div class="flex justify-between items-center gap-1 wrap">
          <span class="badge ${c.is_featured_now ? "badge-solid" : ""}">${c.is_featured_now ? (c.challenge_type === "daily" ? "Today's Featured" : "This Week") : c.challenge_type}</span>
          <span class="badge ${c.completed ? "badge-ok" : "badge-outline"}">${c.completed ? "Completed" : `${c.estimated_minutes} min`}</span>
        </div>
        <h3 class="mt-2">${AV.esc(c.title)}</h3>
        <p class="small muted mt-1">${AV.esc(c.description)}</p>
        <div class="tiny muted mt-2">Target Skill: <strong>${AV.esc(c.target_skill)}</strong> · ${AV.esc(c.difficulty)}</div>
      </div>
      <div class="flex gap-2 mt-3">
        <button class="btn btn-sm btn-primary" style="flex:1;" onclick="AV.openChallengeModal(${c.id}, '${AV.esc(c.title).replace(/'/g, "\\'")}')">Upload Completed Work</button>
        <button class="btn btn-sm" onclick="AV.navigate('/studio')">Studio</button>
      </div>
    </div>`;

  el.innerHTML = `
    <div class="page-header">
      <div>
        <div class="eyebrow">Build Consistency</div>
        <h1>Daily &amp; Weekly Art Challenges</h1>
        <p class="muted small mt-1">Focused prompts to sharpen lines, forms, shading, portraits, and creative fluency.</p>
      </div>
    </div>
    <h2 class="mb-2">Daily Challenges</h2>
    <div class="grid grid-auto-lg mb-4">${(data.daily || []).map(renderCard).join("")}</div>
    <h2 class="mb-2">Weekly Deep Studies</h2>
    <div class="grid grid-auto-lg">${(data.weekly || []).map(renderCard).join("")}</div>
  `;
};

AV.openChallengeModal = function (id, title) {
  AV.openModal(`
    <div class="flex justify-between items-center mb-3">
      <div><div class="eyebrow">Challenge Submission</div><h3>${AV.esc(title)}</h3></div>
      <button class="btn btn-sm btn-ghost" onclick="AV.closeModal()">Close</button>
    </div>
    <form id="ch-form" class="flex-col gap-3">
      <div class="field"><label>Upload Artwork Photo (optional or required for portfolio)</label><input class="input" type="file" name="image" accept="image/*" /></div>
      <div class="field"><label>Practice Notes</label><textarea class="textarea" name="notes" placeholder="What did you observe or improve?"></textarea></div>
      <button class="btn btn-primary" type="submit">Log Challenge Completion</button>
    </form>`);
  document.getElementById("ch-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const fd = new FormData(e.target);
      const out = await AV.api(`/api/challenges/${id}/submit/`, { method: "POST", body: fd });
      AV.closeModal();
      AV.toast("Challenge logged and streak updated!", "ok");
      AV.showAchievements(out.new_achievements);
      AV.pages.challenges(document.getElementById("page-content"));
    } catch (err) {
      AV.toast(err.message, "error");
    }
  });
};

/* 12. PERSONAL ARTWORK PORTFOLIO (with non-destructive versioning & AI feedback!) */
AV.pages.portfolio = async function (el) {
  const [meds, res] = await Promise.all([AV.ensureMediums(), AV.api("/api/artworks/")]);
  let mediumFilter = "all";
  let q = "";

  const renderGrid = () => {
    const list = (res.artworks || []).filter((a) => {
      const okM = mediumFilter === "all" || String(a.medium_id) === mediumFilter;
      const okQ = !q || a.title.toLowerCase().includes(q) || (a.medium_name || "").toLowerCase().includes(q);
      return okM && okQ;
    });
    document.getElementById("portfolio-grid").innerHTML = list.length ? list.map((a) => `
      <div class="card card-hover flex-col justify-between" onclick="AV.openArtworkDetail(${a.id})">
        <div>
          <div class="artwork-thumb mb-2"><img src="${AV.esc(a.image_url)}" alt="${AV.esc(a.title)}"/></div>
          <div class="flex justify-between items-center gap-1 wrap">
            <span class="badge">${AV.esc(a.medium_name)}</span>
            <span class="badge badge-outline">v${a.version_number}</span>
          </div>
          <h3 class="mt-2">${AV.esc(a.title)}</h3>
          <div class="tiny muted mt-1">${AV.formatDate(a.creation_date)} · ${AV.esc(a.category_tag)}</div>
        </div>
        <div class="flex justify-between items-center mt-2 tiny muted">
          <span>${a.feedback_count} feedback(s)</span>
          ${a.has_teacher_review ? `<span class="badge badge-ok">Teacher Verified</span>` : `<span>AI / Notes →</span>`}
        </div>
      </div>`).join("") : `
      <div class="empty-state" style="grid-column:1/-1;">
        <p>Your personal portfolio is empty.</p>
        <div class="flex gap-2 justify-between mt-3" style="justify-content:center;">
          <button class="btn btn-primary" onclick="AV.openUploadArtworkModal(() => AV.pages.portfolio(document.getElementById('page-content')))">Upload Physical Artwork</button>
          <button class="btn" onclick="AV.navigate('/studio')">Draw in Studio</button>
        </div>
      </div>`;
  };

  el.innerHTML = `
    <div class="page-header">
      <div>
        <div class="eyebrow">Version-Protected Gallery</div>
        <h1>Personal Artwork Portfolio (${res.total})</h1>
        <p class="muted small mt-1">Previous versions are never overwritten. Upload revisions, inspect AI-assisted analysis, and compare growth over time.</p>
      </div>
      <div class="flex gap-2 wrap">
        <button class="btn" onclick="AV.navigate('/compare')">Compare Artworks</button>
        <button class="btn btn-primary" id="pf-upload-btn">${AV.icon("upload")} Upload Artwork</button>
      </div>
    </div>
    <div class="flex gap-2 wrap mb-3">
      <input class="input" id="pf-search" placeholder="Search portfolio..." style="max-width:260px;" />
      <select class="select" id="pf-medium" style="max-width:240px;">
        <option value="all">All Mediums</option>
        ${meds.map((m) => `<option value="${m.id}">${AV.esc(m.name)}</option>`).join("")}
      </select>
    </div>
    <div class="grid grid-auto-lg" id="portfolio-grid"></div>
  `;

  document.getElementById("pf-upload-btn").addEventListener("click", () => AV.openUploadArtworkModal(() => AV.pages.portfolio(el)));
  document.getElementById("pf-search").addEventListener("input", (e) => { q = e.target.value.trim().toLowerCase(); renderGrid(); });
  document.getElementById("pf-medium").addEventListener("change", (e) => { mediumFilter = e.target.value; renderGrid(); });
  renderGrid();
};

AV.openArtworkDetail = async function (id) {
  const { artwork: a } = await AV.api(`/api/artworks/${id}/`);
  const metrics = a.image_metrics || {};

  AV.openModal(`
    <div class="flex justify-between items-start gap-2 mb-3">
      <div>
        <div class="eyebrow">${AV.esc(a.medium_name)} · Version ${a.version_number} · ${AV.formatDate(a.creation_date)}</div>
        <h2>${AV.esc(a.title)}</h2>
      </div>
      <button class="btn btn-sm btn-ghost" onclick="AV.closeModal()">Close</button>
    </div>

    <div class="grid grid-2 gap-3">
      <div>
        <div style="border:1px solid var(--border);border-radius:8px;overflow:hidden;background:var(--bg-subtle);">
          <img src="${AV.esc(a.image_url)}" alt="${AV.esc(a.title)}" style="width:100%;max-height:380px;object-fit:contain;" />
        </div>
        ${a.reference_url ? `<div class="mt-2"><div class="tiny muted mb-1">Uploaded Reference</div><img src="${AV.esc(a.reference_url)}" style="max-height:140px;border:1px solid var(--border);border-radius:6px;" /></div>` : ""}
      </div>
      <div class="flex-col gap-2">
        <div class="flex gap-1 wrap">
          <span class="badge">${AV.esc(a.difficulty_level)}</span>
          <span class="badge badge-outline">${AV.esc(a.category_tag)}</span>
          <span class="badge">${AV.esc(a.source)}</span>
        </div>
        ${a.description ? `<p class="small">${AV.esc(a.description)}</p>` : ""}
        ${metrics.histogram ? `
          <div class="mt-1">
            <div class="tiny muted mb-1">Value Luminance Histogram (Dark → Light)</div>
            ${AV.charts.valueHistogram(metrics.histogram)}
            <div class="tiny muted mt-1">Dark ${metrics.shadow_pct || 0}% · Mid ${metrics.midtone_pct || 0}% · Light ${metrics.highlight_pct || 0}% · Balance ${metrics.balance_score || 0}/100</div>
          </div>` : ""}
        <div class="flex gap-2 wrap mt-2">
          <button class="btn btn-sm btn-primary" id="run-ai-btn">${AV.icon("sparkles")} Run AI Feedback</button>
          <button class="btn btn-sm" id="add-rev-btn">Upload New Revision</button>
          <button class="btn btn-sm btn-danger" id="del-art-btn">Delete</button>
        </div>
      </div>
    </div>

    ${(a.versions || []).length > 1 ? `
      <div class="mt-3">
        <div class="eyebrow mb-2">Version History (Non-Destructive)</div>
        <div class="flex gap-2 wrap">
          ${a.versions.map((v) => `
            <div style="cursor:pointer;padding:6px;border:1px solid ${v.id === a.id ? "var(--border-strong)" : "var(--border)"};border-radius:6px;width:96px;" onclick="AV.openArtworkDetail(${v.id})">
              <img src="${AV.esc(v.image_url)}" style="width:100%;height:60px;object-fit:cover;border-radius:4px;" />
              <div class="tiny mt-1"><strong>v${v.version_number}</strong></div>
            </div>`).join("")}
        </div>
      </div>` : ""}

    <div class="mt-4">
      <div class="eyebrow mb-2">Feedback History (AI-Assisted vs Verified Teacher)</div>
      ${(a.feedbacks || []).length ? a.feedbacks.map((fb) => `
        <div class="notice ${fb.is_verified_teacher ? "notice-teacher" : "notice-ai"} mb-2">
          <div class="flex justify-between items-center wrap gap-2">
            <span class="badge ${fb.is_verified_teacher ? "badge-ok" : "badge-solid"}">
              ${fb.is_verified_teacher ? "✓ Verified Teacher Assessment" : "AI-Assisted Analysis (Not Teacher Verified)"}
            </span>
            <span class="tiny muted">${AV.formatDate(fb.created_at)}${fb.overall_score !== null ? ` · Heuristic Score: ${Math.round(fb.overall_score)}/100` : ""}</span>
          </div>
          <p class="small mt-2"><strong>${AV.esc(fb.summary)}</strong></p>
          ${!fb.is_verified_teacher ? `
            <div class="grid grid-2 gap-2 mt-2 tiny">
              <div><strong>Drawing Accuracy:</strong> ${AV.esc(fb.drawing_accuracy)}</div>
              <div><strong>Proportions:</strong> ${AV.esc(fb.proportion_analysis)}</div>
              <div><strong>Shading:</strong> ${AV.esc(fb.shading_analysis)}</div>
              <div><strong>Value Distribution:</strong> ${AV.esc(fb.value_distribution)}</div>
              <div><strong>Composition:</strong> ${AV.esc(fb.composition_feedback)}</div>
              <div><strong>Texture &amp; Edges:</strong> ${AV.esc(fb.texture_feedback)}</div>
            </div>
            ${fb.reference_comparison && fb.reference_comparison.has_reference ? `
              <div class="small mt-2" style="padding:8px;border:1px solid var(--border);border-radius:4px;">
                <strong>Reference Comparison:</strong> ${AV.esc(fb.reference_comparison.note)}
              </div>` : ""}
            <div class="grid grid-2 gap-2 mt-2 small">
              <div><strong>Strengths</strong><ul style="margin:4px 0 0;padding-left:16px;">${(fb.strengths || []).map((s) => `<li>${AV.esc(s)}</li>`).join("")}</ul></div>
              <div><strong>Areas to Improve</strong><ul style="margin:4px 0 0;padding-left:16px;">${(fb.improvements || []).map((s) => `<li>${AV.esc(s)}</li>`).join("")}</ul></div>
            </div>
            <div class="small mt-2"><strong>Suggested Exercises:</strong> ${(fb.suggested_exercises || []).map((x) => AV.esc(x)).join(" · ")}</div>
          ` : ""}
          <div class="tiny muted mt-2" style="font-style:italic;">${AV.esc(fb.disclaimer)}</div>
        </div>`).join("") : `<div class="empty-state">No feedback yet. Click "Run AI Feedback" above to scan values, contrast, balance, and edge density.</div>`}
    </div>
  `, { large: true });

  document.getElementById("run-ai-btn").addEventListener("click", async () => {
    const btn = document.getElementById("run-ai-btn");
    btn.disabled = true; btn.textContent = "Analyzing…";
    try {
      // Attempt client pixel scan on the loaded artwork image
      const img = new Image();
      img.crossOrigin = "anonymous";
      await new Promise((res) => { img.onload = res; img.onerror = res; img.src = a.image_url; });
      const scanMetrics = img.naturalWidth ? await AV.analyzeImageFile(img) : a.image_metrics;
      let refMetrics = {};
      if (a.reference_url) {
        const rImg = new Image();
        rImg.crossOrigin = "anonymous";
        await new Promise((res) => { rImg.onload = res; rImg.onerror = res; rImg.src = a.reference_url; });
        if (rImg.naturalWidth) refMetrics = await AV.analyzeImageFile(rImg);
      }
      await AV.api(`/api/artworks/${a.id}/ai-feedback/`, {
        method: "POST",
        body: { image_metrics: scanMetrics, reference_metrics: refMetrics },
      });
      AV.toast("AI-assisted critique generated.", "ok");
      AV.openArtworkDetail(a.id);
    } catch (err) {
      AV.toast(err.message, "error");
      btn.disabled = false; btn.textContent = "Run AI Feedback";
    }
  });

  document.getElementById("add-rev-btn").addEventListener("click", () => {
    AV.closeModal();
    AV.openUploadArtworkModal(() => AV.pages.portfolio(document.getElementById("page-content")), a);
  });

  document.getElementById("del-art-btn").addEventListener("click", async () => {
    if (!confirm(`Remove "${a.title}" v${a.version_number} from your portfolio?`)) return;
    await AV.api(`/api/artworks/${a.id}/`, { method: "DELETE" });
    AV.closeModal();
    AV.toast("Artwork removed.");
    AV.pages.portfolio(document.getElementById("page-content"));
  });
};

/* 13. ARTWORK COMPARISON (Interactive Before/After Slider) */
AV.pages.compare = async function (el) {
  const [artsRes, compsRes] = await Promise.all([AV.api("/api/artworks/"), AV.api("/api/comparisons/")]);
  const arts = artsRes.artworks || [];
  let beforeId = arts.length >= 2 ? arts[arts.length - 1].id : (arts[0]?.id || "");
  let afterId = arts.length >= 1 ? arts[0].id : "";

  const drawSlider = () => {
    const b = arts.find((x) => x.id === Number(beforeId));
    const af = arts.find((x) => x.id === Number(afterId));
    const box = document.getElementById("cmp-stage");
    if (!b || !af) {
      box.innerHTML = `<div class="empty-state">Upload at least 2 artworks to compare improvement side-by-side.</div>`;
      return;
    }
    box.innerHTML = `
      <div class="compare-slider" id="active-slider">
        <img src="${AV.esc(b.image_url)}" alt="Before" />
        <div class="compare-after-mask" id="after-mask" style="clip-path:inset(0 0 0 50%);">
          <img src="${AV.esc(af.image_url)}" alt="After" />
        </div>
        <div class="compare-divider" id="cmp-line" style="left:50%;"></div>
        <div class="compare-handle" id="cmp-handle" style="left:50%;">⇄</div>
      </div>
      <div class="flex justify-between small mt-2">
        <div><strong>Before:</strong> ${AV.esc(b.title)} (${AV.formatDate(b.creation_date)})</div>
        <div><strong>After:</strong> ${AV.esc(af.title)} (${AV.formatDate(af.creation_date)})</div>
      </div>`;
    const slider = document.getElementById("active-slider");
    const update = (clientX) => {
      const rect = slider.getBoundingClientRect();
      const pct = Math.max(0, Math.min(100, ((clientX - rect.left) / rect.width) * 100));
      document.getElementById("after-mask").style.clipPath = `inset(0 0 0 ${pct}%)`;
      document.getElementById("cmp-line").style.left = `${pct}%`;
      document.getElementById("cmp-handle").style.left = `${pct}%`;
    };
    let drag = false;
    slider.addEventListener("pointerdown", (e) => { drag = true; update(e.clientX); });
    window.addEventListener("pointermove", (e) => { if (drag) update(e.clientX); });
    window.addEventListener("pointerup", () => { drag = false; });
  };

  el.innerHTML = `
    <div class="page-header">
      <div>
        <div class="eyebrow">Track Visual Evolution</div>
        <h1>Artwork Comparison</h1>
        <p class="muted small mt-1">Compare first vs latest artwork, portrait accuracy, shading depth, or proportions with an interactive split slider.</p>
      </div>
    </div>
    <div class="card mb-3">
      <div class="grid grid-3 mb-3">
        <div class="field"><label>Before Artwork</label><select class="select" id="cmp-before">${arts.map((a) => `<option value="${a.id}" ${a.id === Number(beforeId) ? "selected" : ""}>${AV.esc(a.title)} (${AV.formatDate(a.creation_date)})</option>`).join("")}</select></div>
        <div class="field"><label>After Artwork</label><select class="select" id="cmp-after">${arts.map((a) => `<option value="${a.id}" ${a.id === Number(afterId) ? "selected" : ""}>${AV.esc(a.title)} (${AV.formatDate(a.creation_date)})</option>`).join("")}</select></div>
        <div class="field"><label>Comparison Focus</label><select class="select" id="cmp-type"><option>First vs Latest</option><option>Portrait Evolution</option><option>Shading & Values</option><option>Proportions</option></select></div>
      </div>
      <div id="cmp-stage"></div>
      <div class="flex gap-2 mt-3 wrap">
        <input class="input" id="cmp-notes" placeholder="Write what improved between these two studies..." style="flex:1;min-width:220px;" />
        <button class="btn btn-primary" id="cmp-save-btn">Save Comparison</button>
      </div>
    </div>
    <div class="card">
      <div class="eyebrow mb-2">Saved Comparisons</div>
      ${(compsRes.comparisons || []).length ? compsRes.comparisons.map((c) => `
        <div class="flex justify-between items-center wrap gap-2" style="padding:10px 0;border-bottom:1px solid var(--border);">
          <div><strong>${AV.esc(c.title)}</strong> <span class="badge">${AV.esc(c.comparison_type)}</span><div class="tiny muted">${AV.esc(c.improvement_notes)}</div></div>
          <button class="btn btn-sm btn-danger" onclick="AV.deleteComparison(${c.id})">Delete</button>
        </div>`).join("") : `<div class="empty-state">No saved comparisons yet.</div>`}
    </div>
  `;

  document.getElementById("cmp-before").addEventListener("change", (e) => { beforeId = e.target.value; drawSlider(); });
  document.getElementById("cmp-after").addEventListener("change", (e) => { afterId = e.target.value; drawSlider(); });
  document.getElementById("cmp-save-btn").addEventListener("click", async () => {
    if (!beforeId || !afterId) return AV.toast("Select two artworks first.", "error");
    await AV.api("/api/comparisons/", {
      method: "POST",
      body: {
        artwork_before_id: Number(beforeId),
        artwork_after_id: Number(afterId),
        comparison_type: document.getElementById("cmp-type").value,
        improvement_notes: document.getElementById("cmp-notes").value,
      },
    });
    AV.toast("Comparison saved!", "ok");
    AV.pages.compare(el);
  });
  drawSlider();
};

AV.deleteComparison = async function (id) {
  await AV.api(`/api/comparisons/${id}/`, { method: "DELETE" });
  AV.pages.compare(document.getElementById("page-content"));
};

/* 14. PROGRESS DASHBOARD & INTERACTIVE CHARTS */
AV.pages.progress = async function (el) {
  const data = await AV.api("/api/progress/");
  const ov = data.overview;
  const activeMediums = ov.medium_progress.filter((m) => m.progress_pct > 0 || m.artworks_count > 0);
  const shownMediums = activeMediums.length ? activeMediums : ov.medium_progress.slice(0, 12);

  el.innerHTML = `
    <div class="page-header">
      <div>
        <div class="eyebrow">100% Real Database Analytics</div>
        <h1>Progress Dashboard</h1>
        <p class="muted small mt-1">Never fabricated — every percentage, hour, and chart derives directly from your recorded academy activity.</p>
      </div>
      <button class="btn btn-primary" id="log-practice-btn">${AV.icon("plus")} Log Practice Session</button>
    </div>

    <div class="grid grid-4 mb-3">
      <div class="card"><div class="eyebrow">Overall Progress</div><div class="kpi-value mt-1">${ov.overall_progress_pct}%</div><div class="tiny muted mt-1">${AV.esc(ov.current_level)}</div></div>
      <div class="card"><div class="eyebrow">Lessons Done</div><div class="kpi-value mt-1">${ov.lessons_completed}</div><div class="tiny muted mt-1">${ov.lessons_pending} remaining</div></div>
      <div class="card"><div class="eyebrow">Practice Hours</div><div class="kpi-value mt-1">${ov.total_practice_hours}h</div><div class="tiny muted mt-1">Assignments: ${ov.assignment_completion_pct}%</div></div>
      <div class="card"><div class="eyebrow">Streak</div><div class="kpi-value mt-1">${ov.streak_current}d</div><div class="tiny muted mt-1">Best: ${ov.streak_longest} days</div></div>
    </div>

    <div class="grid grid-2 mb-3">
      <div class="card">
        <div class="eyebrow mb-2">Daily Practice (Last 14 Days · Minutes)</div>
        ${AV.charts.barChart(data.daily_series.map((d) => ({ label: d.label.slice(0, 6), value: d.minutes })), { unit: " min" })}
      </div>
      <div class="card">
        <div class="eyebrow mb-2">Weekly Activity Trend (Hours)</div>
        ${AV.charts.lineChart(data.weekly_series.map((w) => ({ label: w.label, value: w.hours })), { unit: "h" })}
      </div>
    </div>

    <div class="grid grid-2 mb-3">
      <div class="card">
        <div class="eyebrow mb-2">Monthly Practice &amp; Lessons</div>
        ${AV.charts.barChart(data.monthly_series.map((m) => ({ label: m.label.slice(0, 3), value: m.hours })), { unit: "h" })}
      </div>
      <div class="card">
        <div class="eyebrow mb-2">Skill-Wise Radar (13 Core Skills)</div>
        ${AV.charts.radarChart(data.skills, 300)}
      </div>
    </div>

    <div class="card mb-3">
      <div class="eyebrow mb-2">Medium-Wise Progress</div>
      <div class="grid grid-3">
        ${shownMediums.map((m) => `
          <div style="padding:10px;border:1px solid var(--border);border-radius:6px;">
            <div class="flex justify-between small"><strong>${AV.esc(m.name)}</strong><span>${m.progress_pct}%</span></div>
            <div class="progress-track mt-1"><div class="progress-fill" style="width:${m.progress_pct}%"></div></div>
            <div class="tiny muted mt-1">${m.completed_lessons}/${m.total_lessons} lessons · ${m.artworks_count} artworks</div>
          </div>`).join("")}
      </div>
    </div>

    <div class="card">
      <div class="eyebrow mb-2">Artwork Creation Timeline</div>
      ${data.artwork_timeline.length ? `
        <div class="grid grid-auto" style="gap:12px;">
          ${data.artwork_timeline.map((t) => `
            <div style="display:flex;gap:10px;align-items:center;padding:8px;border:1px solid var(--border);border-radius:6px;">
              <img src="${AV.esc(t.image_url)}" style="width:56px;height:48px;object-fit:cover;border-radius:4px;" />
              <div style="min-width:0;">
                <div class="small" style="font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${AV.esc(t.title)}</div>
                <div class="tiny muted">${AV.formatDate(t.date)} · ${AV.esc(t.medium_name)}</div>
              </div>
            </div>`).join("")}
        </div>` : `<div class="empty-state">Create or upload artworks to populate your timeline.</div>`}
    </div>
  `;

  document.getElementById("log-practice-btn").addEventListener("click", async () => {
    const meds = await AV.ensureMediums();
    AV.openModal(`
      <div class="flex justify-between items-center mb-3"><h3>Log Studio Practice</h3><button class="btn btn-sm btn-ghost" onclick="AV.closeModal()">Close</button></div>
      <form id="log-prac-form" class="flex-col gap-3">
        <div class="grid grid-2">
          <div class="field"><label>Date</label><input class="input" type="date" name="session_date" value="${new Date().toISOString().slice(0, 10)}" required /></div>
          <div class="field"><label>Minutes Practiced</label><input class="input" type="number" name="duration_minutes" min="5" max="720" value="30" required /></div>
        </div>
        <div class="field"><label>Medium</label><select class="select" name="medium_id">${meds.map((m) => `<option value="${m.id}">${AV.esc(m.name)}</option>`).join("")}</select></div>
        <div class="field"><label>Notes</label><textarea class="textarea" name="notes" placeholder="Drills, subjects, or observations..."></textarea></div>
        <button class="btn btn-primary" type="submit">Save Session</button>
      </form>`);
    document.getElementById("log-prac-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      const out = await AV.api("/api/practice/log/", {
        method: "POST",
        body: {
          session_date: fd.get("session_date"),
          duration_minutes: Number(fd.get("duration_minutes")),
          medium_id: Number(fd.get("medium_id")),
          notes: fd.get("notes"),
        },
      });
      AV.closeModal();
      AV.toast("Practice session logged!", "ok");
      AV.showAchievements(out.new_achievements);
      AV.pages.progress(el);
    });
  });
};

/* 15. SKILL ASSESSMENT (All 13 core skills) */
AV.pages.skills = async function (el) {
  const { skills } = await AV.api("/api/skills/");
  el.innerHTML = `
    <div class="page-header">
      <div>
        <div class="eyebrow">13 Core Visual Art Competencies</div>
        <h1>Skill Assessment</h1>
        <p class="muted small mt-1">Record honest self-assessments alongside automatic quiz scores to tune your personalized learning path.</p>
      </div>
    </div>
    <div class="grid grid-2 gap-4">
      <div class="card">
        <div class="eyebrow mb-2">Current Skill Profile</div>
        ${AV.charts.radarChart(skills, 340)}
        <div class="flex-col gap-2 mt-3">
          ${skills.map((s) => `
            <div>
              <div class="flex justify-between small"><span>${AV.esc(s.label)}</span><strong>${s.score}% ${s.delta ? `<span class="tiny" style="color:${s.delta > 0 ? "var(--ok)" : "var(--danger)"}">(${s.delta > 0 ? "+" : ""}${s.delta}%)</span>` : ""}</strong></div>
              <div class="progress-track mt-1"><div class="progress-fill" style="width:${s.score}%"></div></div>
            </div>`).join("")}
        </div>
      </div>
      <div class="card">
        <div class="eyebrow mb-2">Record New Self-Assessment</div>
        <form id="skill-assess-form" class="flex-col gap-2">
          ${skills.map((s) => `
            <div class="flex items-center justify-between gap-2">
              <label class="small" style="min-width:130px;">${AV.esc(s.label)}</label>
              <input type="range" min="0" max="100" value="${Math.round(s.score)}" name="${s.key}" style="flex:1;" oninput="this.nextElementSibling.textContent=this.value+'%'" />
              <span class="tiny" style="width:36px;text-align:right;font-weight:600;">${Math.round(s.score)}%</span>
            </div>`).join("")}
          <div class="field mt-2"><label>Assessment Notes</label><textarea class="textarea" name="notes" placeholder="Which exercises or pieces informed this rating?"></textarea></div>
          <button class="btn btn-primary mt-2" type="submit">Save Assessment</button>
        </form>
      </div>
    </div>
  `;

  document.getElementById("skill-assess-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const ratings = {};
    skills.forEach((s) => { ratings[s.key] = Number(e.target.elements[s.key].value); });
    const out = await AV.api("/api/skills/", { method: "POST", body: { ratings, notes: e.target.elements.notes.value } });
    AV.toast("Skill assessment saved and adaptive path refreshed!", "ok");
    AV.showAchievements(out.new_achievements);
    AV.pages.skills(el);
  });
};
