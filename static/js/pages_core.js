/* =====================================================================
   ARTVERSE Core Pages:
   1. Landing  2. Register  3. Login  4. Student Dashboard
   5. Art Medium Library  6. Course Categories  7. Course Details
   8. Lesson Viewer
   ===================================================================== */

window.AV = window.AV || {};
AV.pages = AV.pages || {};

/* 1. WELCOME / LANDING PAGE */
AV.pages.landing = async function (el) {
  let stats = { total_mediums: 68, total_courses: 92, total_lessons: 708, featured_courses: [] };
  try { stats = await AV.api("/api/public/stats/"); } catch (_) {}

  el.innerHTML = `
    <header class="landing-nav">
      <div class="flex items-center gap-2" style="cursor:pointer;" onclick="AV.navigate('/')">
        <div class="brand-monogram">A</div>
        <div class="brand-text"><strong>ARTVERSE</strong><span>The Ultimate Art Academy</span></div>
      </div>
      <div class="flex items-center gap-2">
        <button class="btn btn-icon btn-ghost" onclick="AV.toggleTheme()" title="Toggle theme">${AV.icon(AV.state.theme === "dark" ? "sun" : "moon")}</button>
        <button class="btn btn-ghost" onclick="AV.navigate('/mediums')">Curriculum</button>
        <button class="btn btn-ghost" onclick="AV.navigate('/history')">Art History</button>
        ${AV.state.user
          ? `<button class="btn btn-primary" onclick="AV.navigate('/dashboard')">Open Studio</button>`
          : `<button class="btn" onclick="AV.navigate('/login')">Sign In</button>
             <button class="btn btn-primary" onclick="AV.navigate('/register')">Enroll Free</button>`}
      </div>
    </header>

    <section class="landing-hero">
      <div>
        <div class="eyebrow mb-2">International Online Art Conservatory</div>
        <h1>Master every medium, from your very first line to gallery-level work.</h1>
        <p class="muted mt-3" style="font-size:16px;max-width:560px;line-height:1.65;">
          ARTVERSE unites traditional fine arts, heritage decorative crafts, digital production, and 3D sculpture into one structured seven-level curriculum—complete with an interactive practice studio, portfolio versioning, progress analytics, and honest AI-assisted critique.
        </p>
        <div class="flex gap-2 wrap mt-4">
          <button class="btn btn-primary btn-lg" onclick="AV.navigate('${AV.state.user ? "/dashboard" : "/register"}')">Begin Level 1 Free</button>
          <button class="btn btn-lg" onclick="AV.navigate('/mediums')">Explore ${stats.total_mediums} Mediums</button>
        </div>
        <div class="grid grid-3 mt-4" style="max-width:460px;">
          <div><div class="kpi-value">${stats.total_mediums}</div><div class="tiny muted">ART MEDIUMS</div></div>
          <div><div class="kpi-value">${stats.total_courses}</div><div class="tiny muted">COURSES</div></div>
          <div><div class="kpi-value">${stats.total_lessons}</div><div class="tiny muted">LESSONS</div></div>
        </div>
      </div>
      <div class="grid grid-2" style="gap:14px;">
        <div class="plate-frame" style="grid-column:span 2;"><img src="/plates/loomis_head.svg?v=3" alt="Loomis portrait construction"/></div>
        <div class="plate-frame"><img src="/plates/shading_sphere.svg?v=3" alt="Sphere light and shadow"/></div>
        <div class="plate-frame"><img src="/plates/perspective_grid.svg?v=3" alt="Two-point perspective"/></div>
      </div>
    </section>

    <section class="landing-section">
      <div class="flex justify-between items-center wrap gap-2 mb-3">
        <div>
          <div class="eyebrow">Signature Tracks</div>
          <h2>From Fundamentals to Professional Mastery</h2>
        </div>
        <button class="btn" onclick="AV.navigate('/categories')">View All Categories</button>
      </div>
      <div class="grid grid-3">
        ${(stats.featured_courses || []).map((c) => `
          <div class="card card-hover" onclick="AV.navigate('/course/${AV.esc(c.slug)}')">
            <div class="plate-frame mb-2"><img src="/plates/${AV.esc(c.plate_key)}.svg?v=3" alt="${AV.esc(c.title)}"/></div>
            <div class="eyebrow">${AV.esc(c.course_type)} · ${c.lesson_count} Lessons</div>
            <h3 class="mt-1">${AV.esc(c.title)}</h3>
            <p class="small muted mt-1">${AV.esc(c.subtitle)}</p>
          </div>`).join("")}
      </div>
    </section>

    <section class="landing-section">
      <div class="eyebrow mb-2">Seven Progressive Levels</div>
      <h2>Every medium taught step-by-step</h2>
      <div class="grid grid-auto mt-3">
        ${[
          ["01", "Absolute Beginner", "Materials, posture, tools, and confident first marks."],
          ["02", "Basic Skills", "Stroke control, primitive shapes, and clean studies."],
          ["03", "Foundation", "Proportions, values, perspective, and core techniques."],
          ["04", "Intermediate", "Complete cohesive artworks with convincing lighting."],
          ["05", "Advanced", "Complex scenes, realism, and demanding applications."],
          ["06", "Expert", "Exhibition-ready technical precision and refinement."],
          ["07", "Professional Mastery", "Original artistic voice and curated portfolio."],
        ].map(([n, t, d]) => `
          <div class="card">
            <div class="eyebrow">Level ${n}</div>
            <h3 class="mt-1">${t}</h3>
            <p class="small muted mt-1">${d}</p>
          </div>`).join("")}
      </div>
    </section>
  `;
};

