// dream.js — manually entered wanted job ("Dream Job") analysis
requireLogin();
renderNav("dream.html");

let lastTitle = "";

$("#form").addEventListener("submit", async (e) => {
  e.preventDefault();
  lastTitle = $("#title").value.trim();
  $("#btn").disabled = true;
  $("#result").innerHTML = `<div class="loader">Analyzing…</div>`;
  try {
    renderResult(await api("/target/analyze", { method: "POST", body: { title: lastTitle } }));
  } catch (err) {
    $("#result").innerHTML = `<div class="alert red">${esc(err.message)}</div>`;
  }
  $("#btn").disabled = false;
});

function renderResult(r) {
  if (!r.found) {
    $("#result").innerHTML = `<div class="alert red">${esc(r.message)}
      <div class="chips">${r.examples.map(x => `<button class="btn btn-sm" onclick="tryRole('${esc(x)}')">${esc(x)}</button>`).join("")}</div></div>`;
    return;
  }

  const skillBlock = (title, item, note) => `
    <div class="card">
      <div class="muted small">${title}</div>
      <h3 style="margin-top:4px">${esc(item.skill)}</h3>
      <p class="small muted" style="margin:0">${note}</p>
      <div class="small" style="margin-top:8px">Where to learn:</div>
      ${linksList(item.links)}
    </div>`;

  $("#result").innerHTML = `
    <div class="card stack">
      <div class="row between">
        <div>
          <div class="muted small">Results for “${esc(r.title)}”</div>
          <h2 style="margin:2px 0 0">${esc(r.role)}</h2>
        </div>
        <div class="match ${matchClass(r.match)}">${r.match}%</div>
      </div>

      <div class="alert ${r.qualified ? "green" : "red"}">${r.qualified ? "✅" : "⚠️"} ${esc(r.message)}</div>

      <div>
        <div class="small muted" style="margin-bottom:6px">Skills needed for this job</div>
        <div class="tags">
          ${r.required.map(s => r.have.includes(s)
            ? `<span class="tag have">✓ ${esc(s)}</span>`
            : `<span class="tag miss">✕ ${esc(s)}</span>`).join("")}
        </div>
      </div>

      ${r.qualified ? "" : `
      <div class="grid grid-3">
        ${r.learn_next.map((s, i) => skillBlock(`Skill to learn #${i + 1}`, s,
            "You don't have this yet and it's one of the most important for this role.")).join("")}
        ${r.develop ? skillBlock("Existing skill to develop further", r.develop,
            "You already know this — take it to an advanced level to stand out.")
          : `<div class="card"><div class="muted small">Existing skill to develop further</div>
             <p class="small" style="margin-top:6px">None of your current skills are required for this role yet.
             Start with the skills on the left.</p></div>`}
      </div>`}

      <div class="row">
        <button class="btn btn-primary" onclick="saveTarget()">
          ${r.qualified ? "Save as my dream job" : `Save & add ${r.missing.length} skill(s) to my tracker`}</button>
        <span class="muted small">The tracker shows your progress until you're qualified.</span>
      </div>
    </div>

    ${r.jobs.length ? `
      <h2 style="margin-top:24px">Open ${esc(r.role)} jobs</h2>
      <div class="grid grid-2">${r.jobs.map(jobCard).join("")}</div>` : ""}`;
}

function tryRole(role) { $("#title").value = role; $("#form").requestSubmit(); }

async function saveTarget() {
  try {
    const data = await api("/target", { method: "POST", body: { title: lastTitle } });
    toast(data.message);
    loadTargets();
  } catch (e) { toast(e.message, "error"); }
}

async function loadTargets() {
  const data = await api("/tracker");
  $("#targets").className = "";
  $("#targets").innerHTML = data.targets.length ? data.targets.map(t => `
    <div class="list-item row between">
      <div>
        <b>${esc(t.title)}</b>
        <div class="small muted">${t.qualified ? "✅ Qualified" : `Missing: ${t.missing.map(esc).join(", ")}`}</div>
      </div>
      <button class="btn btn-sm btn-danger" onclick="removeTarget(${t.id})">Remove</button>
    </div>`).join("")
    : `<div class="empty">No dream jobs saved yet. Analyze one above and click Save.</div>`;
}

async function removeTarget(id) {
  if (!confirm("Remove this dream job? Its unlearned skills will be removed from your tracker.")) return;
  try { await api(`/target/${id}`, { method: "DELETE" }); loadTargets(); toast("Removed"); }
  catch (e) { toast(e.message, "error"); }
}

api("/roles").then(r => {
  $("#roleList").innerHTML = r.roles.map(x => `<option value="${esc(x)}">`).join("");
}).catch(() => {});
loadTargets().catch(e => toast(e.message, "error"));
