// dashboard.js — profile, resume upload, skills, suggestions
requireLogin();
renderNav("dashboard.html");

let mySkills = [];

async function loadProfile() {
  const data = await api("/me");
  Session.setUser(data.user);
  mySkills = data.user.skills;
  $("#hello").textContent = `Hi, ${data.user.name.split(" ")[0]} 👋`;
  $("#sSkills").textContent = mySkills.length;
  $("#sLiked").textContent = data.counts.liked;
  $("#sTargets").textContent = data.counts.targets;
  $("#sToLearn").textContent = data.counts.to_learn;
  $("#qualifiedBtn").style.display = data.qualified ? "" : "none";
  if (data.resume) {
    $("#resumeBadge").textContent = "Uploaded";
    $("#resumeBadge").className = "badge green";
    $("#resumeInfo").innerHTML = `Last upload: <b>${esc(data.resume.file_name)}</b> on ${fmtDate(data.resume.uploaded_at)}.
      Upload again any time to update your skills.`;
  }
  renderSkills();
}

function renderSkills() {
  $("#skills").innerHTML = mySkills.length
    ? mySkills.map((s, i) => `<span class="tag have">${esc(s)}<button title="Remove" onclick="removeSkill(${i})">×</button></span>`).join("")
    : `<div class="empty" style="width:100%">No skills yet — upload your resume or add them manually.</div>`;
}

async function saveSkills(list) {
  const data = await api("/me", { method: "PUT", body: { skills: list } });
  mySkills = data.user.skills;
  Session.setUser(data.user);
  $("#sSkills").textContent = mySkills.length;
  renderSkills();
  loadSuggestions();
}

function removeSkill(index) {
  saveSkills(mySkills.filter((_, i) => i !== index)).catch(e => toast(e.message, "error"));
}

$("#addSkillForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const s = $("#newSkill").value.trim();
  if (!s) return;
  try { await saveSkills([...mySkills, s]); $("#newSkill").value = ""; toast("Skill added"); }
  catch (err) { toast(err.message, "error"); }
});

$("#uploadForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const file = $("#file").files[0];
  if (!file) return;
  const form = new FormData();
  form.append("resume", file);
  $("#uploadBtn").disabled = true;
  const isImage = /\.(png|jpe?g|webp|bmp|tiff?|gif|heic|heif)$/i.test(file.name);
  $("#uploadMsg").innerHTML = `<div class="muted small">Reading your resume…
    ${isImage ? "Photos are read with OCR (text recognition), so this can take up to a minute — please wait." : ""}</div>`;
  try {
    const data = await api("/resume", { method: "POST", form });
    $("#uploadMsg").innerHTML = `<div class="alert green">Found <b>${data.detected.length}</b> skills:
      ${data.detected.map(esc).join(", ") || "none"}.</div>`;
    $("#file").value = "";
    await loadProfile();
    loadUploads();
    loadSuggestions();
  } catch (err) {
    $("#uploadMsg").innerHTML = `<div class="alert red">${esc(err.message)}</div>`;
  }
  $("#uploadBtn").disabled = false;
});

// ---------- uploaded resumes (with delete) ----------
let resumes = [];
async function loadUploads() {
  resumes = (await api("/resumes")).resumes;
  if (!resumes.length) {
    $("#uploads").innerHTML = "";
    $("#resumeBadge").textContent = "Not uploaded";
    $("#resumeBadge").className = "badge";
    $("#resumeInfo").textContent = "Upload your resume and we'll detect your skills automatically.";
    return;
  }
  $("#uploads").innerHTML = `<div class="small muted" style="margin-bottom:4px">Your uploads</div>` +
    resumes.map((r, i) => `
      <div class="list-item row between">
        <div><b class="small">${esc(r.file_name)}</b>
          <div class="small muted">${fmtDate(r.uploaded_at)} · ${r.skills.length} skills found</div></div>
        <button class="btn btn-sm btn-danger" onclick="deleteResume(${i})">Delete</button>
      </div>`).join("");
}

async function deleteResume(index) {
  const r = resumes[index];
  if (!confirm(`Delete "${r.file_name}"?\n\nSkills found only in this file will also be removed from your profile ` +
               `(skills you marked as learned, or that are in another upload, are kept).`)) return;
  try {
    const res = await api(`/resumes/${r.id}`, { method: "DELETE" });
    toast(res.removed.length ? `Deleted. Removed ${res.removed.length} skill(s).` : "Resume deleted.");
    $("#uploadMsg").innerHTML = "";
    await Promise.all([loadProfile(), loadUploads(), loadSuggestions()]);
  } catch (e) { toast(e.message, "error"); }
}

async function loadSuggestions() {
  const [sug, liked] = await Promise.all([api("/suggestions"), api("/liked")]);

  $("#toLearn").className = "";
  $("#toLearn").innerHTML = sug.skills_to_learn.length
    ? sug.skills_to_learn.map(s => `
        <div class="list-item">
          <div class="row between"><b>${esc(s.skill)}</b>
            <span class="badge">needed in ${s.count} of ${s.of} liked jobs</span></div>
          ${linksList(s.links.slice(0, 2))}
        </div>`).join("")
    : liked.jobs.length
      ? `<div class="empty">🎉 You already have every skill your liked jobs need.</div>`
      : `<div class="empty">Like some jobs and we'll tell you which skills to learn.</div>`;

  $("#liked").className = "";
  $("#liked").innerHTML = liked.jobs.length
    ? liked.jobs.map(j => `
        <div class="list-item row between">
          <div><b>${esc(j.title)}</b><div class="job-meta">${esc(j.company)} · ${esc(j.location)}</div></div>
          <div class="row"><span class="badge ${j.match >= 70 ? "green" : j.match >= 40 ? "amber" : "red"}">${j.match}%</span>
            <button class="btn btn-sm liked like-btn" onclick="toggleLike(${j.id}, this)">♥</button></div>
        </div>`).join("")
    : `<div class="empty">No liked jobs yet.</div>`;

  $("#recommended").innerHTML = sug.recommended.map(j => jobCard({ ...j, liked: false })).join("");
}

// Called by common.js after a like / unlike
function onLikeChanged() { loadSuggestions(); loadProfile(); }

api("/roles").then(r => {
  $("#skillList").innerHTML = r.skills.map(s => `<option value="${esc(s)}">`).join("");
}).catch(() => {});

loadProfile().catch(e => toast(e.message, "error"));
loadUploads().catch(e => toast(e.message, "error"));
loadSuggestions().catch(e => toast(e.message, "error"));