/* 2. LOGIN PAGE */
AV.pages.login = function (el) {
  el.innerHTML = `
    <div class="auth-layout">
      <div class="auth-art-panel">
        <div class="flex items-center gap-2" style="cursor:pointer;" onclick="AV.navigate('/')">
          <div class="brand-monogram" style="background:#f4f2ec;color:#111;">A</div>
          <div class="brand-text"><strong>ARTVERSE</strong><span style="color:#9e9b95;">The Ultimate Art Academy</span></div>
        </div>
        <div>
          <div class="plate-frame" style="margin-bottom:24px;border-color:#333;"><img src="/plates/shading_sphere.svg?v=3" alt="Academy plate"/></div>
          <h2 style="color:#f4f2ec;font-size:28px;">Discipline turns observation into mastery.</h2>
          <p style="color:#a8a59e;margin-top:10px;">Every percentage, streak, and assessment inside your studio is calculated strictly from your real completed work.</p>
        </div>
        <div class="tiny" style="color:#777;">Structured from Level 1 Absolute Beginner to Professional Mastery.</div>
      </div>
      <div class="auth-form-panel">
        <div class="auth-box">
          <div class="eyebrow">Welcome Back</div>
          <h1 class="mt-1">Sign in to your Studio</h1>
          <p class="muted small mt-1">New to ARTVERSE? <a href="#" onclick="AV.navigate('/register');return false;" style="text-decoration:underline;">Create a student account</a></p>
          <form id="login-form" class="flex-col gap-3 mt-4">
            <div class="field"><label>Username or Email</label><input class="input" name="username" required autofocus /></div>
            <div class="field"><label>Password</label><input class="input" type="password" name="password" required /></div>
            <div id="login-err" class="small" style="color:var(--danger);display:none;"></div>
            <button class="btn btn-primary btn-lg" type="submit" id="login-submit">Sign In</button>
          </form>
        </div>
      </div>
    </div>`;

  document.getElementById("login-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const errEl = document.getElementById("login-err");
    const submitBtn = document.getElementById("login-submit");
    errEl.style.display = "none";
    submitBtn.disabled = true;
    submitBtn.textContent = "Signing In…";
    const fd = new FormData(e.target);
    try {
      const res = await AV.api("/api/auth/login/", {
        method: "POST",
        body: { username: String(fd.get("username") || "").trim(), password: fd.get("password") },
      });
      AV.state.user = res.user;
      AV.applyTheme(res.user.theme || AV.state.theme);
      AV.toast(`Welcome back, ${res.user.display_name}!`, "ok");
      AV.navigate("/dashboard");
    } catch (err) {
      errEl.textContent = err.message;
      errEl.style.display = "block";
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Sign In";
    }
  });
};

/* 3. REGISTRATION PAGE */
AV.pages.register = async function (el) {
  let mediums = [];
  try { mediums = await AV.ensureMediums(); } catch (_) {}

  el.innerHTML = `
    <div class="auth-layout">
      <div class="auth-art-panel">
        <div class="flex items-center gap-2" style="cursor:pointer;" onclick="AV.navigate('/')">
          <div class="brand-monogram" style="background:#f4f2ec;color:#111;">A</div>
          <div class="brand-text"><strong>ARTVERSE</strong><span style="color:#9e9b95;">The Ultimate Art Academy</span></div>
        </div>
        <div>
          <div class="plate-frame" style="margin-bottom:24px;border-color:#333;"><img src="/plates/loomis_head.svg?v=3" alt="Loomis plate"/></div>
          <h2 style="color:#f4f2ec;font-size:28px;">Start from zero. Grow to mastery.</h2>
          <p style="color:#a8a59e;margin-top:10px;">Your new account begins honestly at Level 1 with 0% progress, automatically anchored to Complete Art Fundamentals plus any mediums you select.</p>
        </div>
        <div class="tiny" style="color:#777;">Multiple mediums can be studied simultaneously.</div>
      </div>
      <div class="auth-form-panel">
        <div class="auth-box">
          <div class="eyebrow">Student Enrollment</div>
          <h1 class="mt-1">Create your Academy account</h1>
          <p class="muted small mt-1">Already enrolled? <a href="#" onclick="AV.navigate('/login');return false;" style="text-decoration:underline;">Sign in</a></p>
          <form id="register-form" class="flex-col gap-3 mt-3">
            <div class="grid grid-2">
              <div class="field"><label>Full Name</label><input class="input" name="display_name" required placeholder="Alex Rivera" /></div>
              <div class="field"><label>Username</label><input class="input" name="username" required placeholder="alexrivera" /></div>
            </div>
            <div class="field"><label>Email</label><input class="input" type="email" name="email" required placeholder="alex@example.com" /></div>
            <div class="field"><label>Password (min 6 chars)</label><input class="input" type="password" name="password" required minlength="6" /></div>
            <div class="field">
              <label>Starting Mediums (optional)</label>
              <div style="display:flex;flex-wrap:wrap;gap:6px;max-height:110px;overflow-y:auto;padding:8px;border:1px solid var(--border);border-radius:6px;">
                ${mediums.slice(0, 18).map((m) => `
                  <label class="pill" style="display:inline-flex;align-items:center;gap:5px;font-size:11.5px;padding:4px 9px;">
                    <input type="checkbox" name="med" value="${m.id}" /> ${AV.esc(m.name)}
                  </label>`).join("")}
              </div>
            </div>
            <div id="reg-err" class="small" style="color:var(--danger);display:none;"></div>
            <button class="btn btn-primary btn-lg" type="submit">Enroll &amp; Enter Studio</button>
          </form>
        </div>
      </div>
    </div>`;

  document.getElementById("register-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const errEl = document.getElementById("reg-err");
    errEl.style.display = "none";
    const fd = new FormData(e.target);
    const medIds = Array.from(e.target.querySelectorAll('input[name="med"]:checked')).map((x) => Number(x.value));
    try {
      const res = await AV.api("/api/auth/register/", {
        method: "POST",
        body: {
          display_name: fd.get("display_name"),
          username: fd.get("username"),
          email: fd.get("email"),
          password: fd.get("password"),
          selected_medium_ids: medIds,
        },
      });
      AV.state.user = res.user;
      AV.toast("Welcome to ARTVERSE Academy!", "ok");
      AV.navigate("/dashboard");
    } catch (err) {
      errEl.textContent = err.message;
      errEl.style.display = "block";
    }
  });
};

