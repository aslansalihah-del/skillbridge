// tracker.js — skill tracker + "you're qualified" + ATS resume (only after YES)
requireLogin();
renderNav("tracker.html");

const STATUS = { to_learn: "To learn", learning: "Learning", learned: "Learned ✓" };

async function load() {
  const d = await api("/tracker");

  // progress
  $("#progressBar").style.width = d.progress + "%";
  const learned = d.items.filter(i => i.status === "learned").length;
  $("#progressText").textContent = d.items.length ? `${learned} of ${d.items.length} learned (${d.progress}%)` : "";
  $("#targetsLine").innerHTML = d.targets.length
    ? "Dream jobs: " + d.targets.map(t => `<b>${esc(t.title)}</b>${t.qualified ? " ✅" : ""}`).join(", ")
    : `No dream job yet. <a href="dream.html">Add one →</a>`;

  // items
  $("#items").className = "";
  $("#items").innerHTML = d.items.length ? d.items.map(i => `
    <div class="list-item">
      <div class="row between">
        <div>
          <b>${esc(i.skill)}</b>
          <span class="badge ${i.status === "learned" ? "green" : i.status === "learning" ? "amber" : ""}">${STATUS[i.status]}</span>
          <div class="small muted">for ${esc(i.source)}</div>
        </div>
        <div class="row">
          <select onchange="setStatus(${i.id}, this.value)" style="width:auto">
            ${Object.entries(STATUS).map(([k, v]) => `<option value="${k}" ${k === i.status ? "selected" : ""}>${v}</option>`).join("")}
          </select>
          <button class="btn btn-sm btn-danger" title="Remove" onclick="removeItem(${i.id})">✕</button>
        </div>
      </div>
      ${i.status !== "learned" ? linksList(i.links.slice(0, 2)) : ""}
    </div>`).join("")
    : `<div class="empty">Nothing to track yet. Analyze a <a href="dream.html">Dream Job</a> and save it.</div>`;

  renderQualified(d);
}

function renderQualified(d) {
  const box = $("#qualifiedBox");
  if (!d.qualified) { box.innerHTML = ""; return; }
  const roles = d.targets.map(t => esc(t.title)).join(", ");

  if (d.resume_decision === null || d.resume_decision === undefined) {
    // Ask the user first — the resume is ONLY generated if they say yes
    box.innerHTML = `
      <div class="card" style="border-color:var(--green)">
        <h2>🎉 Congratulations — you're now qualified for ${roles}!</h2>
        <p class="muted">You've learned every skill needed. Would you like us to create an
           <b>interview / job-ready, ATS-friendly resume</b> for you?</p>
        <div class="row">
          <button class="btn btn-primary" onclick="decide('yes')">Yes, create my resume</button>
          <button class="btn" onclick="decide('skip')">Skip</button>
        </div>
      </div>`;
  } else if (d.resume_decision === "yes") {
    box.innerHTML = `
      <div class="card" style="border-color:var(--green)">
        <h2>🎉 You're qualified for ${roles}!</h2>
        <p class="muted">Review your details, then download your ATS-friendly resume.</p>
        <button class="btn btn-primary" onclick="openModal()">Review & generate ATS resume</button>
      </div>`;
  } else {
    box.innerHTML = `
      <div class="alert green">🎉 You're qualified for ${roles}! You skipped the resume —
        <a href="#" onclick="decide('yes');return false">changed your mind?</a></div>`;
  }
}

async function decide(decision) {
  try {
    await api("/resume-builder/decision", { method: "POST", body: { decision } });
    await load();
    if (decision === "yes") openModal();
  } catch (e) { toast(e.message, "error"); }
}

async function openModal() {
  try {
    const p = await api("/resume-builder/prefill");
    const f = $("#resumeForm");
    for (const key of ["name", "target_role", "email", "phone", "location", "linkedin", "summary",
                       "experience", "projects", "education", "certifications"]) {
      f.elements[key].value = p[key] || "";
    }
    f.elements.skills.value = p.skills.join(", ");
    $("#modal").classList.remove("hidden");
  } catch (e) { toast(e.message, "error"); }
}
function closeModal() { $("#modal").classList.add("hidden"); }

$("#resumeForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target).entries());
  $("#genBtn").disabled = true;
  try {
    const res = await api("/resume-builder/generate", { method: "POST", body: data, raw: true });
    const blob = await res.blob();
    const name = (res.headers.get("Content-Disposition") || "").match(/filename="?([^"]+)"?/);
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = name ? name[1] : "ATS_Resume.pdf";
    a.click();
    URL.revokeObjectURL(a.href);
    toast("ATS-friendly resume downloaded ✓");
    closeModal();
  } catch (err) { toast(err.message, "error"); }
  $("#genBtn").disabled = false;
});

async function setStatus(id, status) {
  try {
    const r = await api(`/tracker/${id}`, { method: "PUT", body: { status } });
    if (r.qualified) toast("🎉 All skills learned — you're qualified!");
    load();
  } catch (e) { toast(e.message, "error"); }
}

async function removeItem(id) {
  try { await api(`/tracker/${id}`, { method: "DELETE" }); load(); }
  catch (e) { toast(e.message, "error"); }
}

$("#addForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const skill = $("#newSkill").value.trim();
  if (!skill) return;
  try { await api("/tracker", { method: "POST", body: { skill } }); $("#newSkill").value = ""; load(); }
  catch (err) { toast(err.message, "error"); }
});

load().catch(e => toast(e.message, "error"));
