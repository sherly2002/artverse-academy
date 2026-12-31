/* =====================================================================
   ARTVERSE Extra Pages:
   16. Art Journal  17. Materials Library  18. Art History
   19. Monthly Reports  20. Student Profile  21. Settings
   22. Admin Dashboard
   ===================================================================== */

window.AV = window.AV || {};
AV.pages = AV.pages || {};

/* 16. PERSONAL ART JOURNAL (All 6 reflection fields) */
AV.pages.journal = async function (el) {
  const [meds, res] = await Promise.all([AV.ensureMediums(), AV.api("/api/journal/")]);
  el.innerHTML = `
    <div class="page-header">
      <div>
        <div class="eyebrow">Reflective Practice Log</div>
        <h1>Personal Art Journal</h1>
        <p class="muted small mt-1">Document what you learned, struggled with, improved, and plan to practice next.</p>
      </div>
    </div>
    <div class="grid grid-2 gap-4" style="align-items:start;">
      <div class="card">
        <div class="eyebrow mb-2">New Reflection Entry</div>
        <form id="journal-form" class="flex-col gap-2">
          <div class="grid grid-2">
            <div class="field"><label>Date</label><input class="input" type="date" name="entry_date" value="${new Date().toISOString().slice(0, 10)}" /></div>
            <div class="field"><label>Hours Practiced</label><input class="input" type="number" step="0.25" min="0" max="16" name="hours_practiced" value="0.5" /></div>
          </div>
          <div class="grid grid-2">
            <div class="field"><label>Medium</label><select class="select" name="medium_id"><option value="">General</option>${meds.map((m) => `<option value="${m.id}">${AV.esc(m.name)}</option>`).join("")}</select></div>
            <div class="field"><label>Studio Mood</label><select class="select" name="mood"><option>Focused</option><option>Inspired</option><option>Challenged</option><option>Calm</option><option>Breakthrough</option></select></div>
          </div>
          <div class="field"><label>Title</label><input class="input" name="title" placeholder="e.g. Eye planes & catchlight session" /></div>
          <div class="field"><label>What I learned today</label><textarea class="textarea" name="learned_today" style="min-height:56px;"></textarea></div>
          <div class="field"><label>What I practiced</label><textarea class="textarea" name="practiced" style="min-height:56px;"></textarea></div>
          <div class="field"><label>What was difficult</label><textarea class="textarea" name="difficulties" style="min-height:56px;"></textarea></div>
          <div class="field"><label>Mistakes I made</label><textarea class="textarea" name="mistakes_made" style="min-height:56px;"></textarea></div>
          <div class="field"><label>What improved</label><textarea class="textarea" name="improved" style="min-height:56px;"></textarea></div>
          <div class="field"><label>What I need to practice next</label><textarea class="textarea" name="next_practice" style="min-height:56px;"></textarea></div>
          <button class="btn btn-primary mt-1" type="submit">Save Journal Entry</button>
        </form>
      </div>
      <div class="flex-col gap-3">
        ${(res.entries || []).length ? res.entries.map((e) => `
          <div class="card">
            <div class="flex justify-between items-start gap-2">
              <div>
                <div class="eyebrow">${AV.formatDate(e.entry_date)} · ${AV.esc(e.mood)}${e.medium_name ? ` · ${AV.esc(e.medium_name)}` : ""} · ${e.hours_practiced}h</div>
                <h3 class="mt-1">${AV.esc(e.title)}</h3>
              </div>
              <button class="btn btn-sm btn-ghost" style="color:var(--danger);" onclick="AV.deleteJournal(${e.id})">Delete</button>
            </div>
            <div class="grid grid-2 gap-2 mt-2 small">
              ${e.learned_today ? `<div><strong>Learned:</strong> ${AV.esc(e.learned_today)}</div>` : ""}
              ${e.practiced ? `<div><strong>Practiced:</strong> ${AV.esc(e.practiced)}</div>` : ""}
              ${e.difficulties ? `<div><strong>Difficult:</strong> ${AV.esc(e.difficulties)}</div>` : ""}
              ${e.mistakes_made ? `<div><strong>Mistakes:</strong> ${AV.esc(e.mistakes_made)}</div>` : ""}
              ${e.improved ? `<div><strong>Improved:</strong> ${AV.esc(e.improved)}</div>` : ""}
              ${e.next_practice ? `<div><strong>Next:</strong> ${AV.esc(e.next_practice)}</div>` : ""}
            </div>
          </div>`).join("") : `<div class="empty-state">Your art journal is ready for its first entry.</div>`}
      </div>
    </div>
  `;

  document.getElementById("journal-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    const body = Object.fromEntries(fd.entries());
    const out = await AV.api("/api/journal/", { method: "POST", body });
    AV.toast("Journal entry saved!", "ok");
    AV.showAchievements(out.new_achievements);
    AV.pages.journal(el);
  });
};