/* 4. STUDENT DASHBOARD (All 11 required sections!) */
AV.pages.dashboard = async function (el) {
  const data = await AV.api("/api/dashboard/");
  const p = data.progress;
  const recs = data.recommendations;
  const ch = data.daily_challenge;
  const wg = data.weekly_goals;
  const nextLesson = (recs.next_lessons || [])[0];

  el.innerHTML = `
    <!-- 1. Welcome section -->
    <div class="card card-dark flex justify-between items-center wrap gap-4 mb-3">
      <div>
        <div class="eyebrow" style="color:inherit;opacity:0.65;">${AV.esc(p.current_level)}</div>
        <h1 class="mt-1">Welcome, ${AV.esc(data.user.display_name)}</h1>
        <p class="muted mt-1" style="max-width:520px;">All progress percentages below are calculated strictly from your real lessons, practice logs, and saved artworks.</p>
        <div class="flex gap-2 wrap mt-3">
          ${nextLesson ? `<button class="btn" style="background:var(--accent-fg);color:var(--accent);border-color:transparent;" onclick="AV.navigate('/lesson/${nextLesson.lesson_id}')">Continue: ${AV.esc(nextLesson.lesson_title)}</button>` : ""}
          <button class="btn" style="background:transparent;color:inherit;border-color:rgba(128,128,128,0.5);" onclick="AV.navigate('/studio')">Open Practice Studio</button>
        </div>
      </div>
      <div style="color:inherit;">${AV.charts.progressRing(p.overall_progress_pct, 122, 9, "OVERALL")}</div>
    </div>

    <!-- 2. Overall progress KPIs -->
    <div class="grid grid-4 mb-3">
      <div class="card"><div class="eyebrow">Lessons Completed</div><div class="kpi-value mt-1">${p.lessons_completed}</div><div class="tiny muted mt-1">${p.lessons_pending} pending across academy</div></div>
      <div class="card"><div class="eyebrow">Practice Hours</div><div class="kpi-value mt-1">${p.total_practice_hours}h</div><div class="tiny muted mt-1">${p.today_practice_minutes} min logged today</div></div>
      <div class="card"><div class="eyebrow">Artworks Created</div><div class="kpi-value mt-1">${p.total_artworks}</div><div class="tiny muted mt-1">${p.courses_completed} of ${p.total_courses} courses finished</div></div>
      <div class="card"><div class="eyebrow">Daily Streak</div><div class="kpi-value mt-1">${p.streak_current}d</div><div class="tiny muted mt-1">Longest streak: ${p.streak_longest} days</div></div>
    </div>

    <div class="grid grid-2 mb-3">
      <!-- 3. Continue learning / Personalized Path -->
      <div class="card">
        <div class="flex justify-between items-center mb-2">
          <div><div class="eyebrow">Adaptive Path</div><h3>Continue Learning</h3></div>
          <button class="btn btn-sm" onclick="AV.navigate('/categories')">Browse Courses</button>
        </div>
        ${(recs.next_lessons || []).length ? recs.next_lessons.map((l) => `
          <div class="flex items-center justify-between gap-2" style="padding:10px 0;border-bottom:1px solid var(--border);">
            <div style="min-width:0;">
              <div style="font-weight:600;font-size:13.5px;">${AV.esc(l.lesson_title)}</div>
              <div class="tiny muted">${AV.esc(l.course_title)} · ${l.estimated_minutes} min · ${AV.esc(l.reason)}</div>
            </div>
            <button class="btn btn-sm btn-primary" onclick="AV.navigate('/lesson/${l.lesson_id}')">Open</button>
          </div>`).join("") : `<div class="empty-state">Enroll in a course to build your path.</div>`}
      </div>

      <!-- 5 & 6. Today's Practice + Daily Challenge -->
      <div class="flex-col gap-3">
        <div class="card">
          <div class="eyebrow">Today's Practice &amp; 9. Weekly Goals</div>
          <div class="mt-2">
            <div class="flex justify-between small"><span>Daily goal</span><strong>${wg.today_minutes} / ${wg.daily_goal_minutes} min</strong></div>
            <div class="progress-track mt-1"><div class="progress-fill" style="width:${Math.min(100, (wg.today_minutes / Math.max(1, wg.daily_goal_minutes)) * 100)}%"></div></div>
          </div>
          <div class="mt-2">
            <div class="flex justify-between small"><span>Weekly hours</span><strong>${wg.completed_hours} / ${wg.target_hours} hrs</strong></div>
            <div class="progress-track mt-1"><div class="progress-fill" style="width:${Math.min(100, (wg.completed_hours / Math.max(0.1, wg.target_hours)) * 100)}%"></div></div>
          </div>
          <div class="mt-2">
            <div class="flex justify-between small"><span>Weekly artworks</span><strong>${wg.completed_artworks} / ${wg.target_artworks} works</strong></div>
            <div class="progress-track mt-1"><div class="progress-fill" style="width:${Math.min(100, (wg.completed_artworks / Math.max(1, wg.target_artworks)) * 100)}%"></div></div>
          </div>
        </div>

        ${ch ? `
          <div class="card">
            <div class="flex justify-between items-center">
              <div class="eyebrow">6. Daily Challenge</div>
              <span class="badge ${ch.completed_today ? "badge-ok" : "badge-outline"}">${ch.completed_today ? "Completed" : `${ch.estimated_minutes} min`}</span>
            </div>
            <h3 class="mt-1">${AV.esc(ch.title)}</h3>
            <p class="small muted mt-1">${AV.esc(ch.description)}</p>
            <div class="flex gap-2 mt-2">
              <button class="btn btn-sm btn-primary" onclick="AV.navigate('/challenges')">Start Challenge</button>
              <span class="tiny muted" style="align-self:center;">Target: ${AV.esc(ch.target_skill)}</span>
            </div>
          </div>` : ""}
      </div>
    </div>

    <!-- 4. My Courses -->
    <div class="card mb-3">
      <div class="flex justify-between items-center mb-2">
        <div><div class="eyebrow">Enrolled Curricula</div><h3>My Courses</h3></div>
        <button class="btn btn-sm" onclick="AV.navigate('/mediums')">Add Mediums</button>
      </div>
      ${p.course_progress.length ? `
        <div class="grid grid-3">
          ${p.course_progress.map((c) => `
            <div class="card card-hover" style="padding:14px;" onclick="AV.navigate('/course/${AV.esc(c.slug)}')">
              <div class="flex justify-between tiny muted"><span>${AV.esc(c.course_type)}</span><strong>${c.progress_pct}%</strong></div>
              <div style="font-weight:600;margin:4px 0 8px;">${AV.esc(c.title)}</div>
              <div class="progress-track"><div class="progress-fill" style="width:${c.progress_pct}%"></div></div>
              <div class="tiny muted mt-1">${c.completed_lessons} / ${c.total_lessons} lessons</div>
            </div>`).join("")}
        </div>` : `<div class="empty-state">No courses enrolled yet. <button class="btn btn-sm btn-primary mt-2" onclick="AV.navigate('/categories')">Browse Courses</button></div>`}
    </div>

    <div class="grid grid-2 mb-3">
      <!-- 7. Recent Artworks -->
      <div class="card">
        <div class="flex justify-between items-center mb-2">
          <div><div class="eyebrow">Portfolio</div><h3>Recent Artworks</h3></div>
          <button class="btn btn-sm" onclick="AV.navigate('/portfolio')">Full Gallery</button>
        </div>
        ${data.recent_artworks.length ? `
          <div class="grid grid-3" style="gap:10px;">
            ${data.recent_artworks.map((a) => `
              <div style="cursor:pointer;" onclick="AV.navigate('/portfolio')">
                <div class="artwork-thumb"><img src="${AV.esc(a.image_url)}" alt="${AV.esc(a.title)}"/></div>
                <div class="tiny" style="font-weight:600;margin-top:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${AV.esc(a.title)}</div>
                <div class="tiny muted">${AV.esc(a.medium_name)}</div>
              </div>`).join("")}
          </div>` : `<div class="empty-state">No artworks saved yet. <button class="btn btn-sm btn-primary mt-2" onclick="AV.navigate('/studio')">Create in Studio</button></div>`}
      </div>

      <!-- 8. Skill Improvement -->
      <div class="card">
        <div class="flex justify-between items-center mb-2">
          <div><div class="eyebrow">Self &amp; Quiz Assessments</div><h3>Skill Improvement</h3></div>
          <button class="btn btn-sm" onclick="AV.navigate('/skills')">Assess Skills</button>
        </div>
        ${AV.charts.radarChart(data.skills, 290)}
      </div>
    </div>

    <div class="grid grid-2">
      <!-- 10. Achievements -->
      <div class="card">
        <div class="flex justify-between items-center mb-2">
          <div><div class="eyebrow">Milestones</div><h3>Achievements (${data.achievements_unlocked}/${data.achievements_total})</h3></div>
        </div>
        <div class="grid grid-2" style="gap:8px;">
          ${data.achievements.slice(0, 6).map((a) => `
            <div style="padding:10px;border:1px solid ${a.unlocked ? "var(--border-strong)" : "var(--border)"};border-radius:6px;opacity:${a.unlocked ? 1 : 0.52};">
              <div class="flex justify-between items-center"><strong class="small">${AV.esc(a.title)}</strong>${a.unlocked ? `<span class="badge badge-ok">Earned</span>` : `<span class="badge">${AV.esc(a.criteria_label)}</span>`}</div>
              <div class="tiny muted mt-1">${AV.esc(a.description)}</div>
            </div>`).join("")}
        </div>
      </div>

      <!-- 11. Monthly Report Snapshot -->
      <div class="card flex-col justify-between">
        <div>
          <div class="eyebrow">Monthly Progress Report</div>
          <h3 class="mt-1">${AV.esc(data.current_month.label)}</h3>
          <div class="grid grid-3 mt-3">
            <div><div class="kpi-value" style="font-size:24px;">${data.current_month.lessons_completed}</div><div class="tiny muted">LESSONS</div></div>
            <div><div class="kpi-value" style="font-size:24px;">${data.current_month.practice_hours}h</div><div class="tiny muted">HOURS</div></div>
            <div><div class="kpi-value" style="font-size:24px;">${data.current_month.artworks_created}</div><div class="tiny muted">ARTWORKS</div></div>
          </div>
          <p class="small muted mt-3">Download a formatted black-and-white PDF report summarizing your progress, weak areas, and next month's studio targets.</p>
        </div>
        <div class="flex gap-2 mt-3">
          <button class="btn btn-primary" onclick="AV.navigate('/reports')">View Report</button>
          <a class="btn" href="/api/reports/monthly/pdf/?year=${data.current_month.year}&month=${data.current_month.month}">Download PDF</a>
        </div>
      </div>
    </div>
  `;
};

