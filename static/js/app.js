/* =====================================================================
   ARTVERSE SPA Router, Responsive Sidebar Shell & App Bootstrap
   Wires all 22 application pages to real Django REST endpoints.
   ===================================================================== */

window.AV = window.AV || {};

const NAV_GROUPS = [
  {
    label: "Academy",
    items: [
      { path: "/dashboard", label: "Dashboard", icon: "home", auth: true },
      { path: "/mediums", label: "Art Medium Library", icon: "palette" },
      { path: "/categories", label: "Course Categories", icon: "grid" },
      { path: "/course/complete-art-fundamentals", label: "Art Fundamentals", icon: "book" },
      { path: "/course/portrait-master-academy", label: "Portrait Academy", icon: "user" },
    ],
  },
  {
    label: "Practice & Create",
    items: [
      { path: "/studio", label: "Practice Studio", icon: "brush", auth: true },
      { path: "/assignments", label: "Assignments", icon: "check", auth: true },
      { path: "/challenges", label: "Daily Challenges", icon: "flame", auth: true },
      { path: "/portfolio", label: "Artwork Portfolio", icon: "image", auth: true },
      { path: "/compare", label: "Artwork Comparison", icon: "compare", auth: true },
    ],
  },
  {
    label: "Growth & Records",
    items: [
      { path: "/progress", label: "Progress Dashboard", icon: "chart", auth: true },
      { path: "/skills", label: "Skill Assessment", icon: "target", auth: true },
      { path: "/journal", label: "Art Journal", icon: "journal", auth: true },
      { path: "/reports", label: "Monthly Reports", icon: "pdf", auth: true },
    ],
  },
  {
    label: "Knowledge",
    items: [
      { path: "/materials", label: "Materials Guide", icon: "tools" },
      { path: "/history", label: "Art History", icon: "landmark" },
    ],
  },
  {
    label: "Account",
    items: [
      { path: "/profile", label: "Profile", icon: "user", auth: true },
      { path: "/settings", label: "Settings", icon: "settings", auth: true },
      { path: "/admin", label: "Admin Dashboard", icon: "shield", admin: true },
    ],
  },
];

function matchRoute(pathname) {
  const p = pathname.replace(/\/+$/, "") || "/";
  if (p === "/") return { view: "landing", shell: false, title: "Welcome" };
  if (p === "/login") return { view: "login", shell: false, title: "Sign In" };
  if (p === "/register") return { view: "register", shell: false, title: "Enroll" };
  if (p === "/dashboard") return { view: "dashboard", shell: true, auth: true, title: "Student Dashboard" };
  if (p === "/mediums") return { view: "mediums", shell: true, title: "Art Medium Library" };
  if (p === "/categories") return { view: "categories", shell: true, title: "Course Categories" };
  if (p.startsWith("/course/")) return { view: "courseDetail", shell: true, param: decodeURIComponent(p.slice(8)), title: "Course Details" };
  if (p.startsWith("/lesson/")) return { view: "lesson", shell: true, auth: true, param: Number(p.slice(8)), title: "Lesson Viewer" };
  if (p === "/studio") return { view: "studio", shell: true, auth: true, title: "Practice Studio" };
  if (p === "/assignments") return { view: "assignments", shell: true, auth: true, title: "Assignments" };
  if (p === "/challenges") return { view: "challenges", shell: true, auth: true, title: "Daily Challenges" };
  if (p === "/portfolio") return { view: "portfolio", shell: true, auth: true, title: "Artwork Portfolio" };
  if (p === "/compare") return { view: "compare", shell: true, auth: true, title: "Artwork Comparison" };
  if (p === "/progress") return { view: "progress", shell: true, auth: true, title: "Progress Dashboard" };
  if (p === "/skills") return { view: "skills", shell: true, auth: true, title: "Skill Assessment" };
  if (p === "/journal") return { view: "journal", shell: true, auth: true, title: "Art Journal" };
  if (p === "/materials") return { view: "materials", shell: true, title: "Materials & Tools" };
  if (p === "/history") return { view: "history", shell: true, title: "Art History" };
  if (p === "/reports") return { view: "reports", shell: true, auth: true, title: "Monthly Reports" };
  if (p === "/profile") return { view: "profile", shell: true, auth: true, title: "Profile" };
  if (p === "/settings") return { view: "settings", shell: true, auth: true, title: "Settings" };
  if (p === "/admin") return { view: "admin", shell: true, auth: true, title: "Admin Dashboard" };
  return { view: "landing", shell: false, title: "Welcome" };
}