AV.deleteJournal = async function (id) {
  await AV.api(`/api/journal/${id}/`, { method: "DELETE" });
  AV.pages.journal(document.getElementById("page-content"));
};

/* 17. ART MATERIALS & TOOLS LIBRARY */
AV.pages.materials = async function (el) {
  const res = await AV.api("/api/materials/");
  let cat = "all";
  let q = "";
  const render = () => {
    const items = (res.materials || []).filter((m) => (cat === "all" || m.category === cat) && (!q || m.name.toLowerCase().includes(q) || m.description.toLowerCase().includes(q)));
    document.getElementById("mat-grid").innerHTML = items.map((m) => `
      <div class="card">
        <div class="plate-frame mb-2"><img src="/plates/${AV.esc(m.plate_key)}.svg?v=3" alt="${AV.esc(m.name)}"/></div>
        <span class="badge">${AV.esc(m.category)}</span>
        <h3 class="mt-2">${AV.esc(m.name)}</h3>
        <p class="small muted mt-1">${AV.esc(m.description)}</p>
        <div class="small mt-2"><strong>How to use:</strong> ${AV.esc(m.how_to_use)}</div>
        <div class="small mt-1"><strong>Beginner pick:</strong> ${AV.esc(m.beginner_recommendation)}</div>
        <div class="small mt-1"><strong>Maintenance:</strong> ${AV.esc(m.maintenance)}</div>
        ${(m.common_mistakes || []).length ? `<div class="tiny muted mt-2"><strong>Avoid:</strong> ${m.common_mistakes.map((x) => AV.esc(x)).join(" · ")}</div>` : ""}
      </div>`).join("");
  };
  el.innerHTML = `
    <div class="page-header">
      <div><div class="eyebrow">Atelier Reference</div><h1>Materials &amp; Tools Guide</h1><p class="muted small mt-1">How to select, use, and maintain pencils, papers, canvases, brushes, pastels, charcoal, and digital tablets.</p></div>
      <input class="input" id="mat-search" placeholder="Search tools..." style="max-width:260px;" />
    </div>
    <div class="pills mb-3" id="mat-pills">
      <button class="pill active" data-cat="all">All Categories</button>
      ${(res.categories || []).map((c) => `<button class="pill" data-cat="${AV.esc(c)}">${AV.esc(c)}</button>`).join("")}
    </div>
    <div class="grid grid-auto-lg" id="mat-grid"></div>`;
  document.getElementById("mat-search").addEventListener("input", (e) => { q = e.target.value.trim().toLowerCase(); render(); });
  document.getElementById("mat-pills").querySelectorAll(".pill").forEach((b) => {
    b.addEventListener("click", () => {
      cat = b.dataset.cat;
      document.getElementById("mat-pills").querySelectorAll(".pill").forEach((x) => x.classList.remove("active"));
      b.classList.add("active"); render();
    });
  });
  render();
};