/* 5. ART MEDIUM LIBRARY (All 68+ expandable mediums) */
AV.pages.mediums = async function (el) {
  const [catsData, medData] = await Promise.all([AV.api("/api/categories/"), AV.api("/api/mediums/")]);
  const medCats = (catsData.categories || []).filter((c) => c.section === "mediums");
  let activeCat = "all";
  let query = "";

  const render = () => {
    const filtered = (medData.mediums || []).filter((m) => {
      const okCat = activeCat === "all" || m.category_slug === activeCat;
      const okQ = !query || m.name.toLowerCase().includes(query) || m.category_name.toLowerCase().includes(query);
      return okCat && okQ;
    });

    document.getElementById("med-grid").innerHTML = filtered.map((m) => `
      <div class="card card-hover flex-col justify-between" onclick="AV.navigate('/course/${AV.esc(m.course_slug)}')">
        <div>
          <div class="plate-frame mb-2"><img src="/plates/${AV.esc(m.plate_key)}.svg?v=3" alt="${AV.esc(m.name)}"/></div>
          <div class="flex justify-between items-center gap-1">
            <span class="badge">${AV.esc(m.category_name)}</span>
            ${m.is_custom ? `<span class="badge badge-solid">Added</span>` : ""}
          </div>
          <h3 class="mt-2">${AV.esc(m.name)}</h3>
          <p class="small muted mt-1">${AV.esc(m.summary.slice(0, 110))}…</p>
        </div>
        <div class="mt-2">
          ${AV.state.user ? `
            <div class="flex justify-between tiny muted"><span>Your Progress</span><strong>${m.progress_pct}%</strong></div>
            <div class="progress-track mt-1 mb-2"><div class="progress-fill" style="width:${m.progress_pct}%"></div></div>` : ""}
          <div class="flex justify-between items-center">
            <span class="tiny muted">${m.course_lessons} lessons · 7 levels</span>
            ${AV.state.user ? `<button class="btn btn-sm ${m.is_selected ? "btn-primary" : ""}" onclick="event.stopPropagation();AV.toggleMediumInterest(${m.id}, this)">${m.is_selected ? "Following" : "+ Track"}</button>` : `<span class="small">Open →</span>`}
          </div>
        </div>
      </div>`).join("") || `<div class="empty-state" style="grid-column:1/-1;">No matching art mediums found.</div>`;
  };

  el.innerHTML = `
    <div class="page-header">
      <div>
        <div class="eyebrow">Expandable Academy Library</div>
        <h1>Art Medium Library (${medData.total})</h1>
        <p class="muted small mt-1">Drawing, Painting, Traditional &amp; Decorative, Digital Art, Sculpture, Printmaking, and more — each with a 7-level curriculum.</p>
      </div>
      <input class="input" id="med-search" placeholder="Search mediums (e.g. charcoal, oil, manga)..." style="max-width:300px;" />
    </div>
    <div class="pills mb-3" id="med-pills">
      <button class="pill active" data-cat="all">All Mediums (${medData.total})</button>
      ${medCats.map((c) => `<button class="pill" data-cat="${AV.esc(c.slug)}">${AV.esc(c.name)} (${c.medium_count})</button>`).join("")}
    </div>
    <div class="grid grid-auto-lg" id="med-grid"></div>
  `;

  document.getElementById("med-search").addEventListener("input", (e) => { query = e.target.value.trim().toLowerCase(); render(); });
  document.getElementById("med-pills").querySelectorAll(".pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      activeCat = btn.dataset.cat;
      document.getElementById("med-pills").querySelectorAll(".pill").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      render();
    });
  });
  render();
};

