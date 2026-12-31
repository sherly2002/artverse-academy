/* =====================================================================
   ARTVERSE API Client, State Store, Escaping, Icons, Toasts & Modals
   ===================================================================== */

window.AV = window.AV || {};

AV.state = {
  user: null,
  theme: localStorage.getItem("artverse_theme") || "light",
  mediumsCache: null,
  categoriesCache: null,
  coursesCache: null,
  activeStudioCleanup: null,
};

AV.esc = function (str) {
  if (str === null || str === undefined) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
};

AV.getCookie = function (name) {
  const m = document.cookie.match(new RegExp("(^| )" + name + "=([^;]+)"));
  return m ? decodeURIComponent(m[2]) : "";
};

AV.api = async function (path, opts = {}) {
  const method = (opts.method || "GET").toUpperCase();
  const headers = Object.assign({}, opts.headers || {});
  if (method !== "GET" && method !== "HEAD") {
    let csrftoken = AV.getCookie("csrftoken") || AV.state.csrfToken || "";
    if (!csrftoken) {
      try {
        const me = await fetch("/api/auth/me/", { credentials: "same-origin" });
        const md = await me.json();
        if (md.csrf_token) {
          AV.state.csrfToken = md.csrf_token;
          csrftoken = md.csrf_token;
        }
      } catch (_) {}
    }
    if (csrftoken) headers["X-CSRFToken"] = csrftoken;
  }
  let body = opts.body;
  if (body && !(body instanceof FormData) && typeof body === "object") {
    headers["Content-Type"] = "application/json";
    body = JSON.stringify(body);
  }
  const resp = await fetch(path, {
    method,
    headers,
    body,
    credentials: "same-origin",
  });
  let data = {};
  const ct = resp.headers.get("content-type") || "";
  if (ct.includes("application/json")) {
    try {
      data = await resp.json();
      if (data.csrf_token) AV.state.csrfToken = data.csrf_token;
    } catch (_) {
      data = {};
    }
  }
  if (!resp.ok) {
    const err = new Error(data.error || `Request failed (${resp.status}). Please refresh and try again.`);
    err.status = resp.status;
    err.data = data;
    throw err;
  }
  return data;
};

AV.applyTheme = function (theme) {
  const t = theme === "dark" ? "dark" : "light";
  AV.state.theme = t;
  document.documentElement.setAttribute("data-theme", t);
  localStorage.setItem("artverse_theme", t);
};

AV.toggleTheme = async function () {
  const next = AV.state.theme === "dark" ? "light" : "dark";
  AV.applyTheme(next);
  if (AV.state.user) {
    AV.state.user.theme = next;
    try {
      await AV.api("/api/profile/", { method: "PATCH", body: { theme: next } });
    } catch (_) {}
  }
  const btn = document.getElementById("theme-toggle-btn");
  if (btn) btn.innerHTML = AV.icon(next === "dark" ? "sun" : "moon");
};

AV.toast = function (msg, type = "info") {
  const box = document.getElementById("toast-container");
  if (!box) return;
  const el = document.createElement("div");
  el.className = "toast" + (type === "error" ? " toast-error" : type === "ok" ? " toast-ok" : "");
  el.textContent = msg;
  box.appendChild(el);
  setTimeout(() => {
    el.style.opacity = "0";
    setTimeout(() => el.remove(), 220);
  }, 3600);
};

AV.showAchievements = function (list) {
  if (!Array.isArray(list) || !list.length) return;
  list.forEach((a) => AV.toast(`Achievement Unlocked: ${a.title}`, "ok"));
};

AV.openModal = function (html, opts = {}) {
  const root = document.getElementById("modal-root");
  root.innerHTML = `
    <div class="modal-backdrop" id="active-modal-backdrop">
      <div class="modal-dialog ${opts.large ? "modal-lg" : ""}" role="dialog" aria-modal="true">
        ${html}
      </div>
    </div>`;
  const bd = document.getElementById("active-modal-backdrop");
  bd.addEventListener("click", (e) => {
    if (e.target === bd) AV.closeModal();
  });
  return bd;
};

AV.closeModal = function () {
  const root = document.getElementById("modal-root");
  if (root) root.innerHTML = "";
};

AV.formatDate = function (iso) {
  if (!iso) return "";
  try {
    return new Date(iso.length === 10 ? iso + "T00:00:00" : iso).toLocaleDateString(undefined, {
      year: "numeric",
      month: "short",
      day: "numeric",
    });
  } catch (_) {
    return iso;
  }
};

AV.ensureMediums = async function () {
  if (!AV.state.mediumsCache) {
    const res = await AV.api("/api/mediums/");
    AV.state.mediumsCache = res.mediums || [];
  }
  return AV.state.mediumsCache;
};