/* 18. ART HISTORY & ARTIST KNOWLEDGE */
AV.pages.history = async function (el) {
  const res = await AV.api("/api/history/");
  let t = "all";
  let q = "";
  const render = () => {
    const items = (res.entries || []).filter((h) => (t === "all" || h.entry_type === t) && (!q || h.title.toLowerCase().includes(q) || h.summary.toLowerCase().includes(q)));
    document.getElementById("hist-grid").innerHTML = items.map((h) => `
      <div class="card">
        <div class="plate-frame mb-2"><img src="/plates/${AV.esc(h.plate_key)}.svg?v=3" alt="${AV.esc(h.title)}"/></div>
        <div class="flex justify-between items-center gap-1"><span class="badge">${AV.esc(h.entry_type)}</span><span class="tiny muted">${AV.esc(h.period)}</span></div>
        <h3 class="mt-2">${AV.esc(h.title)}</h3>
        <div class="tiny muted">${AV.esc(h.region)}</div>
        <p class="small mt-2">${AV.esc(h.summary)}</p>
        <div class="mt-2 flex gap-1 wrap">${(h.key_characteristics || []).map((c) => `<span class="tiny badge badge-outline">${AV.esc(c)}</span>`).join("")}</div>
        ${(h.notable_works || []).length ? `<div class="tiny muted mt-2"><strong>Notable works:</strong> ${h.notable_works.map((w) => AV.esc(w)).join(", ")}</div>` : ""}
      </div>`).join("");
  };
  el.innerHTML = `
    <div class="page-header">
      <div><div class="eyebrow">Cultural &amp; Historical Literacy</div><h1>Art History &amp; Masters</h1><p class="muted small mt-1">Movements, biographies, and traditional art cultures spanning Classical, Renaissance, Modern, Contemporary, and heritage crafts.</p></div>
      <input class="input" id="hist-search" placeholder="Search movements or artists..." style="max-width:260px;" />
    </div>
    <div class="pills mb-3" id="hist-pills">
      <button class="pill active" data-t="all">All</button>
      <button class="pill" data-t="movement">Movements</button>
      <button class="pill" data-t="artist">Famous Artists</button>
      <button class="pill" data-t="tradition">Traditional Cultures</button>
    </div>
    <div class="grid grid-auto-lg" id="hist-grid"></div>`;
  document.getElementById("hist-search").addEventListener("input", (e) => { q = e.target.value.trim().toLowerCase(); render(); });
  document.getElementById("hist-pills").querySelectorAll(".pill").forEach((b) => {
    b.addEventListener("click", () => {
      t = b.dataset.t;
      document.getElementById("hist-pills").querySelectorAll(".pill").forEach((x) => x.classList.remove("active"));
      b.classList.add("active"); render();
    });
  });
  render();
};