AV.toggleMediumInterest = async function (id, btn) {
  try {
    const res = await AV.api(`/api/mediums/${id}/toggle/`, { method: "POST" });
    btn.classList.toggle("btn-primary", res.is_selected);
    btn.textContent = res.is_selected ? "Following" : "+ Track";
    AV.toast(res.is_selected ? "Added to your personalized learning path." : "Removed from focus list.");
  } catch (err) {
    AV.toast(err.message, "error");
  }
};

/* 6. COURSE CATEGORIES (Fundamentals, Portrait Academy, 22 Specialized, All Medium Courses) */
AV.pages.categories = async function (el, params = {}) {
  const res = await AV.api("/api/courses/");
  let activeType = params.type || "all";
  let q = "";

  const render = () => {
    const list = (res.courses || []).filter((c) => {
      const okT = activeType === "all" || c.course_type === activeType;
      const okQ = !q || c.title.toLowerCase().includes(q) || c.description.toLowerCase().includes(q);
      return okT && okQ;
    });
    document.getElementById("courses-grid").innerHTML = list.map((c) => `
      <div class="card card-hover flex-col justify-between" onclick="AV.navigate('/course/${AV.esc(c.slug)}')">
        <div>
          <div class="plate-frame mb-2"><img src="/plates/${AV.esc(c.plate_key)}.svg?v=3" alt="${AV.esc(c.title)}"/></div>
          <div class="flex justify-between items-center gap-1">
            <span class="badge">${AV.esc(c.category_name)}</span>
            ${c.enrolled ? `<span class="badge badge-ok">Enrolled</span>` : ""}
          </div>
          <h3 class="mt-2">${AV.esc(c.title)}</h3>
          <p class="small muted mt-1">${AV.esc(c.description.slice(0, 110))}</p>
        </div>
        <div class="mt-2">
          ${AV.state.user ? `<div class="progress-track mb-1"><div class="progress-fill" style="width:${c.progress_pct}%"></div></div>` : ""}
          <div class="flex justify-between tiny muted">
            <span>${c.lesson_count} lessons · ${c.level_count} levels · ~${c.estimated_hours}h</span>
            <strong>${c.progress_pct}%</strong>
          </div>
        </div>
      </div>`).join("") || `<div class="empty-state" style="grid-column:1/-1;">No courses match this filter.</div>`;
  };

  el.innerHTML = `
    <div class="page-header">
      <div>
        <div class="eyebrow">University Catalog</div>
        <h1>Course Categories (${res.total})</h1>
        <p class="muted small mt-1">Art Fundamentals, Portrait Master Academy, 22 Specialized Mastery Tracks, and every Medium Course.</p>
      </div>
      <input class="input" id="course-search" placeholder="Search courses..." style="max-width:280px;" />
    </div>
    <div class="pills mb-3" id="course-type-pills">
      ${[
        ["all", `All (${res.total})`],
        ["foundation", "Art Fundamentals"],
        ["portrait", "Portrait Master Academy"],
        ["specialized", "Specialized Courses (22)"],
        ["medium", "Medium Courses"],
      ].map(([t, label]) => `<button class="pill ${activeType === t ? "active" : ""}" data-type="${t}">${label}</button>`).join("")}
    </div>
    <div class="grid grid-auto-lg" id="courses-grid"></div>
  `;

  document.getElementById("course-search").addEventListener("input", (e) => { q = e.target.value.trim().toLowerCase(); render(); });
  document.getElementById("course-type-pills").querySelectorAll(".pill").forEach((b) => {
    b.addEventListener("click", () => {
      activeType = b.dataset.type;
      document.getElementById("course-type-pills").querySelectorAll(".pill").forEach((x) => x.classList.remove("active"));
      b.classList.add("active");
      render();
    });
  });
  render();
};