AV.ensureCategories = async function () {
  if (!AV.state.categoriesCache) {
    const res = await AV.api("/api/categories/");
    AV.state.categoriesCache = res.categories || [];
  }
  return AV.state.categoriesCache;
};

AV.icon = function (name) {
  const paths = {
    home: '<path d="M3 10.5L12 3l9 7.5V21h-6v-6H9v6H3z"/>',
    palette: '<circle cx="12" cy="12" r="9"/><circle cx="9" cy="10" r="1.2"/><circle cx="14.5" cy="9" r="1.2"/><circle cx="15" cy="14" r="1.2"/>',
    grid: '<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/>',
    book: '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v18H6.5A2.5 2.5 0 0 1 4 18.5z"/><line x1="8" y1="7" x2="16" y2="7"/><line x1="8" y1="11" x2="16" y2="11"/>',
    brush: '<path d="M18.4 3.6a2 2 0 0 1 2.8 2.8L11 16.6 7 17.5l.9-4L18.4 3.6z"/><path d="M5 19c0-1.6 1.2-2.6 2.5-2.6"/>',
    check: '<polyline points="20 6 9 17 4 12"/>',
    flame: '<path d="M12 2c1 4 5 6 5 11a5 5 0 0 1-10 0c0-3 2-5 3-7 0 2 1 3 2 3 0-2 0-5 0-7z"/>',
    image: '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="8.5" cy="9.5" r="1.5"/><path d="M21 15l-5-5L5 20"/>',
    compare: '<rect x="3" y="4" width="8" height="16"/><rect x="13" y="4" width="8" height="16"/><line x1="12" y1="2" x2="12" y2="22"/>',
    chart: '<line x1="4" y1="20" x2="20" y2="20"/><rect x="6" y="11" width="3" height="9"/><rect x="11" y="7" width="3" height="13"/><rect x="16" y="4" width="3" height="16"/>',
    target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
    journal: '<path d="M5 3h14a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z"/><line x1="8" y1="8" x2="16" y2="8"/><line x1="8" y1="12" x2="16" y2="12"/><line x1="8" y1="16" x2="13" y2="16"/>',
    tools: '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L4 17v3h3l5.3-5.3a4 4 0 0 0 5.4-5.4l-2.3 2.3-2.5-2.5z"/>',
    landmark: '<path d="M3 10l9-6 9 6"/><line x1="5" y1="10" x2="5" y2="18"/><line x1="12" y1="10" x2="12" y2="18"/><line x1="19" y1="10" x2="19" y2="18"/><line x1="2" y1="20" x2="22" y2="20"/>',
    pdf: '<path d="M6 2h9l5 5v15H6z"/><polyline points="14 2 14 8 20 8"/><line x1="9" y1="13" x2="15" y2="13"/><line x1="9" y1="17" x2="15" y2="17"/>',
    user: '<circle cx="12" cy="8" r="4"/><path d="M4 20c1.8-4 14.2-4 16 0"/>',
    settings: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.6 1.6 0 0 0 .3 1.8l.1.1-2 3.4-.2-.1a1.6 1.6 0 0 0-1.9.3l-.1.1h-3.2l-.1-.1a1.6 1.6 0 0 0-1.9-.3l-.2.1-2-3.4.1-.1a1.6 1.6 0 0 0 .3-1.8v-2a1.6 1.6 0 0 0-.3-1.8l-.1-.1 2-3.4.2.1a1.6 1.6 0 0 0 1.9-.3l.1-.1h3.2l.1.1a1.6 1.6 0 0 0 1.9.3l.2-.1 2 3.4-.1.1a1.6 1.6 0 0 0-.3 1.8z"/>',
    shield: '<path d="M12 2l8 4v6c0 5-3.4 9.5-8 10-4.6-.5-8-5-8-10V6l8-4z"/>',
    sun: '<circle cx="12" cy="12" r="4"/><line x1="12" y1="2" x2="12" y2="5"/><line x1="12" y1="19" x2="12" y2="22"/><line x1="2" y1="12" x2="5" y2="12"/><line x1="19" y1="12" x2="22" y2="12"/>',
    moon: '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
    menu: '<line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/>',
    logout: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/>',
    award: '<circle cx="12" cy="9" r="6"/><path d="M8.5 14L7 22l5-3 5 3-1.5-8"/>',
    lock: '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    upload: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/>',
    sparkles: '<path d="M12 3l2.2 6.2L20.5 11l-6.3 2.2L12 19.5l-2.2-6.3L3.5 11l6.3-1.8z"/>',
    plus: '<line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>',
  };
  return `<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${paths[name] || paths.grid}</svg>`;
};