/* 19. MONTHLY REPORTS + REAL PDF EXPORT */
AV.pages.reports = async function (el) {
  const now = new Date();
  let year = now.getFullYear(), month = now.getMonth() + 1;
  const load = async () => {
    const { report: r } = await AV.api(`/api/reports/monthly/?year=${year}&month=${month}`);
    document.getElementById("report-body").innerHTML = `
      <div class="card card-dark flex justify-between items-center wrap gap-3 mb-3">
        <div>
          <div class="eyebrow" style="color:inherit;opacity:0.65;">Verified Monthly Snapshot</div>
          <h2>${AV.esc(r.month_label)}</h2>
          <p class="muted small mt-1">Student: ${AV.esc(r.student_name)} · ${AV.esc(r.current_level)}</p>
        </div>
        <a class="btn" style="background:var(--accent-fg);color:var(--accent);border-color:transparent;" href="/api/reports/monthly/pdf/?year=${r.year}&month=${r.month}">${AV.icon("pdf")} Download PDF Report</a>
      </div>
      <div class="grid grid-4 mb-3">
        <div class="card"><div class="eyebrow">Overall Progress</div><div class="kpi-value mt-1">${r.overall_progress_pct}%</div></div>
        <div class="card"><div class="eyebrow">Lessons Done</div><div class="kpi-value mt-1">${r.lessons_completed_month}</div></div>
        <div class="card"><div class="eyebrow">Practice Hours</div><div class="kpi-value mt-1">${r.practice_hours_month}h</div></div>
        <div class="card"><div class="eyebrow">Artworks Created</div><div class="kpi-value mt-1">${r.artworks_created_month}</div></div>
      </div>
      <div class="grid grid-2 mb-3">
        <div class="card">
          <div class="eyebrow mb-2">Priority Weak Areas</div>
          <ul class="small" style="margin:0;padding-left:18px;">${r.weak_areas.map((w) => `<li>${AV.esc(w)}</li>`).join("")}</ul>
        </div>
        <div class="card">
          <div class="eyebrow mb-2">Active Mediums</div>
          ${r.active_mediums.length ? r.active_mediums.map((m) => `<div class="small flex justify-between"><span>${AV.esc(m.name)}</span><strong>${m.progress_pct}%</strong></div>`).join("") : `<div class="muted small">No medium progress recorded in this period.</div>`}
        </div>
      </div>
      <div class="card">
        <div class="eyebrow mb-2">Next Month's Goals (Included in PDF)</div>
        <textarea class="textarea" id="report-goals" placeholder="Write your focus goals for next month...">${AV.esc(r.next_month_goals)}</textarea>
        <button class="btn btn-primary mt-2" id="save-goals-btn">Save Goals to Report</button>
      </div>`;
    document.getElementById("save-goals-btn").addEventListener("click", async () => {
      await AV.api("/api/reports/monthly/", { method: "POST", body: { year, month, next_month_goals: document.getElementById("report-goals").value } });
      AV.toast("Monthly report goals saved!", "ok");
    });
  };
  el.innerHTML = `
    <div class="page-header">
      <div><div class="eyebrow">Downloadable Records</div><h1>Monthly Progress Reports</h1></div>
      <div class="flex gap-2">
        <select class="select" id="rep-month" style="width:auto;">${Array.from({ length: 12 }, (_, i) => `<option value="${i + 1}" ${i + 1 === month ? "selected" : ""}>${new Date(2000, i, 1).toLocaleString(undefined, { month: "long" })}</option>`).join("")}</select>
        <input class="input" id="rep-year" type="number" value="${year}" style="width:92px;" />
      </div>
    </div>
    <div id="report-body"></div>`;
  document.getElementById("rep-month").addEventListener("change", (e) => { month = Number(e.target.value); load(); });
  document.getElementById("rep-year").addEventListener("change", (e) => { year = Number(e.target.value); load(); });
  load();
};

/* 20. STUDENT PROFILE */
AV.pages.profile = async function (el) {
  const { user, progress } = await AV.api("/api/profile/");
  el.innerHTML = `
    <div class="page-header"><div><div class="eyebrow">Identity &amp; Artist Bio</div><h1>Student Profile</h1></div></div>
    <div class="grid grid-2 gap-4" style="align-items:start;">
      <div class="card">
        <div class="flex items-center gap-3 mb-3">
          <div class="avatar-circle" style="width:68px;height:68px;font-size:26px;">
            ${user.avatar_url ? `<img src="${AV.esc(user.avatar_url)}" alt="Avatar"/>` : AV.esc((user.display_name || "A")[0].toUpperCase())}
          </div>
          <div>
            <h2>${AV.esc(user.display_name)}</h2>
            <div class="tiny muted">@${AV.esc(user.username)} · Joined ${AV.formatDate(user.date_joined)}</div>
            <span class="badge mt-1">${AV.esc(progress.current_level)}</span>
          </div>
        </div>
        <form id="avatar-form" class="flex items-center gap-2 mb-3">
          <input class="input" type="file" name="avatar" accept="image/*" style="font-size:12px;padding:6px;" />
          <button class="btn btn-sm" type="submit">Update Photo</button>
        </form>
        <form id="profile-form" class="flex-col gap-3">
          <div class="field"><label>Display Name</label><input class="input" name="display_name" value="${AV.esc(user.display_name)}" /></div>
          <div class="field"><label>Artist Bio</label><textarea class="textarea" name="bio" placeholder="Share your artistic goals, favorite subjects, and mediums...">${AV.esc(user.bio)}</textarea></div>
          <button class="btn btn-primary" type="submit">Save Profile</button>
        </form>
      </div>
      <div class="card">
        <div class="eyebrow mb-2">Studio Snapshot</div>
        <div class="grid grid-2 gap-3 mt-2">
          <div><div class="kpi-value">${progress.lessons_completed}</div><div class="tiny muted">LESSONS DONE</div></div>
          <div><div class="kpi-value">${progress.total_artworks}</div><div class="tiny muted">ARTWORKS</div></div>
          <div><div class="kpi-value">${progress.total_practice_hours}h</div><div class="tiny muted">PRACTICE HOURS</div></div>
          <div><div class="kpi-value">${progress.streak_longest}d</div><div class="tiny muted">LONGEST STREAK</div></div>
        </div>
      </div>
    </div>`;
  document.getElementById("avatar-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const res = await AV.api("/api/profile/", { method: "POST", body: new FormData(e.target) });
    AV.state.user = res.user; AV.toast("Avatar updated!", "ok"); AV.pages.profile(el);
  });
  document.getElementById("profile-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    const res = await AV.api("/api/profile/", { method: "PATCH", body: { display_name: fd.get("display_name"), bio: fd.get("bio") } });
    AV.state.user = res.user; AV.toast("Profile saved!", "ok"); AV.pages.profile(el);
  });
};

