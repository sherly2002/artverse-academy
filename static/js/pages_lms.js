/* =====================================================================
   ARTVERSE Step-by-Step Interactive LMS Upgrade Module
   Upgrades:
   - Course Details (intro in Tamil, level tier, objectives, Tamil YouTube video, step progress)
   - Lesson Viewer (Sidebar navigation, Tamil YouTube embed/launcher, Step-by-step workspace,
     practical task submission with text/image/document, strict AI evaluation + resubmission,
     sequential step unlock system, instructor manual review display)
   - Admin Dashboard (complete Course/Module/Lesson/Tamil Video/Unlimited Step Builder,
     Submission Approve/Reject review queue, Individual Student Progress Tracker)
   ===================================================================== */

window.AV = window.AV || {};
AV.pages = AV.pages || {};

AV.renderVideoSection = function (video, lessonId = null, courseId = null) {
  if (!video) return "";
  const isAdmin = AV.state.user && AV.state.user.role === "admin";
  const adminBtn = isAdmin && (lessonId || courseId)
    ? `<button class="btn btn-sm" style="background:rgba(255,255,255,0.12);color:#fff;border-color:rgba(255,255,255,0.3);" onclick="AV.openQuickVideoModal(${lessonId ? `'lesson',${lessonId}` : `'course',${courseId}`}, '${AV.esc(video.url || "").replace(/'/g, "\\'")}', '${AV.esc(video.title || "").replace(/'/g, "\\'")}')">Edit YouTube URL</button>`
    : "";

  if (video.is_embedded && video.embed_url) {
    return `
      <div class="card video-hero-card mb-3">
        <div class="video-embed-wrap">
          <iframe src="${AV.esc(video.embed_url)}" title="${AV.esc(video.title)}"
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
            allowfullscreen loading="lazy"></iframe>
        </div>
        <div class="flex justify-between items-start gap-2 wrap" style="padding:16px 20px;">
          <div style="flex:1;min-width:240px;">
            <span class="badge badge-solid mb-1">Tamil YouTube Tutorial</span>
            <h3 class="mt-1">${AV.esc(video.title)}</h3>
            ${video.description ? `<p class="small muted mt-1">${AV.esc(video.description)}</p>` : ""}
          </div>
          <div class="flex gap-2 wrap">
            ${video.url ? `<a class="btn btn-sm" href="${AV.esc(video.url)}" target="_blank" rel="noopener">Open on YouTube ↗</a>` : ""}
            ${isAdmin ? `<button class="btn btn-sm" onclick="AV.openQuickVideoModal(${lessonId ? `'lesson',${lessonId}` : `'course',${courseId}`}, '${AV.esc(video.url || "").replace(/'/g, "\\'")}', '${AV.esc(video.title || "").replace(/'/g, "\\'")}')">Replace Video</button>` : ""}
          </div>
        </div>
      </div>`;
  }

  return `
    <div class="card video-hero-card mb-3">
      <div class="video-finder-banner">
        <div class="flex items-center gap-3" style="flex:1;min-width:260px;">
          <div class="video-play-icon">▶</div>
          <div>
            <div class="tiny" style="letter-spacing:0.16em;text-transform:uppercase;opacity:0.7;">Recommended Tamil YouTube Tutorial</div>
            <h3 style="color:#fff;margin-top:4px;">${AV.esc(video.title)}</h3>
            <p class="small" style="color:rgba(255,255,255,0.75);margin:6px 0 0;max-width:600px;">${AV.esc(video.description)}</p>
          </div>
        </div>
        <div class="flex gap-2 wrap">
          <a class="btn" style="background:#f4f2ec;color:#111;border-color:transparent;" href="${AV.esc(video.search_url)}" target="_blank" rel="noopener">Watch in Tamil on YouTube ↗</a>
          ${adminBtn}
        </div>
      </div>
      <div style="padding:10px 20px;font-size:12px;" class="muted">
        Direct curated Tamil search link provided so no broken or unrelated embeds appear. Admins can paste any verified YouTube URL above to enable instant in-page playback.
      </div>
    </div>`;
};

AV.openQuickVideoModal = function (targetType, targetId, currentUrl, currentTitle) {
  AV.openModal(`
    <div class="flex justify-between items-center mb-3">
      <div><div class="eyebrow">Admin Video Control</div><h3>Set Verified Tamil YouTube Video</h3></div>
      <button class="btn btn-sm btn-ghost" onclick="AV.closeModal()">Close</button>
    </div>
    <form id="quick-yt-form" class="flex-col gap-3">
      <div class="field">
        <label>YouTube Video URL (watch?v=..., youtu.be/..., shorts/..., or embed/...)</label>
        <input class="input" name="url" value="${AV.esc(currentUrl)}" placeholder="https://www.youtube.com/watch?v=..." />
      </div>
      <div class="field">
        <label>Video Title (Tamil / English)</label>
        <input class="input" name="title" value="${AV.esc(currentTitle)}" />
      </div>
      <div class="field">
        <label>Description</label>
        <textarea class="textarea" name="description" placeholder="Briefly explain what students should observe in this Tamil tutorial..."></textarea>
      </div>
      <button class="btn btn-primary" type="submit">Save &amp; Embed Video</button>
    </form>`);
  document.getElementById("quick-yt-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    try {
      if (targetType === "lesson") {
        await AV.api(`/api/admin/lessons/${targetId}/video/`, {
          method: "PATCH",
          body: {
            demo_video_url: fd.get("url"),
            tamil_video_title: fd.get("title"),
            tamil_video_description: fd.get("description"),
          },
        });
        AV.closeModal();
        AV.toast("Lesson Tamil YouTube video updated!", "ok");
        AV.pages.lesson(document.getElementById("page-content"), targetId);
      } else {
        await AV.api(`/api/admin/courses/${targetId}/edit/`, {
          method: "PATCH",
          body: {
            tamil_video_url: fd.get("url"),
            tamil_video_title: fd.get("title"),
            tamil_video_description: fd.get("description"),
          },
        });
        AV.closeModal();
        AV.toast("Course Tamil YouTube video updated!", "ok");
        AV.navigate(window.location.pathname, false);
      }
    } catch (err) {
      AV.toast(err.message, "error");
    }
  });
};

/* ---------- UPGRADED COURSE DETAILS PAGE ---------- */
AV.pages.courseDetail = async function (el, slug) {
  const { course } = await AV.api(`/api/courses/${encodeURIComponent(slug)}/`);
  const allLessons = course.levels.flatMap((lv) => lv.modules.flatMap((m) => m.lessons));
  const firstOpen = allLessons.find((l) => l.status !== "locked");
  const totalSteps = allLessons.reduce((acc, l) => acc + (l.steps_total || 0), 0);
  const doneSteps = allLessons.reduce((acc, l) => acc + (l.steps_done || 0), 0);
  const stepPct = totalSteps ? Math.round((doneSteps / totalSteps) * 100) : course.progress_pct;

  el.innerHTML = `
    <button class="btn btn-sm btn-ghost mb-2" onclick="AV.navigate('/categories')">← Back to Catalog</button>
    <div class="card grid grid-2 gap-4 mb-3" style="align-items:center;">
      <div>
        <div class="flex gap-2 wrap items-center">
          <span class="badge badge-solid">${AV.esc(course.skill_level_tier || "Beginner to Advanced")}</span>
          <span class="badge badge-outline">${AV.esc(course.category_name)}</span>
          <span class="tiny muted">${course.levels.length} Levels · ${course.total_lessons} Lessons · ${totalSteps} Steps</span>
        </div>
        <h1 class="mt-2">${AV.esc(course.title)}</h1>
        <p class="muted mt-2">${AV.esc(course.description)}</p>
        ${course.introduction_ta ? `<div class="lms-callout mt-2 tamil-copy" style="font-size:13.5px;">${AV.esc(course.introduction_ta)}</div>` : ""}
        <div class="flex justify-between small mt-3">
          <span>Course Step Progress (${doneSteps}/${totalSteps} steps)</span>
          <strong>${stepPct}%</strong>
        </div>
        <div class="progress-track mt-1"><div class="progress-fill" style="width:${stepPct}%"></div></div>
        <div class="flex gap-2 wrap mt-3">
          ${AV.state.user
            ? `${!course.enrolled ? `<button class="btn btn-primary" id="enroll-btn">Enroll in Course</button>` : `<span class="badge badge-ok" style="padding:8px 12px;">Enrolled</span>`}
               ${firstOpen ? `<button class="btn ${course.enrolled ? "btn-primary" : ""}" onclick="AV.navigate('/lesson/${firstOpen.id}')">Start Step-by-Step Learning →</button>` : ""}`
            : `<button class="btn btn-primary" onclick="AV.navigate('/register')">Sign Up to Study</button>`}
        </div>
      </div>
      <div class="plate-frame"><img src="/plates/${AV.esc(course.plate_key)}.svg?v=3" alt="${AV.esc(course.title)}"/></div>
    </div>

    ${AV.renderVideoSection(course.tamil_video, null, course.id)}

    ${(course.outcomes || []).length ? `
      <div class="card mb-3">
        <div class="eyebrow mb-2">Course Learning Objectives</div>
        <div class="grid grid-3">${course.outcomes.map((o) => `<div class="small">✓ ${AV.esc(o)}</div>`).join("")}</div>
      </div>` : ""}

    <div class="flex-col gap-3">
      ${course.levels.map((lv) => `
        <div class="card">
          <div class="flex justify-between items-center wrap gap-2" style="border-bottom:1px solid var(--border);padding-bottom:12px;">
            <div>
              <div class="eyebrow">Level ${lv.level_number}</div>
              <h3>${AV.esc(lv.title)}</h3>
              <p class="small muted mt-1">${AV.esc(lv.summary)}</p>
            </div>
            ${lv.final_project_title ? `<span class="badge badge-outline">Capstone: ${AV.esc(lv.final_project_title)}</span>` : ""}
          </div>
          ${lv.modules.map((mod) => `
            <div class="mt-2">
              <div class="tiny muted" style="font-weight:700;letter-spacing:0.08em;text-transform:uppercase;margin-bottom:8px;">${AV.esc(mod.title)}</div>
              <div class="flex-col gap-1">
                ${mod.lessons.map((ls) => {
                  const locked = ls.status === "locked";
                  const pct = ls.steps_total ? Math.round((ls.steps_done / ls.steps_total) * 100) : 0;
                  return `
                    <div class="flex items-center justify-between gap-2 wrap" style="padding:11px 12px;border:1px solid var(--border);border-radius:6px;opacity:${locked ? 0.55 : 1};">
                      <div class="flex items-center gap-2" style="min-width:0;flex:1;">
                        <span class="badge ${ls.status === "completed" ? "badge-ok" : locked ? "" : ls.steps_correction ? "badge-danger" : "badge-solid"}">
                          ${ls.status === "completed" ? "Done" : locked ? "Locked" : ls.steps_correction ? "Fix Task" : ls.global_order}
                        </span>
                        <div style="min-width:0;">
                          <div style="font-weight:600;">${AV.esc(ls.title)} ${ls.has_embed_video ? `<span class="badge badge-outline">▶ Video</span>` : ""}</div>
                          <div class="tiny muted">${ls.steps_done || 0}/${ls.steps_total || 0} steps (${pct}%) · ${ls.estimated_minutes} min${ls.quiz_score !== null ? ` · Quiz ${Math.round(ls.quiz_score)}%` : ""}</div>
                        </div>
                      </div>
                      ${locked
                        ? `<span class="tiny muted">${AV.icon("lock")} Complete prior</span>`
                        : `<button class="btn btn-sm ${ls.status === "completed" ? "" : "btn-primary"}" onclick="AV.navigate('/lesson/${ls.id}')">${ls.status === "completed" ? "Revisit" : "Open Steps"}</button>`}
                    </div>`;
                }).join("")}
              </div>
            </div>`).join("")}
        </div>`).join("")}
    </div>
  `;

  const eb = document.getElementById("enroll-btn");
  if (eb) {
    eb.addEventListener("click", async () => {
      await AV.api(`/api/courses/${encodeURIComponent(slug)}/enroll/`, { method: "POST" });
      AV.toast(`Enrolled in ${course.title}!`, "ok");
      AV.pages.courseDetail(el, slug);
    });
  }
};

/* ---------- UPGRADED STEP-BY-STEP INTERACTIVE LESSON VIEWER ---------- */
AV.pages.lesson = async function (el, lessonId, initialStepIdx = null) {
  let lData, sData;
  try {
    [lData, sData] = await Promise.all([
      AV.api(`/api/lessons/${lessonId}/`),
      AV.api(`/api/lessons/${lessonId}/steps/`),
    ]);
  } catch (err) {
    el.innerHTML = `<div class="card empty-state">
      <h3>Lesson Locked or Unavailable</h3>
      <p class="mt-2">${AV.esc(err.message)}</p>
      ${err.data && err.data.course_slug ? `<button class="btn btn-primary mt-3" onclick="AV.navigate('/course/${AV.esc(err.data.course_slug)}')">Back to Course</button>` : ""}
    </div>`;
    return;
  }

  const l = lData.lesson;
  let stepsState = sData.steps || [];
  let summary = sData.summary || { total: 0, completed: 0, approved: 0, pending: 0, corrections_required: 0, completion_pct: 0, all_cleared: false };
  const sidebarModules = sData.sidebar_modules || [];

  // Default to requested step, or first non-cleared unlocked step
  let activeIdx = 0;
  if (initialStepIdx !== null && initialStepIdx >= 0 && initialStepIdx < stepsState.length) {
    activeIdx = initialStepIdx;
  } else {
    const firstPending = stepsState.findIndex((x) => x.unlocked && x.status !== "completed" && x.status !== "approved");
    if (firstPending >= 0) activeIdx = firstPending;
  }

  const renderMasterclassPanel = (mg) => {
    if (!mg || !mg.technical_theory) return "";
    return `
      <div class="masterclass-panel mb-3" id="masterclass-panel">
        <div class="masterclass-header">
          <div>
            <div class="tiny" style="letter-spacing:0.18em;text-transform:uppercase;opacity:0.7;">Conservatory Deep Masterclass · Level ${mg.level_number || 1}/7</div>
            <h3 style="color:inherit;margin-top:3px;">${AV.esc(mg.discipline || "Advanced Technical Study")}</h3>
          </div>
          <span class="badge" style="background:rgba(255,255,255,0.16);color:#fff;">${AV.esc(mg.step_emphasis || "Deep Dive")}</span>
        </div>
        <div class="masterclass-tabs" id="mc-tabs">
          <button class="pill active" data-mc="theory">🔬 Deep Theory &amp; Science</button>
          <button class="pill" data-mc="specs">📐 Exact Specs &amp; Ratios</button>
          <button class="pill" data-mc="workflow">🛠️ 7-Pass Pro Workflow</button>
          <button class="pill" data-mc="diagnostics">🩺 Problem → Pro Fix</button>
          <button class="pill" data-mc="drills">🏋️ Mastery Drills &amp; Rubric</button>
        </div>
        <div class="masterclass-body">
          <div class="mc-pane" data-mc-pane="theory">
            <p style="white-space:pre-line;line-height:1.72;">${AV.esc(mg.technical_theory)}</p>
            ${(mg.formulas || []).length ? `
              <div class="mt-3">
                <div class="eyebrow mb-1">Core Technical Laws &amp; Formulas</div>
                <ul class="small flex-col gap-1" style="margin:0;padding-left:18px;">
                  ${mg.formulas.map((f) => `<li><strong>${AV.esc(f)}</strong></li>`).join("")}
                </ul>
              </div>` : ""}
          </div>
          <div class="mc-pane" data-mc-pane="specs" style="display:none;">
            <div class="table-wrap">
              <table class="table">
                <thead><tr><th style="width:220px;">Parameter</th><th>Professional Studio Specification</th></tr></thead>
                <tbody>
                  ${(mg.specs || []).map((sp) => `<tr><td><strong>${AV.esc(sp.name)}</strong></td><td>${AV.esc(sp.value)}</td></tr>`).join("")}
                </tbody>
              </table>
            </div>
          </div>
          <div class="mc-pane" data-mc-pane="workflow" style="display:none;">
            <div class="flex-col gap-2">
              ${(mg.pro_workflow || []).map((pw, idx) => `
                <div class="step-item" style="padding:10px 0;">
                  <div class="step-num">${idx + 1}</div>
                  <div><strong>${AV.esc(pw.phase)}</strong><div class="small muted mt-1">${AV.esc(pw.detail)}</div></div>
                </div>`).join("")}
            </div>
          </div>
          <div class="mc-pane" data-mc-pane="diagnostics" style="display:none;">
            <div class="table-wrap">
              <table class="table">
                <thead><tr><th>Symptom / Mistake</th><th>Root Technical Cause</th><th>Exact Pro Fix</th></tr></thead>
                <tbody>
                  ${(mg.diagnostics || []).map((d) => `
                    <tr>
                      <td style="color:var(--danger);font-weight:600;">${AV.esc(d.problem)}</td>
                      <td class="small muted">${AV.esc(d.cause)}</td>
                      <td class="small" style="color:var(--ok);"><strong>${AV.esc(d.fix)}</strong></td>
                    </tr>`).join("")}
                </tbody>
              </table>
            </div>
          </div>
          <div class="mc-pane" data-mc-pane="drills" style="display:none;">
            <div class="eyebrow mb-2">Progressive Mastery Benchmarks</div>
            <div class="grid grid-3 mb-3">
              ${(mg.drills || []).map((dr) => `
                <div class="lms-callout">
                  <span class="badge badge-solid">${AV.esc(dr.tier)}</span>
                  <div class="small mt-2">${AV.esc(dr.task)}</div>
                </div>`).join("")}
            </div>
            <div class="eyebrow mb-2">Studio Evaluation Rubric (100%)</div>
            <div class="flex-col gap-2">
              ${(mg.rubric || []).map((r) => `
                <div>
                  <div class="flex justify-between small"><span>${AV.esc(r.criterion)}</span><strong>${r.weight}%</strong></div>
                  <div class="progress-track mt-1"><div class="progress-fill" style="width:${r.weight * 2.5}%"></div></div>
                </div>`).join("")}
            </div>
          </div>
        </div>
      </div>`;
  };

  const renderEvaluationBox = (sub) => {
    if (!sub) return "";
    const fb = sub.ai_feedback || {};
    const statusLabel = sub.status === "approved"
      ? "Approved — Next Step Unlocked"
      : "Corrections Required — Revise & Resubmit";
    return `
      <div class="eval-card ${sub.status === "approved" ? "approved" : "needs_correction"} mt-3">
        <div class="flex justify-between items-center wrap gap-2">
          <span class="badge ${sub.status === "approved" ? "badge-ok" : "badge-danger"}">Submission v${sub.version}: ${statusLabel}</span>
          <span class="small"><strong>AI Score: ${sub.ai_score !== null ? Math.round(sub.ai_score) : "—"}/100</strong></span>
        </div>
        ${fb.summary ? `<p class="small mt-2"><strong>${AV.esc(fb.summary)}</strong></p>` : ""}
        ${(fb.mistakes || []).length ? `
          <div class="mt-2 small">
            <strong>Mistakes Identified:</strong>
            <ul style="margin:4px 0 0;padding-left:18px;">${fb.mistakes.map((m) => `<li>${AV.esc(m)}</li>`).join("")}</ul>
          </div>` : ""}
        ${(fb.why_incorrect || []).length ? `
          <div class="mt-2 small">
            <strong>Why It Needs Correction:</strong>
            <ul style="margin:4px 0 0;padding-left:18px;">${fb.why_incorrect.map((w) => `<li>${AV.esc(w)}</li>`).join("")}</ul>
          </div>` : ""}
        ${fb.correct_method ? `<div class="mt-2 small"><strong>Correct Method:</strong> ${AV.esc(fb.correct_method)}</div>` : ""}
        ${(fb.suggestions || []).length ? `
          <div class="mt-2 small">
            <strong>Suggestions to Improve:</strong>
            <ul style="margin:4px 0 0;padding-left:18px;">${fb.suggestions.map((sg) => `<li>${AV.esc(sg)}</li>`).join("")}</ul>
          </div>` : ""}
        ${(fb.matched_terms || []).length || (fb.missing_terms || []).length ? `
          <div class="flex gap-1 wrap mt-2">
            ${(fb.matched_terms || []).map((t) => `<span class="badge badge-ok">✓ ${AV.esc(t)}</span>`).join("")}
            ${(fb.missing_terms || []).map((t) => `<span class="badge badge-danger">Missing: ${AV.esc(t)}</span>`).join("")}
          </div>` : ""}
        ${fb.image_notes ? `<div class="tiny muted mt-2">${AV.esc(fb.image_notes)}</div>` : ""}
        ${sub.teacher_feedback ? `
          <div class="notice notice-teacher mt-2">
            <strong>✓ Verified Instructor Manual Review${sub.teacher_score !== null ? ` (${Math.round(sub.teacher_score)}/100)` : ""}:</strong>
            <div class="small mt-1">${AV.esc(sub.teacher_feedback)}</div>
          </div>` : ""}
        ${fb.disclaimer ? `<div class="tiny muted mt-2" style="font-style:italic;">${AV.esc(fb.disclaimer)}</div>` : ""}
      </div>`;
  };

  const renderWorkspace = () => {
    const st = stepsState[activeIdx];
    const hasPrev = activeIdx > 0;
    const hasNext = activeIdx < stepsState.length - 1;
    const nextUnlocked = hasNext && stepsState[activeIdx + 1].unlocked;
    const stepCleared = st && (st.status === "completed" || st.status === "approved");

    el.innerHTML = `
      <div class="flex justify-between items-center wrap gap-2 mb-3">
        <button class="btn btn-sm btn-ghost" onclick="AV.navigate('/course/${AV.esc(l.course_slug)}')">← ${AV.esc(l.course_title)}</button>
        <div class="flex gap-2 wrap items-center">
          <span class="badge badge-ok">${summary.completed}/${summary.total} Steps Done</span>
          ${summary.corrections_required ? `<span class="badge badge-danger">${summary.corrections_required} Fix Needed</span>` : ""}
          <span class="badge">${summary.pending} Pending</span>
          <span class="badge badge-solid">${summary.completion_pct}%</span>
        </div>
      </div>

      <div class="lms-workspace">
        <!-- Course Sidebar Navigation -->
        <aside class="card lms-sidebar">
          <div class="eyebrow mb-2">Course Modules</div>
          <div class="progress-track mb-3"><div class="progress-fill" style="width:${summary.completion_pct}%"></div></div>
          <div class="flex-col gap-3">
            ${sidebarModules.map((mod) => `
              <div>
                <div class="tiny muted" style="font-weight:700;letter-spacing:0.06em;text-transform:uppercase;margin-bottom:4px;">L${mod.level_number} · ${AV.esc(mod.title)}</div>
                <div class="lms-lesson-nav">
                  ${mod.lessons.map((ml) => `
                    <button class="lms-nav-item ${ml.id === l.id ? "active" : ""}" ${ml.status === "locked" ? "disabled" : ""} onclick="AV.navigate('/lesson/${ml.id}')">
                      <span class="small" style="font-weight:500;">${ml.status === "locked" ? "🔒 " : ml.status === "completed" ? "✓ " : ""}${AV.esc(ml.title)}</span>
                      <span class="tiny" style="opacity:0.75;">${ml.steps_done}/${ml.steps_total} steps${ml.steps_correction ? " · fix needed" : ""}</span>
                    </button>`).join("")}
                </div>
              </div>`).join("")}
          </div>
        </aside>

        <!-- Main Step-by-Step Area -->
        <div class="flex-col gap-3">
          <!-- Prominent Tamil YouTube Tutorial Section -->
          ${AV.renderVideoSection(sData.video, l.id, null)}

          <!-- Lesson Header + Progress Bar -->
          <div class="card">
            <div class="flex justify-between items-start wrap gap-2">
              <div>
                <div class="eyebrow">Lesson ${l.global_order} of ${l.total_course_lessons} · Level ${l.level_number} · ${l.estimated_minutes} min</div>
                <h1 class="mt-1">${AV.esc(l.title)}</h1>
                ${sData.introduction_ta ? `<p class="small muted mt-1">${AV.esc(sData.introduction_ta)}</p>` : ""}
              </div>
              <button class="btn btn-sm" onclick="AV.navigate('/studio')">Open Practice Studio</button>
            </div>
            <div class="progress-track mt-3"><div class="progress-fill" style="width:${summary.completion_pct}%"></div></div>
            <!-- Step-by-step pills -->
            <div class="step-stepper mt-3" id="step-stepper">
              ${stepsState.map((x, i) => {
                const icon = x.status === "approved" ? "★" : x.status === "completed" ? "✓" : x.status === "needs_correction" ? "!" : !x.unlocked ? "🔒" : "○";
                return `
                  <button class="step-pill ${i === activeIdx ? "active" : ""} ${x.status}" ${!x.unlocked ? "disabled" : ""} data-step-idx="${i}">
                    <div class="flex justify-between tiny" style="font-weight:700;"><span>STEP ${x.step_order}</span><span>${icon}</span></div>
                    <div class="tiny" style="margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${AV.esc(x.title.split("(")[0])}</div>
                  </button>`;
              }).join("")}
            </div>
          </div>

          ${st ? `
            <!-- Focused Single-Step Card -->
            <div class="card">
              <div class="flex justify-between items-center wrap gap-2 mb-3">
                <div>
                  <div class="eyebrow">Step ${st.step_order} of ${stepsState.length} ${st.requires_task ? "· Practical Task Required" : "· Guided Reading"}</div>
                  <h2 class="mt-1">${AV.esc(st.title)}</h2>
                </div>
                <span class="badge ${st.status === "approved" ? "badge-ok" : st.status === "completed" ? "badge-ok" : st.status === "needs_correction" ? "badge-danger" : "badge-outline"}">
                  ${st.status === "needs_correction" ? "Corrections Required" : AV.esc(st.status)}
                </span>
              </div>

              <!-- LIVE ANIMATED MOTION VIDEO FOR THIS STEP! -->
              <div id="step-motion-player" class="mb-3"></div>

              <!-- Visual Reference Image / Plate (Collapsible quick reference) -->
              <details class="mb-3">
                <summary class="tiny muted" style="cursor:pointer;font-weight:600;margin-bottom:8px;">📎 Static Reference Sheet (பார்க்கக் கிளிக் செய்க)</summary>
                <div class="plate-frame" style="max-height:320px;">
                  <img src="${st.image_url || `/plates/${AV.esc(st.plate_key)}.svg?v=3`}" alt="${AV.esc(st.title)}" style="object-fit:contain;" />
                </div>
              </details>

              <!-- Detailed Explanation in Simple Tamil -->
              <div class="mb-3">
                <div class="eyebrow mb-1">விளக்கம் (Explanation in Simple Tamil)</div>
                <p class="tamil-copy">${AV.esc(st.explanation_ta)}</p>
              </div>

              <!-- English Technical Terms -->
              ${(st.english_terms || []).length ? `
                <div class="mb-3">
                  <div class="eyebrow mb-1">Key English Technical Terms</div>
                  <div class="flex gap-2 wrap">
                    ${st.english_terms.map((t) => {
                      const label = typeof t === "string" ? t : `${t.term}${t.note ? ` — ${t.note}` : ""}`;
                      return `<span class="badge badge-outline" style="padding:5px 10px;font-size:12px;">${AV.esc(label)}</span>`;
                    }).join("")}
                  </div>
                </div>` : ""}

              <!-- Practical Example -->
              ${st.practical_example ? `
                <div class="lms-callout lms-callout-ok mb-3">
                  <div class="eyebrow mb-1" style="color:var(--ok);">Practical Example (நடைமுறை உதாரணம்)</div>
                  <div class="small">${AV.esc(st.practical_example)}</div>
                </div>` : ""}

              <div class="grid grid-2 gap-3 mb-3">
                ${(st.key_points || []).length ? `
                  <div class="lms-callout">
                    <div class="eyebrow mb-1">Important Points to Remember</div>
                    <ul class="small" style="margin:0;padding-left:18px;">${st.key_points.map((k) => `<li>${AV.esc(k)}</li>`).join("")}</ul>
                  </div>` : ""}
                ${(st.common_mistakes || []).length ? `
                  <div class="lms-callout lms-callout-warn">
                    <div class="eyebrow mb-1" style="color:var(--danger);">Common Mistakes (பொதுவான தவறுகள்)</div>
                    <ul class="small" style="margin:0;padding-left:18px;">${st.common_mistakes.map((m) => `<li>${AV.esc(m)}</li>`).join("")}</ul>
                  </div>` : ""}
              </div>

              <!-- What Students Should Do Next -->
              ${st.next_action ? `
                <div class="lms-callout lms-callout-next mb-3">
                  <div class="eyebrow mb-1">What To Do Next (அடுத்த கட்டம்)</div>
                  <div class="small"><strong>${AV.esc(st.next_action)}</strong></div>
                </div>` : ""}

              <!-- DEEP ADVANCED MASTERCLASS PANEL (Conservatory Science, Specs, 7-Pass Workflow, Diagnostics & Rubric!) -->
              ${renderMasterclassPanel(st.master_guide)}

              <!-- Action Area: Complete Reading Step OR Practical Assignment Submission -->
              ${st.requires_task ? `
                <div class="card" style="background:var(--bg-subtle);border-color:var(--border-strong);">
                  <div class="eyebrow mb-1">Practical Task &amp; Submission</div>
                  <h3>${AV.esc(st.task_title || "Submit Your Practice")}</h3>
                  <p class="small muted mt-1">${AV.esc(st.task_prompt)}</p>

                  <form id="step-submit-form" class="flex-col gap-3 mt-3">
                    <div class="field">
                      <label>Your Written Answer / Reflection (Tamil or English)</label>
                      <textarea class="textarea" name="answer_text" placeholder="Explain what you practiced, key concepts applied, and any mistakes you noticed..." style="min-height:96px;">${AV.esc(st.latest_submission ? st.latest_submission.answer_text : "")}</textarea>
                    </div>
                    <div class="grid grid-2">
                      <div class="field">
                        <label>Upload Photo / Screenshot (JPG, PNG, WebP)</label>
                        <input class="input" type="file" name="image" accept="image/*" style="font-size:12px;padding:6px;" />
                      </div>
                      <div class="field">
                        <label>Upload Document (PDF, DOCX, TXT, ZIP)</label>
                        <input class="input" type="file" name="document" accept=".pdf,.doc,.docx,.txt,.md,.csv,.zip,.png,.jpg,.jpeg,.webp" style="font-size:12px;padding:6px;" />
                      </div>
                    </div>
                    <div class="flex justify-between items-center wrap gap-2">
                      <span class="tiny muted">Evaluated strictly by AI rubric (70+ unlocks next step). Incorrect work can be corrected &amp; resubmitted anytime.</span>
                      <button class="btn btn-primary" type="submit" id="step-submit-btn">
                        ${st.latest_submission ? "Revise & Resubmit Work" : "Submit Practical Work"}
                      </button>
                    </div>
                  </form>

                  ${renderEvaluationBox(st.latest_submission)}

                  ${(st.submissions || []).length > 1 ? `
                    <details class="mt-2">
                      <summary class="tiny muted" style="cursor:pointer;">View previous submission history (${st.submissions.length} versions)</summary>
                      <div class="flex-col gap-2 mt-2">
                        ${st.submissions.slice(1).map((old) => `
                          <div class="tiny" style="padding:8px;border:1px solid var(--border);border-radius:4px;">
                            <strong>v${old.version}</strong> · ${AV.esc(old.status)} · AI Score ${old.ai_score !== null ? Math.round(old.ai_score) : "—"}/100 · ${AV.formatDate(old.submitted_at)}
                          </div>`).join("")}
                      </div>
                    </details>` : ""}
                </div>
              ` : `
                <div class="flex justify-end">
                  <button class="btn btn-primary" id="step-complete-btn">
                    ${stepCleared ? "Step Completed ✓" : "Mark Step Complete & Unlock Next →"}
                  </button>
                </div>
              `}

              <!-- Previous / Next Step Navigation -->
              <div class="flex justify-between items-center wrap gap-2 mt-4" style="padding-top:16px;border-top:1px solid var(--border);">
                <button class="btn" id="step-prev-btn" ${!hasPrev ? "disabled" : ""}>← Previous Step</button>
                <span class="tiny muted">Step ${st.step_order} / ${stepsState.length}</span>
                ${hasNext
                  ? `<button class="btn btn-primary" id="step-next-btn" ${!nextUnlocked ? "disabled" : ""}>${nextUnlocked ? "Next Step →" : "🔒 Complete Task to Unlock"}</button>`
                  : `<button class="btn btn-primary" id="finish-lesson-btn" ${!summary.all_cleared ? "disabled" : ""}>${summary.all_cleared ? "Finish Lesson & Unlock Next Lesson →" : "Complete All Steps to Finish"}</button>`}
              </div>
            </div>
          ` : `<div class="card empty-state">No learning steps configured for this lesson yet.</div>`}

          <!-- Collapsible Quick Quiz Section -->
          <details class="card">
            <summary style="cursor:pointer;font-weight:600;">Final Lesson Knowledge Quiz (${(l.assessment_questions || []).length} questions) ${l.progress.quiz_score !== null ? `<span class="badge badge-ok" style="margin-left:8px;">Best: ${Math.round(l.progress.quiz_score)}%</span>` : ""}</summary>
            <form id="lesson-quiz-form" class="flex-col gap-3 mt-3">
              ${(l.assessment_questions || []).map((q, qi) => `
                <div>
                  <div style="font-weight:600;margin-bottom:6px;" class="small">${qi + 1}. ${AV.esc(q.q)}</div>
                  <div class="flex-col gap-1">
                    ${(q.options || []).map((opt, oi) => `
                      <label class="small flex items-center gap-2" style="padding:6px 10px;border:1px solid var(--border);border-radius:6px;cursor:pointer;">
                        <input type="radio" name="q_${qi}" value="${oi}" required /> ${AV.esc(opt)}
                      </label>`).join("")}
                  </div>
                  <div class="tiny mt-1" id="q_exp_${qi}"></div>
                </div>`).join("")}
              <button class="btn btn-primary" type="submit">Submit Final Quiz</button>
            </form>
          </details>
        </div>
      </div>
    `;

    // Mount live animated Motion Video Player for the active step!
    if (st && AV.motion && typeof AV.motion.mount === "function") {
      AV.motion.mount("step-motion-player", {
        plateKey: st.plate_key,
        stepOrder: st.step_order,
        lessonTitle: l.title,
        stepTitle: st.title,
        narrationText: `${st.title}. ${st.explanation_ta} ${st.next_action || ""}`,
      });
    }

    // Bind Deep Masterclass Tabs
    const mcTabs = document.getElementById("mc-tabs");
    if (mcTabs) {
      mcTabs.querySelectorAll(".pill").forEach((btn) => {
        btn.addEventListener("click", () => {
          const target = btn.dataset.mc;
          mcTabs.querySelectorAll(".pill").forEach((b) => b.classList.toggle("active", b === btn));
          document.querySelectorAll(".mc-pane").forEach((pane) => {
            pane.style.display = pane.dataset.mcPane === target ? "block" : "none";
          });
        });
      });
    }

    // Bind Step Pills
    document.getElementById("step-stepper").querySelectorAll(".step-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeIdx = Number(btn.dataset.stepIdx);
        renderWorkspace();
      });
    });

    // Prev / Next
    const prevBtn = document.getElementById("step-prev-btn");
    if (prevBtn && hasPrev) prevBtn.addEventListener("click", () => { activeIdx--; renderWorkspace(); });
    const nextBtn = document.getElementById("step-next-btn");
    if (nextBtn && nextUnlocked) nextBtn.addEventListener("click", () => { activeIdx++; renderWorkspace(); });

    // Complete reading step
    const compBtn = document.getElementById("step-complete-btn");
    if (compBtn) {
      compBtn.addEventListener("click", async () => {
        try {
          const out = await AV.api(`/api/steps/${st.id}/complete/`, { method: "POST" });
          stepsState = out.steps;
          summary = out.summary;
          AV.toast("Step completed! Next step unlocked.", "ok");
          if (activeIdx < stepsState.length - 1 && stepsState[activeIdx + 1].unlocked) activeIdx++;
          renderWorkspace();
        } catch (err) {
          AV.toast(err.message, "error");
        }
      });
    }

    // Practical task submission
    const subForm = document.getElementById("step-submit-form");
    if (subForm) {
      subForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const btn = document.getElementById("step-submit-btn");
        btn.disabled = true; btn.textContent = "Evaluating Submission…";
        try {
          const fd = new FormData(subForm);
          const imgFile = subForm.image.files[0];
          if (imgFile) {
            const metrics = await AV.analyzeImageFile(imgFile);
            fd.append("image_metrics", JSON.stringify(metrics));
          }
          const out = await AV.api(`/api/steps/${st.id}/submit/`, { method: "POST", body: fd });
          stepsState = out.steps;
          summary = out.summary;
          AV.showAchievements(out.new_achievements);
          if (out.submission.status === "approved") {
            AV.toast(`Approved (${Math.round(out.submission.ai_score)}/100)! Next step unlocked.`, "ok");
          } else {
            AV.toast(`Corrections required (${Math.round(out.submission.ai_score)}/100). Review feedback below.`, "error");
          }
          renderWorkspace();
        } catch (err) {
          AV.toast(err.message, "error");
          btn.disabled = false; btn.textContent = "Submit Practical Work";
        }
      });
    }

    // Finish lesson & unlock next lesson
    const finBtn = document.getElementById("finish-lesson-btn");
    if (finBtn) {
      finBtn.addEventListener("click", async () => {
        try {
          const out = await AV.api(`/api/lessons/${l.id}/complete/`, { method: "POST", body: { minutes_spent: l.estimated_minutes } });
          AV.toast("Lesson finished! Progress updated.", "ok");
          AV.showAchievements(out.new_achievements);
          if (out.next_lesson) AV.navigate(`/lesson/${out.next_lesson.id}`);
          else AV.navigate(`/course/${l.course_slug}`);
        } catch (err) {
          AV.toast(err.message, "error");
        }
      });
    }

    // Quiz
    const qForm = document.getElementById("lesson-quiz-form");
    if (qForm) {
      qForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const answers = {};
        (l.assessment_questions || []).forEach((_, qi) => {
          const checked = qForm.querySelector(`input[name="q_${qi}"]:checked`);
          if (checked) answers[String(qi)] = Number(checked.value);
        });
        const out = await AV.api(`/api/lessons/${l.id}/quiz/`, { method: "POST", body: { answers } });
        (out.results || []).forEach((r) => {
          const exp = document.getElementById(`q_exp_${r.index}`);
          if (exp) {
            exp.style.color = r.correct ? "var(--ok)" : "var(--danger)";
            exp.textContent = `${r.correct ? "Correct" : "Review"}: ${r.explanation}`;
          }
        });
        AV.toast(`Quiz score: ${out.score}% (${out.correct}/${out.total})`, out.passed ? "ok" : "info");
      });
    }
  };

  renderWorkspace();
};

/* ---------- UPGRADED ADMIN DASHBOARD (Full LMS CMS + Step Builder + Student Progress Tracker) ---------- */
const _origAdminPage = AV.pages.admin;
AV.pages.admin = async function (el) {
  let tab = "overview";
  let selectedCourseId = "";

  const loadLmsTab = async () => {
    const query = selectedCourseId ? `?course_id=${selectedCourseId}` : "";
    const lms = await AV.api(`/api/admin/lms/${query}`);
    const body = document.getElementById("admin-tab-body");
    if (tab === "lms") {
      const sel = lms.selected_course;
      body.innerHTML = `
        <div class="card mb-3">
          <div class="flex justify-between items-center wrap gap-2">
            <div><div class="eyebrow">Step-by-Step LMS Content Builder</div><h3>Select Course to Edit Modules, Tamil Videos &amp; Unlimited Steps</h3></div>
            <select class="select" id="adm-lms-course-sel" style="max-width:340px;">
              <option value="">-- Choose a course (${lms.courses.length}) --</option>
              ${lms.courses.map((c) => `<option value="${c.id}" ${String(c.id) === String(selectedCourseId) ? "selected" : ""}>${AV.esc(c.title)} (${AV.esc(c.skill_level_tier)})</option>`).join("")}
            </select>
          </div>
        </div>
        ${sel ? `
          <div class="card mb-3">
            <div class="eyebrow mb-2">Edit Course Intro &amp; Tamil YouTube Video</div>
            <form id="adm-edit-course-form" class="flex-col gap-2">
              <div class="grid grid-2">
                <div class="field"><label>Course Title</label><input class="input" name="title" value="${AV.esc(sel.title)}" /></div>
                <div class="field"><label>Skill Level Tier</label><select class="select" name="skill_level_tier">${["Beginner", "Intermediate", "Advanced", "Beginner to Advanced"].map((t) => `<option ${sel.skill_level_tier === t ? "selected" : ""}>${t}</option>`).join("")}</select></div>
              </div>
              <div class="field"><label>Course Introduction (Tamil)</label><textarea class="textarea" name="introduction_ta" style="min-height:60px;">${AV.esc(sel.introduction_ta)}</textarea></div>
              <div class="grid grid-2">
                <div class="field"><label>Recommended Tamil YouTube URL</label><input class="input" name="tamil_video_url" value="${AV.esc(sel.tamil_video_url)}" placeholder="https://www.youtube.com/watch?v=..." /></div>
                <div class="field"><label>Video Title</label><input class="input" name="tamil_video_title" value="${AV.esc(sel.tamil_video_title)}" /></div>
              </div>
              <div class="field"><label>Video Description</label><textarea class="textarea" name="tamil_video_description" style="min-height:50px;">${AV.esc(sel.tamil_video_description)}</textarea></div>
              <div class="flex gap-2">
                <button class="btn btn-primary btn-sm" type="submit">Save Course Settings</button>
                <button class="btn btn-sm" type="button" id="adm-add-mod-btn">+ Add Module</button>
              </div>
            </form>
          </div>
          <div class="flex-col gap-3">
            ${sel.modules.map((m) => `
              <div class="card">
                <div class="eyebrow">Level ${m.level_number} · ${AV.esc(m.level_title)}</div>
                <h3>${AV.esc(m.title)}</h3>
                <div class="flex-col gap-2 mt-2">
                  ${m.lessons.map((ls) => `
                    <div style="border:1px solid var(--border);border-radius:6px;padding:12px;">
                      <div class="flex justify-between items-center wrap gap-2">
                        <div><strong>L${ls.global_order}: ${AV.esc(ls.title)}</strong> <span class="badge">${ls.steps.length} steps</span> ${ls.demo_video_url ? `<span class="badge badge-ok">Video Set</span>` : ""}</div>
                        <div class="flex gap-1">
                          <button class="btn btn-sm" onclick="AV.openQuickVideoModal('lesson', ${ls.id}, '${AV.esc(ls.demo_video_url).replace(/'/g, "\\'")}', '${AV.esc(ls.tamil_video_title).replace(/'/g, "\\'")}')">Edit Video</button>
                          <button class="btn btn-sm btn-primary" onclick="AV.openAddStepModal(${ls.id}, '${AV.esc(ls.title).replace(/'/g, "\\'")}')">+ Add Step</button>
                        </div>
                      </div>
                      <div class="flex-col gap-1 mt-2">
                        ${ls.steps.map((st) => `
                          <div class="flex justify-between items-center gap-2 tiny" style="padding:6px 8px;background:var(--bg-subtle);border-radius:4px;">
                            <span><strong>Step ${st.step_order}:</strong> ${AV.esc(st.title)} ${st.requires_task ? `<span class="badge badge-warn">Task</span>` : ""}</span>
                            <button class="btn btn-sm btn-ghost" style="color:var(--danger);padding:2px 6px;" onclick="AV.adminDeleteStep(${st.id})">Delete</button>
                          </div>`).join("")}
                      </div>
                    </div>`).join("")}
                </div>
              </div>`).join("")}
          </div>` : `<div class="empty-state">Choose any of the ${lms.courses.length} courses above to manage its Tamil YouTube tutorials, modules, lessons, and unlimited interactive steps.</div>`}`;

      document.getElementById("adm-lms-course-sel").addEventListener("change", (e) => {
        selectedCourseId = e.target.value;
        loadLmsTab();
      });
      if (sel) {
        document.getElementById("adm-edit-course-form").addEventListener("submit", async (e) => {
          e.preventDefault();
          const fd = new FormData(e.target);
          await AV.api(`/api/admin/courses/${sel.id}/edit/`, { method: "PATCH", body: Object.fromEntries(fd.entries()) });
          AV.toast("Course & Tamil video saved!", "ok");
          loadLmsTab();
        });
        document.getElementById("adm-add-mod-btn").addEventListener("click", () => {
          AV.openModal(`
            <div class="flex justify-between items-center mb-3"><h3>Add Module to ${AV.esc(sel.title)}</h3><button class="btn btn-sm btn-ghost" onclick="AV.closeModal()">Close</button></div>
            <form id="adm-new-mod-form" class="flex-col gap-3">
              <div class="field"><label>Module Title</label><input class="input" name="title" required /></div>
              <div class="field"><label>Level (1–7)</label><select class="select" name="level_number">${[1,2,3,4,5,6,7].map((n) => `<option value="${n}">Level ${n}</option>`).join("")}</select></div>
              <div class="field"><label>Description</label><textarea class="textarea" name="description"></textarea></div>
              <button class="btn btn-primary" type="submit">Create Module</button>
            </form>`);
          document.getElementById("adm-new-mod-form").addEventListener("submit", async (e) => {
            e.preventDefault();
            await AV.api(`/api/admin/courses/${sel.id}/modules/`, { method: "POST", body: Object.fromEntries(new FormData(e.target).entries()) });
            AV.closeModal(); AV.toast("Module added!", "ok"); loadLmsTab();
          });
        });
      }
    } else if (tab === "reviews") {
      body.innerHTML = `
        <div class="card">
          <div class="eyebrow mb-2">Student Step Task Submissions — Manual Instructor Review</div>
          ${lms.step_submissions.length ? lms.step_submissions.map((s) => `
            <div class="flex justify-between items-start wrap gap-3" style="padding:14px 0;border-bottom:1px solid var(--border);">
              <div style="flex:1;min-width:260px;">
                <div class="flex gap-2 wrap items-center">
                  <strong>${AV.esc(s.student_name)}</strong>
                  <span class="badge ${s.status === "approved" ? "badge-ok" : "badge-danger"}">${AV.esc(s.status)}</span>
                  <span class="badge badge-outline">v${s.version} · AI ${s.ai_score !== null ? Math.round(s.ai_score) : "—"}/100</span>
                </div>
                <div class="tiny muted mt-1">${AV.esc(s.course_title)} → ${AV.esc(s.lesson_title)} → Step ${s.step_order}: ${AV.esc(s.step_title)}</div>
                ${s.answer_text ? `<div class="small mt-2" style="padding:8px;background:var(--bg-subtle);border-radius:4px;">${AV.esc(s.answer_text)}</div>` : ""}
                <div class="flex gap-2 wrap mt-2">
                  ${s.image_url ? `<a href="${AV.esc(s.image_url)}" target="_blank"><img src="${AV.esc(s.image_url)}" style="max-height:90px;border-radius:4px;border:1px solid var(--border);" /></a>` : ""}
                  ${s.document_url ? `<a class="btn btn-sm" href="${AV.esc(s.document_url)}" target="_blank">📎 ${AV.esc(s.document_name || "Document")}</a>` : ""}
                </div>
              </div>
              <div style="min-width:260px;">
                <input class="input mb-1" id="st-sc-${s.id}" type="number" min="0" max="100" placeholder="Instructor Score (0–100)" value="${s.teacher_score ?? ""}" />
                <textarea class="textarea mb-1" id="st-fb-${s.id}" placeholder="Personalized instructor feedback..." style="min-height:54px;">${AV.esc(s.teacher_feedback)}</textarea>
                <div class="flex gap-2">
                  <button class="btn btn-sm btn-primary" style="flex:1;" onclick="AV.adminReviewStep(${s.id}, 'approved')">Approve</button>
                  <button class="btn btn-sm btn-danger" style="flex:1;" onclick="AV.adminReviewStep(${s.id}, 'needs_correction')">Request Fix</button>
                </div>
              </div>
            </div>`).join("") : `<div class="empty-state">No step task submissions yet.</div>`}
        </div>`;
    } else if (tab === "students") {
      body.innerHTML = `
        <div class="card table-wrap">
          <div class="eyebrow mb-2">Individual Student Step Progress</div>
          <table class="table">
            <thead><tr><th>Student</th><th>Overall %</th><th>Completed</th><th>Approved Tasks</th><th>Fix Required</th><th>Pending</th></tr></thead>
            <tbody>
              ${lms.student_progress.map((st) => `
                <tr>
                  <td><strong>${AV.esc(st.username)}</strong><div class="tiny muted">${AV.esc(st.email)}</div></td>
                  <td><strong>${st.overall_pct}%</strong></td>
                  <td>${st.steps_completed}</td>
                  <td><span class="badge badge-ok">${st.steps_approved}</span></td>
                  <td><span class="badge ${st.steps_corrections ? "badge-danger" : ""}">${st.steps_corrections}</span></td>
                  <td>${st.steps_pending}</td>
                </tr>`).join("")}
            </tbody>
          </table>
        </div>`;
    }
  };

  AV.openAddStepModal = function (lessonId, lessonTitle) {
    AV.openModal(`
      <div class="flex justify-between items-center mb-3">
        <div><div class="eyebrow">Add Interactive Step</div><h3>${AV.esc(lessonTitle)}</h3></div>
        <button class="btn btn-sm btn-ghost" onclick="AV.closeModal()">Close</button>
      </div>
      <form id="adm-new-step-form" class="flex-col gap-2">
        <div class="field"><label>Step Title *</label><input class="input" name="title" required placeholder="e.g. Core Shadow Shading (நிழல் நுட்பம்)" /></div>
        <div class="field"><label>Detailed Explanation (Simple Tamil)</label><textarea class="textarea" name="explanation_ta" style="min-height:80px;"></textarea></div>
        <div class="field"><label>English Technical Terms (comma-separated)</label><input class="input" name="english_terms" placeholder="Core Shadow, Terminator, Reflected Light" /></div>
        <div class="field"><label>Step Image / Screenshot (optional)</label><input class="input" type="file" name="image" accept="image/*" /></div>
        <div class="field"><label>Practical Example</label><textarea class="textarea" name="practical_example" style="min-height:50px;"></textarea></div>
        <div class="grid grid-2">
          <div class="field"><label>Key Points (one per line)</label><textarea class="textarea" name="key_points" style="min-height:54px;"></textarea></div>
          <div class="field"><label>Common Mistakes (one per line)</label><textarea class="textarea" name="common_mistakes" style="min-height:54px;"></textarea></div>
        </div>
        <div class="field"><label>What Students Should Do Next</label><input class="input" name="next_action" /></div>
        <label class="flex items-center gap-2 small mt-1"><input type="checkbox" name="requires_task" value="true" /> Require practical task submission &amp; AI/Instructor approval to unlock next step</label>
        <div class="grid grid-2">
          <div class="field"><label>Task Title</label><input class="input" name="task_title" /></div>
          <div class="field"><label>Expected Keywords (comma-separated)</label><input class="input" name="expected_keywords" placeholder="shadow, light, value" /></div>
        </div>
        <div class="field"><label>Task Prompt</label><textarea class="textarea" name="task_prompt" style="min-height:54px;"></textarea></div>
        <button class="btn btn-primary mt-1" type="submit">Add Learning Step</button>
      </form>`, { large: true });
    document.getElementById("adm-new-step-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      await AV.api(`/api/admin/lessons/${lessonId}/steps/`, { method: "POST", body: new FormData(e.target) });
      AV.closeModal(); AV.toast("New learning step added!", "ok"); loadLmsTab();
    });
  };

  AV.adminDeleteStep = async function (stepId) {
    if (!confirm("Delete this learning step?")) return;
    await AV.api(`/api/admin/steps/${stepId}/`, { method: "DELETE" });
    AV.toast("Step deleted."); loadLmsTab();
  };

  AV.adminReviewStep = async function (subId, status) {
    await AV.api(`/api/admin/step-submissions/${subId}/review/`, {
      method: "POST",
      body: {
        status,
        teacher_score: document.getElementById(`st-sc-${subId}`).value,
        teacher_feedback: document.getElementById(`st-fb-${subId}`).value,
      },
    });
    AV.toast(`Submission marked as ${status}.`, "ok");
    loadLmsTab();
  };

  // Render tabbed Admin Console preserving the original Admin Overview!
  el.innerHTML = `
    <div class="admin-tabs" id="admin-tabs">
      <button class="pill active" data-tab="overview">Overview &amp; Catalog</button>
      <button class="pill" data-tab="lms">Courses, Videos &amp; Step Builder</button>
      <button class="pill" data-tab="reviews">Step Task Reviews</button>
      <button class="pill" data-tab="students">Student Progress Tracker</button>
    </div>
    <div id="admin-tab-body"></div>`;

  const switchTab = async (nextTab) => {
    tab = nextTab;
    document.getElementById("admin-tabs").querySelectorAll(".pill").forEach((p) => p.classList.toggle("active", p.dataset.tab === tab));
    if (tab === "overview") {
      await _origAdminPage(document.getElementById("admin-tab-body"));
    } else {
      await loadLmsTab();
    }
  };

  document.getElementById("admin-tabs").querySelectorAll(".pill").forEach((p) => {
    p.addEventListener("click", () => switchTab(p.dataset.tab));
  });
  await switchTab("overview");
};
