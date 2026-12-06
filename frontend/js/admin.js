// admin.js — admin panel (only reachable by role = admin; the backend checks again)
const me = requireLogin({ admin: true });
renderNav("admin.html");
if (me) $("#adminEmail").textContent = me.email;

let users = [], jobs = [], faqs = [];

// ---------------- tabs ----------------
const loaders = { overview: loadOverview, users: loadUsers, jobs: loadJobs, tickets: loadTickets,
                  faqs: loadFaqs, settings: loadSettings, developer: loadDeveloper };
document.querySelectorAll("#tabs button").forEach(btn => btn.addEventListener("click", () => {
  document.querySelectorAll("#tabs button").forEach(b => b.classList.toggle("active", b === btn));
  document.querySelectorAll("[data-panel]").forEach(p => p.classList.toggle("hidden", p.dataset.panel !== btn.dataset.tab));
  loaders[btn.dataset.tab]().catch(e => toast(e.message, "error"));
}));

function closeModals() { document.querySelectorAll(".modal-bg").forEach(m => m.classList.add("hidden")); }

// ---------------- overview ----------------
async function loadOverview() {
  const s = await api("/admin/stats");
  const cards = [["Users", s.users], ["Resumes uploaded", s.resumes], ["Jobs", s.jobs], ["Liked jobs", s.likes],
                 ["Dream jobs set", s.targets], ["Qualified users", s.qualified],
                 ["ATS resumes made", s.resumes_generated], ["Open tickets", s.open_tickets]];
  $("#statCards").innerHTML = cards.map(([l, v]) =>
    `<div class="card"><div class="muted small">${l}</div><div class="stat">${v}</div></div>`).join("");
  const max = Math.max(1, ...s.signups.map(d => d.n));
  $("#signupChart").innerHTML = s.signups.map(d =>
    `<div><span style="height:${(d.n / max) * 80}px"></span>${d.n}<br>${d.day.slice(5)}</div>`).join("");
  $("#topMissing").innerHTML = s.top_missing.length ? s.top_missing.map(r =>
    `<div class="row between list-item"><span>${esc(r.skill)}</span><span class="badge">${r.n} users</span></div>`).join("")
    : `<div class="empty">No data yet</div>`;
  $("#topLiked").innerHTML = s.top_liked.length ? s.top_liked.map(r =>
    `<div class="row between list-item"><span>${esc(r.title)} <span class="muted small">· ${esc(r.company)}</span></span>
     <span class="badge">${r.n} ♥</span></div>`).join("")
    : `<div class="empty">No data yet</div>`;
}

// ---------------- users ----------------
async function loadUsers() { users = (await api("/admin/users")).users; renderUsers(); }
function renderUsers() {
  const q = $("#userSearch").value.toLowerCase();
  $("#usersBody").innerHTML = users.filter(u => (u.name + u.email).toLowerCase().includes(q)).map(u => `
    <tr>
      <td><b>${esc(u.name)}</b>${u.is_blocked ? ' <span class="badge red">blocked</span>' : ""}
        ${u.qualified ? ' <span class="badge green">qualified</span>' : ""}<div class="small muted">${esc(u.email)}</div></td>
      <td><span class="badge ${u.role === "admin" ? "green" : ""}">${u.role}</span></td>
      <td>${u.skills.length}</td>
      <td>${u.liked}</td>
      <td>${u.learned}/${u.tracker}</td>
      <td class="small">${fmtDate(u.created_at)}</td>
      <td>${u.is_main_admin ? '<span class="small muted">main admin</span>' : `
        <div class="row">
          <button class="btn btn-sm" onclick="setRole(${u.id}, '${u.role === "admin" ? "user" : "admin"}')">${u.role === "admin" ? "Make user" : "Make admin"}</button>
          <button class="btn btn-sm" onclick="setBlocked(${u.id}, ${!u.is_blocked})">${u.is_blocked ? "Unblock" : "Block"}</button>
          <button class="btn btn-sm" onclick="sendReset(${u.id})">Reset pwd</button>
          <button class="btn btn-sm btn-danger" onclick="deleteUser(${u.id})">Delete</button>
        </div>`}</td>
    </tr>`).join("") || `<tr><td colspan="7" class="empty">No users</td></tr>`;
}
$("#userSearch").addEventListener("input", renderUsers);

