// ============================================================
// common.js — code shared by every page
//   api()          -> talks to the Python backend (adds the login token)
//   session        -> save / read / clear the login token
//   renderNav()    -> top navigation bar + theme toggle
//   toast(), esc() -> small helpers
// ============================================================

// ---------- session (login token is kept in localStorage) ----------
const Session = {
  get token() { return localStorage.getItem("sb_token"); },
  get user() { try { return JSON.parse(localStorage.getItem("sb_user")); } catch { return null; } },
  save(token, user) {
    localStorage.setItem("sb_token", token);
    localStorage.setItem("sb_user", JSON.stringify(user));
  },
  setUser(user) { localStorage.setItem("sb_user", JSON.stringify(user)); },
  clear() { localStorage.removeItem("sb_token"); localStorage.removeItem("sb_user"); },
};

function logout() {
  Session.clear();
  location.href = "login.html";
}

// ---------- API helper ----------
async function api(path, { method = "GET", body, form, raw } = {}) {
  const headers = {};
  if (Session.token) headers["Authorization"] = "Bearer " + Session.token;
  let payload;
  if (form) payload = form;                       // file upload (FormData)
  else if (body !== undefined) {                   // JSON
    headers["Content-Type"] = "application/json";
    payload = JSON.stringify(body);
  }

  let res;
  try {
    res = await fetch(API_URL + path, { method, headers, body: payload });
  } catch (e) {
    throw new Error("Can't reach the server. If it's hosted on Render's free plan, wait ~40 seconds and try again.");
  }

  if (res.status === 401 && Session.token) {      // token expired -> back to login
    Session.clear();
    location.href = "login.html";
    throw new Error("Session expired");
  }
  if (raw) {
    if (!res.ok) throw new Error((await res.json().catch(() => ({}))).error || "Request failed");
    return res;
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || "Request failed (" + res.status + ")");
  return data;
}

// ---------- page guards ----------
function requireLogin({ admin = false } = {}) {
  const user = Session.user;
  if (!Session.token || !user) { location.href = "login.html"; return null; }
  if (admin && user.role !== "admin") { location.href = "dashboard.html"; return null; }
  return user;
}

// ---------- theme ----------
function currentTheme() { return localStorage.getItem("sb_theme") || "dark"; }
function applyTheme(t) {
  document.documentElement.dataset.theme = t;
  localStorage.setItem("sb_theme", t);
  document.querySelectorAll("[data-theme-icon]").forEach(el => el.textContent = t === "dark" ? "☀" : "☾");
}
function toggleTheme() { applyTheme(currentTheme() === "dark" ? "light" : "dark"); }

// ---------- navigation bar ----------
function renderNav(active) {
  const user = Session.user;
  const links = user ? [
    ["dashboard.html", "Dashboard"],
    ["jobs.html", "Jobs"],
    ["dream.html", "Dream Job"],
    ["tracker.html", "Skill Tracker"],
    ["help.html", "Help"],
    ...(user.role === "admin" ? [["admin.html", "Admin"]] : []),
  ] : [];

  const nav = document.createElement("header");
  nav.className = "nav";
  nav.innerHTML = `
    <div class="container">
      <a class="brand" href="${user ? "dashboard.html" : "index.html"}"><span class="dot"></span>SkillBridge</a>
      <nav class="nav-links">
        ${links.map(([href, label]) =>
          `<a href="${href}" class="${active === href ? "active" : ""}">${label}</a>`).join("")}
      </nav>
      <div class="nav-right">
        <button class="btn icon-btn btn-ghost" title="Dark / light mode" onclick="toggleTheme()" data-theme-icon></button>
        ${user
          ? `<button class="btn btn-sm" onclick="logout()">Log out</button>`
          : `<a class="btn btn-sm" href="login.html">Log in</a><a class="btn btn-sm btn-primary" href="signup.html">Sign up</a>`}
      </div>
    </div>`;
  document.body.prepend(nav);
  applyTheme(currentTheme());
  showAnnouncement();
}

async function showAnnouncement() {
  try {
    const s = await api("/public/settings");
    if (s.announcement) {
      const b = document.createElement("div");
      b.className = "banner";
      b.textContent = s.announcement;
      document.querySelector(".nav").after(b);
    }
  } catch { /* backend asleep — ignore */ }
}

// ---------- small helpers ----------
function toast(message, type = "") {
  let el = document.getElementById("toast");
  if (!el) { el = document.createElement("div"); el.id = "toast"; document.body.appendChild(el); }
  el.textContent = message;
  el.className = "show " + type;
  clearTimeout(el._t);
  el._t = setTimeout(() => el.className = "", 3200);
}

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, c =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function $(sel) { return document.querySelector(sel); }

function fmtDate(iso) {
  if (!iso) return "";
  return new Date(iso + "Z").toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" });
}

function matchClass(p) { return p >= 70 ? "high" : p >= 40 ? "mid" : "low"; }

function linksList(links) {
  return `<ul class="links">${links.map(l =>
    `<li><a href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.title)} ↗</a></li>`).join("")}</ul>`;
}

// A job card (used on Jobs, Dashboard and Dream Job pages)
function jobCard(j) {
  return `
  <div class="card job" data-job="${j.id}">
    <div class="job-top">
      <div>
        <h3>${esc(j.title)}</h3>
        <div class="job-meta">${esc(j.company)} · ${esc(j.location)} · ${esc(j.job_type)} · ${esc(j.salary)}</div>
      </div>
      <div class="match ${matchClass(j.match)}" title="Match with your skills">${j.match}%</div>
    </div>
    ${j.description ? `<div class="small muted">${esc(j.description)}</div>` : ""}
    <div class="tags">
      ${j.have.map(s => `<span class="tag have">✓ ${esc(s)}</span>`).join("")}
      ${j.missing.map(s => `<span class="tag miss">✕ ${esc(s)}</span>`).join("")}
    </div>
    <div class="row">
      <button class="btn btn-sm like-btn ${j.liked ? "liked" : ""}" onclick="toggleLike(${j.id}, this)">
        ${j.liked ? "♥ Liked" : "♡ Like"}
      </button>
    </div>
  </div>`;
}

async function toggleLike(jobId, btn) {
  const liked = btn.classList.contains("liked");
  btn.disabled = true;
  try {
    await api(`/jobs/${jobId}/like`, { method: liked ? "DELETE" : "POST" });
    btn.classList.toggle("liked", !liked);
    btn.innerHTML = liked ? "♡ Like" : "♥ Liked";
    toast(liked ? "Removed from liked jobs" : "Saved to liked jobs");
    if (typeof onLikeChanged === "function") onLikeChanged();
  } catch (e) { toast(e.message, "error"); }
  btn.disabled = false;
}

applyTheme(currentTheme());