/* 21. SETTINGS */
AV.pages.settings = async function (el) {
  const [meds, { user }] = await Promise.all([AV.ensureMediums(), AV.api("/api/profile/")]);
  const selSet = new Set(user.selected_medium_ids || []);
  el.innerHTML = `
    <div class="page-header"><div><div class="eyebrow">Preferences</div><h1>Studio Settings</h1></div></div>
    <form id="settings-form" class="card flex-col gap-3" style="max-width:760px;">
      <div class="grid grid-2">
        <div class="field">
          <label>Appearance Theme</label>
          <select class="select" name="theme">
            <option value="light" ${user.theme === "light" ? "selected" : ""}>Gallery Light (Warm Paper)</option>
            <option value="dark" ${user.theme === "dark" ? "selected" : ""}>Atelier Dark (Obsidian)</option>
          </select>
        </div>
        <div class="field"><label>Daily Goal (minutes)</label><input class="input" type="number" name="daily_goal_minutes" min="5" max="480" value="${user.daily_goal_minutes}" /></div>
      </div>
      <div class="grid grid-2">
        <div class="field"><label>Weekly Practice Goal (hours)</label><input class="input" type="number" step="0.5" name="weekly_goal_hours" value="${user.weekly_goal_hours}" /></div>
        <div class="field"><label>Weekly Artwork Goal</label><input class="input" type="number" name="weekly_goal_artworks" value="${user.weekly_goal_artworks}" /></div>
      </div>
      <div class="field">
        <label>Preferred Art Mediums (Tunes your adaptive learning path)</label>
        <div style="display:flex;flex-wrap:wrap;gap:6px;max-height:190px;overflow-y:auto;padding:10px;border:1px solid var(--border);border-radius:6px;">
          ${meds.map((m) => `<label class="pill" style="display:inline-flex;align-items:center;gap:5px;font-size:11.5px;padding:4px 9px;"><input type="checkbox" name="med_id" value="${m.id}" ${selSet.has(m.id) ? "checked" : ""}/> ${AV.esc(m.name)}</label>`).join("")}
        </div>
      </div>
      <label class="flex items-center gap-2 small"><input type="checkbox" name="email_reminders" ${user.email_reminders ? "checked" : ""} /> Keep weekly practice reminders enabled</label>
      <div><button class="btn btn-primary" type="submit">Save Settings</button></div>
    </form>`;
  document.getElementById("settings-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    const medIds = Array.from(e.target.querySelectorAll('input[name="med_id"]:checked')).map((x) => Number(x.value));
    const res = await AV.api("/api/profile/", {
      method: "PATCH",
      body: {
        theme: fd.get("theme"),
        daily_goal_minutes: Number(fd.get("daily_goal_minutes")),
        weekly_goal_hours: Number(fd.get("weekly_goal_hours")),
        weekly_goal_artworks: Number(fd.get("weekly_goal_artworks")),
        email_reminders: e.target.elements.email_reminders.checked,
        selected_medium_ids: medIds,
      },
    });
    AV.state.user = res.user;
    AV.applyTheme(res.user.theme);
    AV.toast("Settings updated!", "ok");
  });
};