async function setRole(id, role) {
  try { await api(`/admin/users/${id}`, { method: "PUT", body: { role } }); toast("Role updated"); loadUsers(); }
  catch (e) { toast(e.message, "error"); }
}
async function setBlocked(id, is_blocked) {
  try { await api(`/admin/users/${id}`, { method: "PUT", body: { is_blocked } }); toast(is_blocked ? "User blocked" : "User unblocked"); loadUsers(); }
  catch (e) { toast(e.message, "error"); }
}
async function deleteUser(id) {
  if (!confirm("Delete this user and ALL their data? This cannot be undone.")) return;
  try { await api(`/admin/users/${id}`, { method: "DELETE" }); toast("User deleted"); loadUsers(); }
  catch (e) { toast(e.message, "error"); }
}
async function sendReset(id) {
  try { const r = await api(`/admin/users/${id}/reset-link`, { method: "POST" }); toast(r.message); }
  catch (e) { toast(e.message, "error"); }
}

// ---------------- jobs ----------------
async function loadJobs() { jobs = (await api("/admin/jobs")).jobs; renderJobs(); }
function renderJobs() {
  const q = $("#jobSearch").value.toLowerCase();
  $("#jobsBody").innerHTML = jobs.filter(j => (j.title + j.company + j.skills).toLowerCase().includes(q)).map(j => `
    <tr>
      <td><b>${esc(j.title)}</b><div class="small muted">${esc(j.company)} · ${esc(j.salary)}</div></td>
      <td class="small">${esc(j.location)}<br>${esc(j.job_type)}</td>
      <td class="small">${esc(j.skills)}</td>
      <td>${j.likes}</td>
      <td><div class="row"><button class="btn btn-sm" onclick="openJob(${j.id})">Edit</button>
        <button class="btn btn-sm btn-danger" onclick="deleteJob(${j.id})">Delete</button></div></td>
    </tr>`).join("");
}
$("#jobSearch").addEventListener("input", renderJobs);

function openJob(id) {
  const f = $("#jobForm"), j = jobs.find(x => x.id === id) || {};
  f.reset();
  for (const k of ["id", "title", "company", "location", "job_type", "salary", "skills", "description"]) {
    if (j[k] !== undefined) f.elements[k].value = j[k];
  }
  $("#jobModalTitle").textContent = id ? "Edit job" : "Add job";
  $("#jobModal").classList.remove("hidden");
}
$("#jobForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const d = Object.fromEntries(new FormData(e.target).entries());
  try {
    await api(d.id ? `/admin/jobs/${d.id}` : "/admin/jobs", { method: d.id ? "PUT" : "POST", body: d });
    toast("Job saved"); closeModals(); loadJobs();
  } catch (err) { toast(err.message, "error"); }
});
async function deleteJob(id) {
  if (!confirm("Delete this job?")) return;
  try { await api(`/admin/jobs/${id}`, { method: "DELETE" }); toast("Job deleted"); loadJobs(); }
  catch (e) { toast(e.message, "error"); }
}

// ---------------- tickets ----------------
async function loadTickets() {
  const t = (await api("/admin/tickets")).tickets;
  $("#ticketsList").innerHTML = t.length ? t.map(x => `
    <div class="card" style="margin-bottom:12px">
      <div class="row between"><b>${esc(x.subject)}</b>
        <span class="badge ${x.status === "open" ? "amber" : "green"}">${x.status}</span></div>
      <div class="small muted">${esc(x.name)} · ${esc(x.email)} · ${fmtDate(x.created_at)}</div>
      <p style="margin:10px 0">${esc(x.message)}</p>
      <textarea id="reply-${x.id}" placeholder="Write a reply…" style="min-height:60px">${esc(x.admin_reply)}</textarea>
      <div class="row" style="margin-top:8px">
        <button class="btn btn-sm btn-primary" onclick="replyTicket(${x.id}, 'answered')">Send reply</button>
        <button class="btn btn-sm" onclick="replyTicket(${x.id}, 'closed')">Reply & close</button>
      </div>
    </div>`).join("") : `<div class="card empty">No tickets yet.</div>`;
}
async function replyTicket(id, status) {
  try { await api(`/admin/tickets/${id}`, { method: "PUT", body: { reply: $(`#reply-${id}`).value, status } });
        toast("Reply saved"); loadTickets(); }
  catch (e) { toast(e.message, "error"); }
}