/* 7. COURSE DETAILS (7 Progressive Levels + Sequential Unlock Map) */
AV.pages.courseDetail = async function (el, slug) {
  const { course } = await AV.api(`/api/courses/${encodeURIComponent(slug)}/`);
  const firstOpen = course.levels.flatMap((lv) => lv.modules.flatMap((m) => m.lessons)).find((l) => l.status !== "locked");

  el.innerHTML = `
    <button class="btn btn-sm btn-ghost mb-2" onclick="AV.navigate('/categories')">← Back to Catalog</button>
    <div class="card grid grid-2 gap-4 mb-3" style="align-items:center;">
      <div>
        <div class="eyebrow">${AV.esc(course.category_name)} · ${course.levels.length} Progressive Levels</div>
        <h1 class="mt-1">${AV.esc(course.title)}</h1>
        <p class="muted mt-2">${AV.esc(course.description)}</p>
        <div class="flex gap-3 mt-3 small">
          <span><strong>${course.total_lessons}</strong> lessons</span>
          <span><strong>~${course.estimated_hours}h</strong> estimated</span>
          <span><strong>${course.completed_lessons}</strong> completed (${course.progress_pct}%)</span>
        </div>
        <div class="progress-track mt-2"><div class="progress-fill" style="width:${course.progress_pct}%"></div></div>
        <div class="flex gap-2 wrap mt-3">
          ${AV.state.user
            ? `${!course.enrolled ? `<button class="btn btn-primary" id="enroll-btn">Enroll in Course</button>` : `<span class="badge badge-ok" style="padding:8px 12px;">Enrolled</span>`}
               ${firstOpen ? `<button class="btn ${course.enrolled ? "btn-primary" : ""}" onclick="AV.navigate('/lesson/${firstOpen.id}')">Start / Continue Lesson</button>` : ""}`
            : `<button class="btn btn-primary" onclick="AV.navigate('/register')">Sign Up to Study</button>`}
        </div>
      </div>
      <div class="plate-frame"><img src="/plates/${AV.esc(course.plate_key)}.svg?v=3" alt="${AV.esc(course.title)}"/></div>
    </div>

    ${(course.outcomes || []).length ? `
      <div class="card mb-3">
        <div class="eyebrow mb-2">Learning Outcomes</div>
        <div class="grid grid-3">${course.outcomes.map((o) => `<div class="small">✓ ${AV.esc(o)}</div>`).join("")}</div>
      </div>` : ""}

    <div class="flex-col gap-3">
      ${course.levels.map((lv) => `
        <div class="card">
          <div class="flex justify-between items-center wrap gap-2 pb-2" style="border-bottom:1px solid var(--border);padding-bottom:12px;">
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
                  return `
                    <div class="flex items-center justify-between gap-2" style="padding:10px 12px;border:1px solid var(--border);border-radius:6px;opacity:${locked ? 0.55 : 1};">
                      <div class="flex items-center gap-2" style="min-width:0;">
                        <span class="badge ${ls.status === "completed" ? "badge-ok" : locked ? "" : "badge-solid"}">${ls.status === "completed" ? "Done" : locked ? "Locked" : ls.global_order}</span>
                        <div>
                          <div style="font-weight:500;">${AV.esc(ls.title)} ${ls.is_project ? `<span class="badge badge-warn">Project</span>` : ""}</div>
                          <div class="tiny muted">${ls.estimated_minutes} min${ls.quiz_score !== null ? ` · Quiz ${Math.round(ls.quiz_score)}%` : ""}</div>
                        </div>
                      </div>
                      ${locked
                        ? `<span class="tiny muted">${AV.icon("lock")} Complete prior</span>`
                        : `<button class="btn btn-sm ${ls.status === "completed" ? "" : "btn-primary"}" onclick="AV.navigate('/lesson/${ls.id}')">${ls.status === "completed" ? "Revisit" : "Study"}</button>`}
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

/* 8. DETAILED LESSON VIEWER */
AV.pages.lesson = async function (el, lessonId) {
  let res;
  try {
    res = await AV.api(`/api/lessons/${lessonId}/`);
  } catch (err) {
    el.innerHTML = `<div class="card empty-state">
      <h3>Lesson Locked or Unavailable</h3>
      <p class="mt-2">${AV.esc(err.message)}</p>
      ${err.data && err.data.course_slug ? `<button class="btn btn-primary mt-3" onclick="AV.navigate('/course/${AV.esc(err.data.course_slug)}')">Back to Course</button>` : ""}
    </div>`;
    return;
  }
  const l = res.lesson;
  const doneSet = new Set(l.progress.completed_exercises || []);

  el.innerHTML = `
    <div class="flex justify-between items-center wrap gap-2 mb-3">
      <button class="btn btn-sm btn-ghost" onclick="AV.navigate('/course/${AV.esc(l.course_slug)}')">← ${AV.esc(l.course_title)}</button>
      <div class="flex gap-2 items-center">
        <span class="badge">Lesson ${l.global_order} of ${l.total_course_lessons}</span>
        <span class="badge ${l.status === "completed" ? "badge-ok" : "badge-solid"}">${l.status === "completed" ? "Completed" : "In Progress"}</span>
      </div>
    </div>

    <div class="lesson-layout">
      <div class="flex-col gap-3">
        <!-- Header & Visual Reference -->
        <div class="card">
          <div class="eyebrow">Level ${l.level_number} · ${AV.esc(l.module_title)} · ${l.estimated_minutes} min</div>
          <h1 class="mt-1">${AV.esc(l.title)}</h1>
          <div class="flex gap-1 wrap mt-2">
            ${(l.primary_skills || []).map((s) => `<span class="badge badge-outline">${AV.esc(s.label)}</span>`).join("")}
          </div>
          <div class="grid grid-2 gap-3 mt-3">
            <div>
              <div class="tiny muted mb-1" style="font-weight:600;text-transform:uppercase;">Visual Reference</div>
              <div class="plate-frame"><img src="${l.reference_image_url || `/plates/${AV.esc(l.reference_plate_key)}.svg?v=3`}" alt="Reference plate"/></div>
            </div>
            <div>
              <div class="tiny muted mb-1" style="font-weight:600;text-transform:uppercase;">Demonstration Visual</div>
              <div class="plate-frame"><img src="${l.demo_image_url || `/plates/${AV.esc(l.demo_plate_key)}.svg?v=3`}" alt="Demonstration plate"/></div>
            </div>
          </div>
          ${l.demo_video_url ? `<div class="mt-2"><a class="btn btn-sm" href="${AV.esc(l.demo_video_url)}" target="_blank" rel="noopener">Open Demonstration Video ↗</a></div>` : ""}
        </div>

        <!-- Technique Explanation -->
        <div class="card">
          <div class="eyebrow mb-2">Technique Explanation</div>
          <p>${AV.esc(l.technique_explanation)}</p>
        </div>

        <!-- Step-by-step -->
        <div class="card">
          <div class="eyebrow mb-2">Step-by-Step Instructions</div>
          ${(l.step_by_step || []).map((s) => `
            <div class="step-item">
              <div class="step-num">${s.step}</div>
              <div><strong>${AV.esc(s.title)}</strong><p class="small muted mt-1">${AV.esc(s.detail)}</p></div>
            </div>`).join("")}
        </div>

        <!-- Mistakes, Corrections & Pro Tips -->
        <div class="grid grid-2">
          <div class="card">
            <div class="eyebrow mb-2" style="color:var(--danger);">Common Mistakes</div>
            <ul style="margin:0;padding-left:18px;" class="small flex-col gap-1">
              ${(l.common_mistakes || []).map((m) => `<li>${AV.esc(m)}</li>`).join("")}
            </ul>
          </div>
          <div class="card">
            <div class="eyebrow mb-2" style="color:var(--ok);">How to Correct Them</div>
            <ul style="margin:0;padding-left:18px;" class="small flex-col gap-1">
              ${(l.how_to_correct || []).map((m) => `<li>${AV.esc(m)}</li>`).join("")}
            </ul>
          </div>
        </div>

        <div class="card">
          <div class="eyebrow mb-2">Professional Tips</div>
          <ul style="margin:0;padding-left:18px;" class="small flex-col gap-1">
            ${(l.professional_tips || []).map((t) => `<li>${AV.esc(t)}</li>`).join("")}
          </ul>
        </div>

        <!-- Practice Exercises -->
        <div class="card">
          <div class="eyebrow mb-2">Interactive Practice Exercises (Check off as you complete)</div>
          <div class="flex-col gap-2" id="exercise-list">
            ${(l.practice_exercises || []).map((ex, i) => `
              <label class="exercise-check ${doneSet.has(i) ? "done" : ""}" data-idx="${i}">
                <input type="checkbox" ${doneSet.has(i) ? "checked" : ""} />
                <span class="small">${AV.esc(ex)}</span>
              </label>`).join("")}
          </div>
        </div>

        <!-- Assessment Quiz -->
        <div class="card">
          <div class="flex justify-between items-center mb-2">
            <div><div class="eyebrow">Final Assessment</div><h3>Knowledge Check</h3></div>
            ${l.progress.quiz_score !== null ? `<span class="badge ${l.progress.quiz_passed ? "badge-ok" : "badge-warn"}">Best: ${Math.round(l.progress.quiz_score)}%</span>` : ""}
          </div>
          <form id="lesson-quiz-form" class="flex-col gap-3">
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
            <button class="btn btn-primary" type="submit">Submit Assessment</button>
          </form>
        </div>

        <!-- Complete & Unlock Next -->
        <div class="card card-dark flex justify-between items-center wrap gap-3">
          <div>
            <h3>Ready to unlock the next lesson?</h3>
            <p class="muted small mt-1">Marks this lesson complete, logs your practice minutes, updates medium progress, and unlocks sequential lessons.</p>
          </div>
          <div class="flex gap-2 wrap">
            <button class="btn" id="complete-lesson-btn" style="background:var(--accent-fg);color:var(--accent);border-color:transparent;">
              ${l.status === "completed" ? "Lesson Completed ✓" : "Complete & Unlock Next"}
            </button>
            ${l.next_lesson && l.status === "completed" ? `<button class="btn" style="background:transparent;color:inherit;border-color:rgba(128,128,128,0.6);" onclick="AV.navigate('/lesson/${l.next_lesson.id}')">Next Lesson →</button>` : ""}
          </div>
        </div>
      </div>

      <!-- Sticky Right Rail -->
      <div class="flex-col gap-3">
        <div class="card">
          <div class="eyebrow mb-2">Learning Objectives</div>
          <ul style="margin:0;padding-left:16px;" class="small flex-col gap-1">
            ${(l.learning_objectives || []).map((o) => `<li>${AV.esc(o)}</li>`).join("")}
          </ul>
        </div>
        <div class="card">
          <div class="eyebrow mb-2">Materials Required</div>
          <div class="flex gap-1 wrap">
            ${(l.materials_required || []).map((m) => `<span class="badge">${AV.esc(m)}</span>`).join("")}
          </div>
        </div>
        <div class="card">
          <div class="eyebrow mb-2">Homework Assignment</div>
          <strong class="small">${AV.esc((l.homework_assignment || {}).title || "Studio Study")}</strong>
          <p class="tiny muted mt-1">${AV.esc((l.homework_assignment || {}).brief || "")}</p>
          <form id="lesson-hw-form" class="flex-col gap-2 mt-2">
            <input class="input" type="file" name="image" accept="image/*" style="font-size:11.5px;padding:6px;" />
            <textarea class="textarea" name="notes" placeholder="Reflection notes for instructor..." style="min-height:60px;"></textarea>
            <button class="btn btn-sm btn-primary" type="submit">Submit Homework</button>
          </form>
          ${l.submissions.length ? `<div class="mt-2 tiny badge badge-ok">${l.submissions.length} submission(s) uploaded</div>` : ""}
        </div>
        <button class="btn" onclick="AV.navigate('/studio')">Open Practice Studio</button>
      </div>
    </div>
  `;

  // Exercise toggle
  document.getElementById("exercise-list").querySelectorAll(".exercise-check").forEach((lbl) => {
    const cb = lbl.querySelector("input");
    cb.addEventListener("change", async () => {
      lbl.classList.toggle("done", cb.checked);
      await AV.api(`/api/lessons/${l.id}/exercise/`, { method: "POST", body: { index: Number(lbl.dataset.idx) } });
    });
  });

  // Quiz submission
  document.getElementById("lesson-quiz-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const answers = {};
    (l.assessment_questions || []).forEach((_, qi) => {
      const checked = e.target.querySelector(`input[name="q_${qi}"]:checked`);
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
    AV.toast(`Assessment score: ${out.score}% (${out.correct}/${out.total})`, out.passed ? "ok" : "info");
  });

  // Homework submission
  document.getElementById("lesson-hw-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    try {
      const out = await AV.api(`/api/assignments/${l.id}/submit/`, { method: "POST", body: fd });
      AV.toast("Homework submitted for instructor review!", "ok");
      AV.showAchievements(out.new_achievements);
      AV.pages.lesson(el, l.id);
    } catch (err) {
      AV.toast(err.message, "error");
    }
  });

  // Complete lesson
  document.getElementById("complete-lesson-btn").addEventListener("click", async () => {
    try {
      const out = await AV.api(`/api/lessons/${l.id}/complete/`, { method: "POST", body: { minutes_spent: l.estimated_minutes } });
      AV.toast("Lesson completed! Progress updated.", "ok");
      AV.showAchievements(out.new_achievements);
      if (out.next_lesson) {
        AV.navigate(`/lesson/${out.next_lesson.id}`);
      } else {
        AV.pages.lesson(el, l.id);
      }
    } catch (err) {
      AV.toast(err.message, "error");
    }
  });
};