/* 22. ADMIN DASHBOARD */
AV.pages.admin = async function (el) {
  let data;
  try { data = await AV.api("/api/admin/overview/"); } catch (err) {
    el.innerHTML = `<div class="card empty-state"><h3>Admin Access Required</h3><p class="mt-2">${AV.esc(err.message)}</p></div>`;
    return;
  }
  const s = data.stats;
  el.innerHTML = `
    <div class="page-header">
      <div><div class="eyebrow">Academy Management Console</div><h1>Admin Dashboard</h1><p class="muted small mt-1">Expand mediums, author courses &amp; lessons, review submissions with verified teacher critiques, and monitor activity.</p></div>
    </div>
    <div class="grid grid-4 mb-3">
      <div class="card"><div class="eyebrow">Students</div><div class="kpi-value mt-1">${s.total_students}</div></div>
      <div class="card"><div class="eyebrow">Mediums</div><div class="kpi-value mt-1">${s.total_mediums}</div></div>
      <div class="card"><div class="eyebrow">Courses / Lessons</div><div class="kpi-value mt-1">${s.total_courses} / ${s.total_lessons}</div></div>
      <div class="card"><div class="eyebrow">Pending Reviews</div><div class="kpi-value mt-1">${s.pending_submissions}</div></div>
    </div>

    <div class="grid grid-3 mb-3">
      <!-- Add Medium -->
      <div class="card">
        <div class="eyebrow mb-2">Expand Medium Library</div>
        <form id="adm-med-form" class="flex-col gap-2">
          <input class="input" name="name" placeholder="New medium name (e.g. Pyrography)" required />
          <select class="select" name="category_id">${data.categories.filter((c) => c.section === "mediums").map((c) => `<option value="${c.id}">${AV.esc(c.name)}</option>`).join("")}</select>
          <textarea class="textarea" name="summary" placeholder="Short medium overview..." style="min-height:60px;"></textarea>
          <button class="btn btn-primary btn-sm" type="submit">Add Medium</button>
        </form>
      </div>
      <!-- Create Course -->
      <div class="card">
        <div class="eyebrow mb-2">Create 7-Level Course</div>
        <form id="adm-course-form" class="flex-col gap-2">
          <input class="input" name="title" placeholder="Course title" required />
          <select class="select" name="course_type"><option value="medium">Medium Course</option><option value="specialized">Specialized Course</option><option value="portrait">Portrait Track</option></select>
          <input class="input" type="number" name="estimated_hours" value="40" placeholder="Estimated hours" />
          <button class="btn btn-primary btn-sm" type="submit">Create Course</button>
        </form>
      </div>
      <!-- Add Lesson -->
      <div class="card">
        <div class="eyebrow mb-2">Add Lesson + Media</div>
        <form id="adm-lesson-form" class="flex-col gap-2">
          <select class="select" name="course_id">${data.courses.slice(0, 60).map((c) => `<option value="${c.id}">${AV.esc(c.title)}</option>`).join("")}</select>
          <input class="input" name="title" placeholder="Lesson title" required />
          <select class="select" name="level_number">${[1,2,3,4,5,6,7].map((n) => `<option value="${n}">Level ${n}</option>`).join("")}</select>
          <input class="input" name="demo_video_url" placeholder="Demo video URL (optional)" />
          <input class="input" type="file" name="reference_image" accept="image/*" style="font-size:11px;padding:4px;" />
          <button class="btn btn-primary btn-sm" type="submit">Add Lesson</button>
        </form>
      </div>
    </div>

    <div class="card mb-3">
      <div class="eyebrow mb-2">Student Assignment Submissions (Provide Verified Teacher Critique)</div>
      ${data.submissions.length ? data.submissions.map((sub) => `
        <div class="flex justify-between items-start wrap gap-3" style="padding:12px 0;border-bottom:1px solid var(--border);">
          <div>
            <strong>${AV.esc(sub.student_name)}</strong> — ${AV.esc(sub.lesson_title)} <span class="badge ${sub.status === "reviewed" ? "badge-ok" : "badge-warn"}">${AV.esc(sub.status)}</span>
            <div class="tiny muted">${AV.esc(sub.course_title)} · ${AV.formatDate(sub.submitted_at)}</div>
            ${sub.notes ? `<div class="small mt-1">"${AV.esc(sub.notes)}"</div>` : ""}
            ${sub.artwork_url ? `<img src="${AV.esc(sub.artwork_url)}" style="max-height:90px;margin-top:6px;border-radius:4px;border:1px solid var(--border);" />` : ""}
          </div>
          <div style="min-width:260px;">
            <input class="input mb-1" id="grd-${sub.id}" type="number" min="0" max="100" placeholder="Grade (0-100)" value="${sub.teacher_grade ?? ""}" />
            <textarea class="textarea mb-1" id="fb-${sub.id}" placeholder="Verified teacher critique..." style="min-height:52px;">${AV.esc(sub.teacher_feedback)}</textarea>
            <button class="btn btn-sm btn-primary" onclick="AV.adminReview(${sub.id})">Post Verified Review</button>
          </div>
        </div>`).join("") : `<div class="empty-state">No student submissions waiting yet.</div>`}
    </div>

    <div class="grid grid-2">
      <div class="card table-wrap">
        <div class="eyebrow mb-2">Registered Students</div>
        <table class="table">
          <thead><tr><th>Student</th><th>Role</th><th>Lessons</th><th>Artworks</th></tr></thead>
          <tbody>
            ${data.students.map((st) => `<tr><td><strong>${AV.esc(st.display_name)}</strong><div class="tiny muted">${AV.esc(st.email)}</div></td><td>${AV.esc(st.role)}</td><td>${st.lessons_completed}</td><td>${st.artworks_count}</td></tr>`).join("")}
          </tbody>
        </table>
      </div>
      <div class="card">
        <div class="eyebrow mb-2">Platform Activity Log</div>
        ${data.activity_logs.slice(0, 14).map((l) => `<div class="small" style="padding:6px 0;border-bottom:1px solid var(--border);"><strong>${AV.esc(l.user)}</strong> · ${AV.esc(l.detail)} <span class="tiny muted">${AV.formatDate(l.created_at)}</span></div>`).join("")}
      </div>
    </div>`;

  document.getElementById("adm-med-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    await AV.api("/api/admin/mediums/", { method: "POST", body: { name: fd.get("name"), category_id: Number(fd.get("category_id")), summary: fd.get("summary") } });
    AV.state.mediumsCache = null; AV.toast("New art medium added to library!", "ok"); AV.pages.admin(el);
  });
  document.getElementById("adm-course-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    await AV.api("/api/admin/courses/", { method: "POST", body: Object.fromEntries(fd.entries()) });
    AV.toast("7-level course created!", "ok"); AV.pages.admin(el);
  });
  document.getElementById("adm-lesson-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    await AV.api("/api/admin/lessons/", { method: "POST", body: new FormData(e.target) });
    AV.toast("Lesson added!", "ok"); AV.pages.admin(el);
  });
};

AV.adminReview = async function (subId) {
  await AV.api(`/api/admin/submissions/${subId}/review/`, {
    method: "POST",
    body: {
      teacher_grade: document.getElementById(`grd-${subId}`).value,
      teacher_feedback: document.getElementById(`fb-${subId}`).value,
      status: "reviewed",
    },
  });
  AV.toast("Verified teacher review posted!", "ok");
  AV.pages.admin(document.getElementById("page-content"));
};