// ---------------- bot answers (FAQs) ----------------
async function loadFaqs() {
  faqs = (await api("/admin/faqs")).faqs;
  $("#faqList").innerHTML = faqs.map(f => `
    <div class="card" style="margin-bottom:10px">
      <div class="row between"><b>${esc(f.question)}</b>
        <div class="row"><button class="btn btn-sm" onclick="openFaq(${f.id})">Edit</button>
        <button class="btn btn-sm btn-danger" onclick="deleteFaq(${f.id})">Delete</button></div></div>
      <p class="small" style="margin:6px 0">${esc(f.answer)}</p>
      <div class="small muted">Keywords: ${esc(f.keywords)}</div>
    </div>`).join("");
}
function openFaq(id) {
  const f = $("#faqForm"), q = faqs.find(x => x.id === id) || {};
  f.reset();
  for (const k of ["id", "question", "keywords", "answer"]) if (q[k] !== undefined) f.elements[k].value = q[k];
  $("#faqModal").classList.remove("hidden");
}
$("#faqForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const d = Object.fromEntries(new FormData(e.target).entries());
  try {
    await api(d.id ? `/admin/faqs/${d.id}` : "/admin/faqs", { method: d.id ? "PUT" : "POST", body: d });
    toast("Saved"); closeModals(); loadFaqs();
  } catch (err) { toast(err.message, "error"); }
});
async function deleteFaq(id) {
  if (!confirm("Delete this bot answer?")) return;
  try { await api(`/admin/faqs/${id}`, { method: "DELETE" }); loadFaqs(); }
  catch (e) { toast(e.message, "error"); }
}

// ---------------- settings ----------------
async function loadSettings() {
  const s = (await api("/admin/settings")).settings, f = $("#settingsForm");
  f.elements.maintenance_mode.checked = s.maintenance_mode === "1";
  f.elements.allow_signups.checked = s.allow_signups === "1";
  f.elements.announcement.value = s.announcement || "";
  f.elements.max_resume_mb.value = s.max_resume_mb || 5;
  f.elements.bot_name.value = s.bot_name || "SkillBot";
}
$("#settingsForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const f = e.target;
  try {
    await api("/admin/settings", { method: "PUT", body: {
      maintenance_mode: f.elements.maintenance_mode.checked ? "1" : "0",
      allow_signups: f.elements.allow_signups.checked ? "1" : "0",
      announcement: f.elements.announcement.value.trim(),
      max_resume_mb: f.elements.max_resume_mb.value,
      bot_name: f.elements.bot_name.value.trim() || "SkillBot" } });
    toast("Settings saved");
  } catch (err) { toast(err.message, "error"); }
});

// ---------------- developer ----------------
async function loadDeveloper() {
  const [s, a] = await Promise.all([api("/admin/system"), api("/admin/activity")]);
  const row = (k, v) => `<div class="row between list-item"><span class="muted">${k}</span><span class="mono">${esc(v)}</span></div>`;
  $("#sysInfo").innerHTML = row("Version", s.version) + row("Python", s.python) + row("Database", s.database) +
    row("Server time (UTC)", s.server_time) + row("Uptime", s.uptime) + row("Main admin", s.admin_email) +
    row("Frontend URL", s.frontend_url) + row("Backend URL", API_URL) + row("Skills / roles known", `${s.skills_known} / ${s.roles_known}`);
  const modes = { smtp: "Gmail SMTP (app password)", apps_script: "Gmail via Google Apps Script",
                  console: "Not configured — emails are only printed in the server log" };
  $("#mailInfo").textContent = "Mode: " + modes[s.email_mode];
  $("#tables").innerHTML = Object.entries(s.tables).map(([t, n]) => row(t, n)).join("");
  $("#routes").innerHTML = s.routes.map(r => `<div>${esc(r)}</div>`).join("");
  $("#activityBody").innerHTML = a.activity.map(x => `
    <tr><td class="small mono">${esc(x.created_at.replace("T", " "))}</td><td class="small">${esc(x.email || "-")}</td>
    <td><span class="badge">${esc(x.action)}</span></td><td class="small">${esc(x.details)}</td></tr>`).join("")
    || `<tr><td colspan="4" class="empty">Empty</td></tr>`;
}
$("#testMailForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  $("#mailResult").innerHTML = `<div class="muted small">Sending…</div>`;
  try {
    const r = await api("/admin/test-email", { method: "POST", body: { to: $("#testTo").value } });
    $("#mailResult").innerHTML = `<div class="alert ${r.sent ? "green" : "red"} small">${esc(r.message)}</div>`;
  } catch (err) { $("#mailResult").innerHTML = `<div class="alert red small">${esc(err.message)}</div>`; }
});
async function exportData() {
  try {
    const res = await api("/admin/export", { raw: true });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(await res.blob());
    a.download = "skillbridge_export.json";
    a.click();
  } catch (e) { toast(e.message, "error"); }
}
async function clearActivity() {
  if (!confirm("Clear the whole activity log?")) return;
  try { await api("/admin/activity", { method: "DELETE" }); loadDeveloper(); toast("Cleared"); }
  catch (e) { toast(e.message, "error"); }
}

loadOverview().catch(e => toast(e.message, "error"));