AV.renderShell = function (activePath, title) {
  const user = AV.state.user;
  const isAdmin = user && user.role === "admin";
  return `
    <div class="sidebar-backdrop" id="sidebar-backdrop"></div>
    <div class="app-shell">
      <aside class="sidebar" id="app-sidebar">
        <div class="sidebar-brand" onclick="AV.navigate('${user ? "/dashboard" : "/"}')">
          <div class="brand-monogram">A</div>
          <div class="brand-text"><strong>ARTVERSE</strong><span>Art Academy</span></div>
        </div>
        <nav class="sidebar-nav">
          ${NAV_GROUPS.map((g) => {
            const visible = g.items.filter((it) => (!it.admin || isAdmin));
            if (!visible.length) return "";
            return `<div class="nav-group-label">${AV.esc(g.label)}</div>
              ${visible.map((it) => `
                <button class="nav-link ${activePath === it.path ? "active" : ""}" onclick="AV.navigate('${it.path}')">
                  ${AV.icon(it.icon)} <span>${AV.esc(it.label)}</span>
                </button>`).join("")}`;
          }).join("")}
        </nav>
        <div class="sidebar-footer">
          ${user ? `
            <div class="user-chip" onclick="AV.navigate('/profile')">
              <div class="avatar-circle">${user.avatar_url ? `<img src="${AV.esc(user.avatar_url)}"/>` : AV.esc((user.display_name || "A")[0].toUpperCase())}</div>
              <div style="min-width:0;flex:1;">
                <div class="small" style="font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${AV.esc(user.display_name)}</div>
                <div class="tiny muted">${AV.esc(user.role === "admin" ? "Director / Admin" : "Student")}</div>
              </div>
            </div>
            <button class="btn btn-sm" id="logout-btn" style="width:100%;">${AV.icon("logout")} Sign Out</button>`
          : `<button class="btn btn-sm btn-primary" style="width:100%;" onclick="AV.navigate('/login')">Sign In</button>`}
        </div>
      </aside>
      <div class="main-area">
        <header class="topbar">
          <div class="topbar-left">
            <button class="btn btn-icon btn-ghost mobile-menu-btn" id="mobile-menu-btn" aria-label="Menu">${AV.icon("menu")}</button>
            <div class="topbar-title">${AV.esc(title)}</div>
          </div>
          <div class="topbar-right">
            <button class="btn btn-icon btn-ghost" id="theme-toggle-btn" onclick="AV.toggleTheme()" title="Toggle Light / Dark Theme">${AV.icon(AV.state.theme === "dark" ? "sun" : "moon")}</button>
            ${user ? `<button class="btn btn-sm btn-primary" onclick="AV.navigate('/studio')">${AV.icon("brush")} Studio</button>` : `<button class="btn btn-sm btn-primary" onclick="AV.navigate('/register')">Enroll Free</button>`}
          </div>
        </header>
        <main class="page-content" id="page-content"><div class="empty-state">Loading…</div></main>
      </div>
    </div>`;
};

AV.navigate = async function (path, push = true) {
  if (typeof AV.state.activeStudioCleanup === "function") {
    AV.state.activeStudioCleanup();
    AV.state.activeStudioCleanup = null;
  }
  if (AV.motion && typeof AV.motion.stop === "function") {
    AV.motion.stop();
  }
  const route = matchRoute(path);
  if (route.auth && !AV.state.user) {
    AV.toast("Please sign in to access this studio page.");
    return AV.navigate("/login", true);
  }
  if (push && window.location.pathname !== path) {
    window.history.pushState({}, "", path);
  }
  const app = document.getElementById("app");
  if (!route.shell) {
    app.innerHTML = `<div id="page-content"></div>`;
  } else {
    app.innerHTML = AV.renderShell(path, route.title);
    const sb = document.getElementById("app-sidebar");
    const bd = document.getElementById("sidebar-backdrop");
    const mb = document.getElementById("mobile-menu-btn");
    if (mb && sb && bd) {
      mb.addEventListener("click", () => { sb.classList.toggle("open"); bd.classList.toggle("open"); });
      bd.addEventListener("click", () => { sb.classList.remove("open"); bd.classList.remove("open"); });
    }
    const lb = document.getElementById("logout-btn");
    if (lb) {
      lb.addEventListener("click", async () => {
        await AV.api("/api/auth/logout/", { method: "POST" });
        AV.state.user = null;
        AV.toast("Signed out safely.");
        AV.navigate("/");
      });
    }
  }
  window.scrollTo(0, 0);
  const content = document.getElementById("page-content");
  try {
    await AV.pages[route.view](content, route.param);
  } catch (err) {
    content.innerHTML = `<div class="card empty-state"><h3>Unable to load page</h3><p class="mt-2">${AV.esc(err.message)}</p></div>`;
  }
};

window.addEventListener("popstate", () => AV.navigate(window.location.pathname, false));

document.addEventListener("DOMContentLoaded", async () => {
  AV.applyTheme(AV.state.theme);
  try {
    const me = await AV.api("/api/auth/me/");
    if (me.authenticated && me.user) {
      AV.state.user = me.user;
      AV.applyTheme(me.user.theme || AV.state.theme);
    }
  } catch (_) {}
  const initial = window.location.pathname || "/";
  AV.navigate(initial === "/" && AV.state.user ? "/dashboard" : initial, false);
});
