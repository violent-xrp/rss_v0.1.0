/* Sigil Crucible local UI. AGPLv3. Source/evidence text is never executed as HTML. */
"use strict";
const $ = id => document.getElementById(id);
const esc = value => String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const plain = value => String(value ?? "").replace(/\[([^\]]+)\]\([^)]+\)/g,"$1").replace(/`([^`]+)`/g,"$1");
function excerpt(value, limit) { const text=plain(value); return text.length>limit?text.slice(0,limit).trimEnd()+"…":text; }
const views = [["overview","Project overview"],["queue","Build order"],["editor","Queue & document editor"],["checks","Checker & runs"],["code","Kernel source"],["scripts","Tools & scripts"],["tests","Proofs & tests"],["git","Git history"],["worktrees","Worktrees"],["evidence","Evidence & snapshots"],["pact","Latest Pact"],["docs","Documents"],["method","Taproot & method"],["notes","My notes"]];
let snapshot, view = "overview", selected = "project:overview", busy = false, gitRepository = "rss";
const drafts = new Map();
window.addEventListener("beforeunload", event => {
  if (drafts.size) { event.preventDefault(); event.returnValue = true; }
});
let inspectorOpen = false;
let editorDraft=null, editorPreview=null, editorResult=null, editorPending=false;
let checkTimer;
let lifecycleAction="audit", lifecycleRequest="{}", lifecycleResult=null, lifecyclePlan=null, lifecyclePending=false, lifecycleFeedback="";
let sourceRemoval=null;
let decisionDraft={task:"BUILD-12",scope:"Structured receipt form and dependency checker, bounded UI/CLI candidate",completion_boundary:"slice",files:"tools/crucible/decision_records.py\ntools/crucible/workflow_editor.py\ntools/crucible/workbench_server.py\ntools/crucible/sigil_crucible.py\ntools/crucible/navigation.py\ntools/crucible/web/app.js\ntools/crucible/web/style.css\ntests/crucible/test_crucible_decisions.py\ntests/crucible/test_crucible_editor.py\ntests/proof_requirements.json\ndocs/SIGIL_CRUCIBLE.md\ndocs/TESTING.md",decision:"",review_reference:"",review_outcome:"pending",builder_family:"",reviewer_family:"",evidence_references:"",human_statement:"",remaining_obligations:"",human_disposition:false}, decisionPacket=null, decisionPreview=null, decisionResult=null, decisionPending=false, readiness=null, dependencyTask="BUILD-12", dependencyEdges=null, dependencyBaseSha=null, dependencyReason="", dependencyNoPrerequisites=false, dependencyClear=false, decisionId="";
views.splice(3,0,["decisions","Decisions & dependencies"]);
views.splice(1,0,["discovery","Global search"],["maps","Map library"],["workflow","Workflow navigation"],["buildcontext","Context builder"]);
let contextFocus="BUILD-03", contextQuery="", contextLimit=16000, focusedPacket=null;
views.splice(1,0,["activity","Activity"]);
const previousPackets=new Map();
let globalQuery="", globalArea="", globalMatch="all", searchResult=null, contextPacket=null;
function rememberedView(){const key=location.hash.slice(1);return views.some(([id])=>id===key)?key:"overview";}
view=rememberedView();
const descriptions = {
  activity:"See what is running, where it started and which results were recorded.",
  discovery:"Search source text across the observed project, method and selected receipts.",
  maps:"Read existing maps and inventories, grouped by their navigation role.",
  workflow:"Find the source owners for common development questions.",
  buildcontext:"Assemble a bounded, source-cited packet for a human or LLM.",
  overview:"Follow review requests, return routes and local work.",
  queue:"One roadmap order. Expand a task to see its steps, next action and evidence.",
  editor:"Preview an exact documentation change, then apply it explicitly.",
  decisions:"Bind a proposed scope, record a human decision and inspect declared prerequisites.",
  checks:"Run the fixed read-only checker and inspect source-bound findings.",
  code:"Read kernel modules independently of proof bodies and building tools.",
  git:"Explore local commit history. Select any node to inspect it.",
  worktrees:"See where work lives and what has changed.",
  scripts:"Find a script, understand its purpose and inspect its effects.",
  tests:"Explore declared proofs and their source requirements.",
  evidence:"Read recorded results and check selected snapshot bytes.",
  pact:"Read the governing text and see exactly where it came from.",
  docs:"Follow existing document owners and task identities.",
  method:"Understand the lanes and the method around RSS.",
  notes:"Your annotations on records in the current observation."
};
const iconPaths = {
  activity:'<path d="M2 12h5l3-8 4 16 3-8h5"/>',
  queue:'<path d="M9 5h12M9 12h12M9 19h12M3 5h2M3 12h2M3 19h2"/>',
  checks:'<path d="m4 12 4 4 7-9M16 16l5 5"/><circle cx="10" cy="10" r="8"/>',
  overview:'<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
  git:'<circle cx="6" cy="5" r="2"/><circle cx="6" cy="19" r="2"/><circle cx="18" cy="6" r="2"/><path d="M6 7v10M8 16c6 0 10-3 10-8"/>',
  worktrees:'<circle cx="12" cy="4" r="2"/><rect x="2" y="16" width="5" height="5" rx="1"/><rect x="9.5" y="16" width="5" height="5" rx="1"/><rect x="17" y="16" width="5" height="5" rx="1"/><path d="M12 6v5M4.5 16v-5h15v5M12 11v5"/>',
  scripts:'<path d="m8 7-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',
  tests:'<path d="m7 12 3 3 7-7"/><circle cx="12" cy="12" r="9"/>',
  evidence:'<path d="M3 7h18v14H3zM2 3h20v4H2zM9 11h6"/>',
  pact:'<path d="m12 2 8 4.5v9L12 20l-8-4.5v-9zM12 6v11M12 9l3-2M12 12l-3-2"/>',
  docs:'<path d="M5 3h10l4 4v14H5zM14 3v5h5M8 12h8M8 16h8"/>',
  method:'<path d="M12 3v18M12 8 7 4M12 12l6-5M12 16l-5-4M12 20l6-4"/>',
  notes:'<path d="M4 4h16v13H9l-5 4zM8 8h8M8 12h5"/>'
};
function icon(id) { return '<svg class="nav-icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'+(iconPaths[id]||iconPaths.docs)+'</svg>'; }
function setInspector(open) {
  inspectorOpen=open; $("inspector").hidden=!open; $("main").classList.toggle("has-inspector",open);
  $("toggle-inspector").setAttribute("aria-expanded",String(open));
  if(!open)$("source-container").open=false;
}
function selectRecord(id) {
  selected=id; setInspector(true); render();
  if(matchMedia("(max-width:1000px)").matches) $("inspector").scrollIntoView({block:"start"});
}
const preferenceKey="sigil-crucible.display.v1";
function applyDisplay(value) {
  $("density").value=value.density==="compact"?"compact":"comfortable";
  $("text-size").value=value.text==="large"?"large":"normal";
  $("quiet-background").checked=value.quiet===true;
  document.body.dataset.density=$("density").value;
  document.body.dataset.text=$("text-size").value;
  document.body.dataset.quiet=String($("quiet-background").checked);
}
function saveDisplay() {
  const value={density:$("density").value,text:$("text-size").value,quiet:$("quiet-background").checked};
  applyDisplay(value);
  try { localStorage.setItem(preferenceKey,JSON.stringify(value)); }
  catch { status("Display changed for this page. This browser did not allow saving the preference."); }
}
const token = document.querySelector('meta[name="crucible-token"]').content;
async function api(path, body) {
  const response = await fetch(path, {method:body ? "POST" : "GET", headers:{"X-Crucible-Token":token,...(body ? {"Content-Type":"application/json"} : {})}, ...(body ? {body:JSON.stringify(body)} : {})});
  const result = await response.json();
  if (response.status === 403 && result.error === "missing or invalid workbench token") {
    $("auto-refresh").checked = false;
    throw new Error("Workbench restarted - reload. Copy unsaved edits first.");
  }
  if (!response.ok) throw new Error(result.error || "Workbench request failed");
  return result;
}
function status(text = "") { $("status").textContent = text; }
function allRows() { const d=snapshot.data, m=d.method.git||{}; return [d.project,d.method,...(d.method.documents||[]),...d.tasks,...d.docs,...d.requirements,...d.tests,...(d.operator_tools||[]),...d.scripts.items,...d.git.worktrees,...d.git.commits,...d.pact.sections,...d.evidence.items,...(m.worktrees||[]),...(m.commits||[])]; }
function current() { return allRows().find(row=>row.id===selected) || snapshot.data.project; }
function noteFor(row) { return snapshot.notes?.[row.id] || {}; }
function displayTitle(row) { return row.title || row.branch || row.path || row.id; }
function summary(row) { return row.summary || row.statement || row.owns || row.role || row.next_action || row.effects || row.source || (row.sha ? `${row.time} · ${row.refs||"commit"}` : row.registration ? `${row.registration}${row.methods?` · ${row.methods.length} declared methods`:""}` : "Working observation"); }
function badge(text, style="") { return `<span class="badge ${esc(style)}">${esc(text)}</span>`; }
function record(row) { const note=noteFor(row); return `<button class="record ${row.id===selected?"selected":""}" data-record="${esc(row.id)}"><span class="row-head"><strong>${esc(displayTitle(row))}</strong>${badge(row.recorded_status||row.status||row.state||row.kind||row.registration||row.category||"record",row.status||row.state||"")}</span>${row.evidence?`<p class="fine">Evidence: ${esc(row.evidence)} · read the next action for the current slice</p>`:""}<p class="sub">${esc(excerpt(summary(row),420))}</p><div class="identity">${esc(row.id)} ${note.reviewed_for===row.fingerprint?"· reviewed observation":""} ${note.text?"· note":""}</div>${view==="notes"&& (drafts.get(row.id)?.text||note.text)?`<div class="note-preview">${esc((drafts.get(row.id)?.text||note.text).slice(0,800))}</div>`:""}</button>`; }
function filtered(rows) {
  const query=$("search").value.toLowerCase(), filter=$("filter").value;
  const found=rows.filter(row => {
    const searchable=JSON.stringify(row)+(view==="notes"?(drafts.get(row.id)?.text||noteFor(row).text||""):"");
    return (!query||searchable.toLowerCase().includes(query)) &&
      (!filter||[row.category,row.status,row.state,row.kind,row.registration,row.ownership,row.navigation_class].includes(filter)) &&
      (!$("unreviewed").checked||noteFor(row).reviewed_for!==row.fingerprint);
  });
  return view!=="queue"&&$("sort").value==="name"?found.sort((a,b)=>displayTitle(a).localeCompare(displayTitle(b))):found;
}
function list(rows) { const found=filtered(rows); return found.length ? `<div class="row-list">${found.map(record).join("")}</div>` : '<p class="empty">No matching records. Change the search or filter.</p>'; }
function callout(text, warning=false) { return `<div class="callout ${warning?"warning":""}">${esc(text)}</div>`; }
function errors(rows) { return rows?.length ? callout(rows.map(row=>typeof row==="string"?row:row.error).join(" · "),true) : ""; }
function heading(title, small="") { return `<div class="section-title"><h3>${esc(title)}</h3><span>${esc(small)}</span></div>`; }
function graph(commits) {
  if (!commits.length) return "";
  const lanes=new Map(), positions=new Map(); let next=0;
  commits.forEach((r,i)=>{ if(!lanes.has(r.sha)) lanes.set(r.sha,next++); const lane=lanes.get(r.sha); positions.set(r.sha,[40+i*56,35+lane*32]); r.parents.forEach((p,j)=>{if(!lanes.has(p))lanes.set(p,j===0?lane:next++);}); });
  const maxLane=Math.max(...commits.map(r=>lanes.get(r.sha)));
  let content="";
  commits.forEach(r=>{const [x,y]=positions.get(r.sha); r.parents.forEach(p=>{if(positions.has(p)){const [px,py]=positions.get(p);content+=`<path d="M ${x} ${y} C ${x+28} ${y}, ${px-28} ${py}, ${px} ${py}"/>`;}});});
  commits.forEach(r=>{const [x,y]=positions.get(r.sha);content+=`<circle cx="${x}" cy="${y}" r="6" tabindex="0" role="button" data-record="${esc(r.id)}" aria-label="${esc(r.sha.slice(0,8)+": "+r.title)}"><title>${esc(r.title)}</title></circle><text x="${x-20}" y="${y+21}">${esc(r.sha.slice(0,6))}</text>`;});
  return `<div class="graph-scroll"><svg class="git-svg" width="${80+commits.length*56}" height="${Math.max(100,70+maxLane*32)}" aria-label="Commit parent graph, newest on the left">${content}</svg></div>`;
}
function lifecycleHTML() {
  return heading("Document maintenance")+callout("Audit, plan and verify are read-only. Pending candidate bindings may block every archive proposal. No archive apply or automatic consolidation exists.")+
    '<div class="form-grid"><label>Operation<select id="lifecycle-action">'+["audit","plan","verify"].map(k=>'<option value="'+k+'" '+(k===lifecycleAction?'selected':'')+'>'+k+'</option>').join("")+'</select></label>'+
    '<label>Explicit request JSON<textarea id="lifecycle-request" rows="8" maxlength="120000">'+esc(lifecycleRequest)+'</textarea></label></div>'+
    '<div class="quick-actions"><button id="lifecycle-run" '+(lifecyclePending?'disabled':'')+'>Run read-only operation</button><button id="lifecycle-use-plan" '+(!lifecyclePlan||lifecyclePending?'disabled':'')+'>Use last plan for verification</button></div>'+
    '<p id="lifecycle-feedback" role="status" aria-live="polite">'+esc(lifecycleFeedback)+'</p>'+
    (lifecycleResult?'<details open><summary>Bound result and blockers</summary><pre>'+esc(JSON.stringify(lifecycleResult,null,2))+'</pre></details>':"");
}
function render() {
  const d=snapshot.data;
  $("navigation").innerHTML=views.map(([id,title])=>`<button data-view="${id}" class="${view===id?"active":""}" ${view===id?'aria-current="page"':""}>${icon(id)}${title}</button>`).join("");
  $("heading").textContent=views.find(row=>row[0]===view)[1];
  $("view-description").textContent=descriptions[view];
  $("mode-badge").textContent=["editor","decisions"].includes(view)?"Explicit document edits":"Local observation";
  $("view-tools").hidden=["overview","activity","pact","method","discovery","workflow","buildcontext","editor","decisions"].includes(view);
  $("observation").textContent=`${d.git.worktrees.find(r=>r.path.replaceAll("\\","/").toLowerCase()===d.project.root.replaceAll("\\","/").toLowerCase())?.branch || "Working files"} · observed ${new Date(snapshot.observed_at).toLocaleTimeString()} · no fetch`;
  $("store").textContent=`Notes: ${d.project.notes_store}`;
  let html="";
  if(view==="discovery") {
    const index=d.discovery;
    html=callout(index.scope)+`<div class="global-search"><label>Keywords or quoted phrase<input id="global-query" type="search" aria-label="Search project source" placeholder='e.g. broker or "complete mediation"' value="${esc(globalQuery)}" maxlength="200"></label><label>Source area<select id="global-area" aria-label="Source area"><option value="">All indexed sources</option>${index.areas.map(a=>`<option ${a===globalArea?'selected':''}>${esc(a)}</option>`).join("")}</select></label><label>Match<select id="global-match" aria-label="Match source terms"><option value="all">All terms on a line</option><option value="any" ${globalMatch==='any'?'selected':''}>Any term</option></select></label><button id="global-submit" class="primary">Search source</button></div>`+
      `<p class="fine">${index.files} indexed sources · ${index.edges} typed connections. Private handoffs and notes excluded. ${esc(index.limits)}</p>`;
    if(index.errors.length)html+=callout(index.errors.map(e=>e.id+": "+e.reason).join(" · "),true);
    if(searchResult){
      const stale=searchResult.index.binding!==index.binding;
      html+=heading("Source matches",searchResult.total_hits+" lines"+(searchResult.truncated?" · first 100 shown":""));
      if(stale)html+=callout("Sources changed since this search. Search again before opening a result.",true);
      html+=callout(searchResult.semantics);
      html+=searchResult.hits.map(h=>`<div class="card search-hit"><div class="row-head"><strong>${esc(h.path)}:${h.line}</strong>${badge(h.area)}</div><pre>${esc(h.snippet)}</pre><p class="fine">SHA256 ${esc(h.sha256)}</p><div class="quick-actions"><button data-search-id="${esc(h.id)}" data-line="${h.line}" ${stale?'disabled':''}>Read at line ${h.line}</button><button data-record="${esc(h.id)}">Details & notes</button></div></div>`).join("") || '<p class="empty">No matching source lines.</p>';
    } else html+='<p class="empty">Search content, not just titles. Use up to eight literal terms; no regular expressions.</p>';
  } else if(view==="maps") {
    const maps=d.docs.filter(r=>d.maps.includes(r.id));
    html=callout("Existing source documents supply these maps. Navigation labels distinguish owners, generated views, history and proposals; they do not decide lifecycle or prove a map is complete.");
    for(const group of [...new Set(maps.map(r=>r.navigation_class))]){
      const rows=filtered(maps.filter(r=>r.navigation_class===group));
      html+=heading(group,rows.length+" maps")+rows.map(row=>record(row)+`<div class="map-sections">${(row.map_sections||[]).map(h=>`<button data-search-id="${esc(row.id)}" data-line="${h.line}">${esc(h.title)} · line ${h.line}</button>`).join("")}</div>`).join("");
    }
  } else if(view==="buildcontext") {
    html=callout("Source context supports investigation. Project records cannot grant current session permission. Private notes and handoffs stay excluded.")+
      `<div class="global-search"><label>Task or record ID<input id="context-focus" aria-label="Context focus ID" list="context-identities" value="${esc(contextFocus)}"><datalist id="context-identities">${allRows().filter(r=>['tasks','docs','tests','requirements','kernel module','Crucible tool','method document'].includes(r.category)).map(r=>`<option value="${esc(r.id)}">${esc(displayTitle(r))}</option>`).join("")}</datalist></label><label>Literal search hints<input id="context-query" aria-label="Context search hints" value="${esc(contextQuery)}" maxlength="200" placeholder="Optional source keywords"></label><label>Packet size<select id="context-limit" aria-label="Context character limit">${[8000,16000,32000,64000].map(n=>`<option value="${n}" ${contextLimit===n?'selected':''}>${n.toLocaleString()} characters</option>`).join("")}</select></label><button id="build-packet" class="primary">Build context packet</button></div><p class="fine">Reuses existing source owners, proof declarations and selected Taproot method. No model call, execution or token estimate. Next build compares source hashes with the earlier packet for this focus in this page session.</p>`;
    if(focusedPacket){
      const packet=focusedPacket;
      html+=heading(packet.focus,packet.size.serialized_characters.toLocaleString()+" / "+packet.size.max_characters.toLocaleString()+" characters")+
        callout(packet.scope)+`<div class="quick-actions"><button id="copy-focused">Copy focused packet JSON</button><button data-record="${esc(packet.focus)}">Focus details & notes</button></div>`;
      html+=`<p class="fine">${packet.excerpts.length} source excerpts · ${packet.omission_count} omissions/selection limits · token count unavailable. Earlier hashes are caller-supplied observations.</p>`;
      if(packet.record.next_action)html+=heading("Declared next action · retained in full")+`<p>${esc(packet.record.next_action)}</p>`;
      if(packet.change_count)html+='<details open><summary>Compared source selection · '+packet.changes.length+' of '+packet.change_count+' identities shown</summary>'+(packet.changes.length<packet.change_count?'<p class="fine">Comparison entries omitted to fit the packet limit. Increase the limit to inspect them.</p>':'')+'<div class="row-list">'+packet.changes.map(c=>'<div class="card">'+badge(c.status)+' <code>'+esc(c.id)+'</code></div>').join("")+'</div></details>';
      if(packet.omissions.length)html+='<details open><summary>Omissions & reading limits</summary><ul>'+packet.omissions.map(o=>'<li>'+esc(o.id)+': '+esc(o.reason)+'</li>').join("")+'</ul></details>';
      html+=packet.excerpts.map(e=>`<details class="card context-excerpt"><summary>${esc(e.path)} · lines ${e.start_line}–${e.included_end_line}</summary><p class="fine">${esc(e.selection_reason)} · ${esc(e.sha256)} · ${e.omitted_characters} characters omitted from requested range</p><pre>${esc(e.text)}</pre><button data-record="${esc(e.source_id)}">Read more / notes</button></details>`).join("");
      html+='<details><summary>Focused packet JSON · select and copy</summary><pre id="focused-json">'+esc(JSON.stringify(packet,null,2))+'</pre></details>';
    }
  } else if(view==="workflow") {
    html=callout("These routes point to existing owners. They add no queue, completion rule or runtime authority.");
    const routes=[
      ["Select the next bounded slice",["ROADMAP.md","docs/BUILD_DISCIPLINE.md","docs/PROJECT_CONTROL_SURFACE.md"]],
      ["Understand the kernel and its boundary",["docs/ACTION_PLANE.md","THREAT_MODEL.md","docs/PACT_ALIGNMENT.md","docs/KERNEL_FINDINGS.md"]],
      ["Trace a requirement to code and proofs",["docs/pact_code_map.md","docs/claim_matrix.md","docs/BUILD_COMPONENT_INVENTORY.md","docs/TESTING.md"]],
      ["Navigate documents and method",["docs/DOCS_INDEX.md","CONTRIBUTING.md","AGENTS.md","method-doc:docs/WORKTREE_GUIDE.md","method-doc:docs/WORKFLOW_RULES.md"]],
      ["Review promotion and preserved evidence",["docs/BUILD_DISCIPLINE.md","docs/DATA_LIFECYCLE.md","docs/DOCUMENT_LIFECYCLE.md","TRUTH_REGISTER.md"]]
    ];
    html+=routes.map(([title,ids])=>heading(title)+list(allRows().filter(r=>ids.includes(r.id)))).join("");
    html+=callout("Reference-monitor investigation: identify each entrypoint and authority check, then examine bypasses, tampering, failures and recovery against actual proofs. Static imports and declared links locate the work; they cannot establish complete mediation or enforcement.");
  } else if(view==="overview") {
    html=boardShell()+'<div class="home-tools"><button data-view="activity">Activity</button><button data-view="code">Kernel source</button><button data-view="scripts">Tools &amp; scripts</button><button data-view="tests">Proofs &amp; tests</button><button data-view="pact">Pact</button><button data-view="queue">Build order</button></div>';
    const active=d.tasks.filter(r=>r.state==="active");
    if(active.length&&!$("search").value&&!$("filter").value&&!$("unreviewed").checked) {
      html+=active.map(r=>`<div class="focus-card"><div class="focus-top"><span class="eyebrow">CURRENT WORK</span>${badge(r.id,"active")}</div><h2>${esc(r.title)}</h2><p>${esc(excerpt(r.next_action||r.summary||"Selected in ROADMAP.",280))}</p><div class="quick-actions"><button class="primary" data-record="${esc(r.id)}">Read task details</button><button data-view="scripts">Find a tool</button><button data-view="evidence">Review evidence</button><button data-view="pact">Read the Pact</button></div></div>`).join("");
    } else html+=heading("Build thread","From ROADMAP")+list(d.tasks);
    html+=`<div class="cards">${[[d.git.worktrees.length,"Live worktrees","worktrees"],[d.scripts.items.length,"Discovered scripts","scripts"],[d.tests.length,"Declared test records","tests"],[d.evidence.items.length,"Selected receipts","evidence"]].map(([count,title,target])=>`<button class="card" data-view="${target}"><div class="metric-head"><span class="number">${count}</span>${icon(target)}</div><div class="caption">${title}</div></button>`).join("")}</div>`;
    html+=heading("Repository lanes","Observed locally")+`<div class="lane-flow">${d.git.worktrees.map((r,i)=>`<button class="card" data-record="${esc(r.id)}"><div class="lane-top"><span class="lane-name">${esc(r.branch==="main"?"Main":r.branch==="root-down-to-hell"?"Roots":r.branch==="test-roots-lab"?"Lab":"Worktree")}</span>${badge(r.status,r.status)}</div><h3>${esc(r.branch)}</h3><p class="sub">${esc(r.role)}</p><p class="lane-state">${r.tracked_changes??"?"} tracked · ${r.untracked_files??"?"} untracked</p><code>${esc(r.head.slice(0,8))}</code></button>`).join("")}</div>`+errors(d.git.errors);
    html+=`<div class="quick-actions"><button data-view="queue">Open build order</button><button data-view="checks">Run the checker</button><button data-view="docs">Browse documents</button></div><details><summary>Other work in ROADMAP · ${d.tasks.length-active.length} records</summary>${list(d.tasks.filter(r=>r.state!=="active"))}</details>`+callout(d.project.summary);
  } else if(view==="queue") {
    const expanded=new Set([...document.querySelectorAll(".q-task[open]")].map(el=>el.dataset.work));
    html=queueHTML(d,expanded);
  } else if(view==="decisions") {
    html=decisionHTML(d);
  } else if(view==="editor") {
    html=editorHTML(d);
  } else if(view==="activity") {
    html=activityShell();
  } else if(view==="checks") {
    const checks=snapshot.checks||{jobs:[],scope:"No checker runs in this session yet."};
    const last=[...checks.jobs].reverse().find(j=>j.result), jobs=[...checks.jobs].reverse();
    html=callout(checks.scope)+'<div class="quick-actions"><button id="run-check" class="primary">Run read-only checker</button><button id="copy-check" '+(!last?'disabled':'')+'>Copy last result JSON</button><button data-view="queue">Inspect work queue</button></div>'+
      '<p class="fine">Checks public Markdown links and explicit IDs, task owners, retained closed tasks, slice-state ambiguity, retired references and declared test definitions. Does not run test bodies or infer that a task is finished.</p>';
    if(last) {
      html+=heading("Last completed check",new Date(last.finished_at).toLocaleTimeString())+
        '<div class="cards">'+Object.entries(last.result.summary).map(([level,count])=>'<div class="card"><span class="number">'+count+'</span><div class="caption">'+esc(level)+' findings</div></div>').join("")+'</div>';
      html+=last.result.findings.length?'<div class="row-list">'+last.result.findings.filter(f=>!$("search").value||JSON.stringify(f).toLowerCase().includes($("search").value.toLowerCase())).map(f=>{
        const known=allRows().some(r=>r.id===f.id);
        return '<div class="card finding">'+badge(f.level,f.level)+' <strong>'+esc(f.id)+(f.line?':'+f.line:'')+'</strong><p>'+esc(f.reason)+'</p>'+(known?'<button data-record="'+esc(f.id)+'">Details & notes</button>':'')+'</div>';
      }).join("")+'</div>':'<p class="empty">No findings in the bounded check.</p>';
      html+='<details><summary>Checked input hashes · '+Object.keys(last.result.inputs).length+' sources</summary><pre>'+esc(JSON.stringify(last.result.inputs,null,2))+'</pre></details>';
      html+='<details id="checker-json"><summary>Full result JSON · select and copy if clipboard access is unavailable</summary><pre id="checker-result-text">'+esc(JSON.stringify(last,null,2))+'</pre></details>';
    }
    html+=heading("Checker job queue","Single worker · three waiting slots")+
      (jobs.length?jobs.map(j=>'<div class="card"><div class="row-head"><strong>'+esc(j.title)+'</strong>'+badge(j.status,j.status)+'</div><p class="fine">'+esc(j.id)+' · '+esc(j.started_at||j.queued_at)+(j.elapsed_seconds!==undefined?' · '+j.elapsed_seconds+'s':'')+'</p>'+(j.error?callout(j.error,true):'')+'</div>').join(""):'<p class="empty">No checker runs yet. Run one to record an observation in this session.</p>');
  } else if(view==="worktrees") {
    html=heading("Temporary assignments","Supervised return to Roots")+'<div id="assigned-trees">Reading assignments...</div>'+callout("Lab explores → Roots carries reviewed slices → Main receives approved landings. Taproot is a separate method repository. Status does not authorize a merge or cleanup.")+errors(d.git.errors)+list(d.git.worktrees);
    if(d.method.git)html+=heading("Taproot method repository","Separate Git history")+errors(d.method.git.errors)+list(d.method.git.worktrees);
  } else if(view==="git") {
    const g=gitRepository==="method"&&d.method.git?d.method.git:d.git;
    html=`<label>Git repository<select id="git-repository" class="pact-picker"><option value="rss">RSS project</option>${d.method.git?`<option value="method" ${gitRepository==="method"?"selected":""}>Taproot method</option>`:""}</select></label>`+callout("Commit parent graph, newest on the left. Up to 80 commits across local refs. Scroll to explore; select a node for its identity and notes. Remote freshness requires a separately authorized fetch.")+errors(g.errors)+graph(g.commits)+list(g.commits)+`<details><summary>Exact Git graph text</summary><pre>${esc(g.graph)}</pre></details>`;
  } else if(view==="scripts") {
    html=callout("Editor, reader, context and checker operations share UI/CLI implementations. Other manual UI controls are documented here. Select a tool for its inputs, effects, limits, invocation and private notes. Cataloged legacy scripts remain subject to their execution holds.")+heading("Manual operator tools")+list(d.operator_tools||[])+
      '<div class="quick-actions"><button data-view="editor">Open editor</button><button data-view="buildcontext">Build context</button><button data-view="discovery">Search source</button><button data-view="checks">Run static checker</button><button data-view="evidence">Verify selected receipts</button></div>'+lifecycleHTML()+heading("Script inventory")+callout(d.scripts.scope+". This inventory does not launch scripts.")+errors(d.scripts.errors)+list(d.scripts.items.filter(r=>!["kernel module","test"].includes(r.category)));
  } else if(view==="code") {
    html=callout("Sigil Kernel source is under src/rss/. These modules implement runtime decisions and persistence. Tests verify behavior; Crucible tools build and observe. Reading source here imports or executes nothing.")+'<div class="quick-actions"><button data-view="tests">Browse proofs</button><button data-view="scripts">Browse building tools</button><button data-view="method">Read boundary map</button></div>'+list(d.scripts.items.filter(r=>r.category==="kernel module"));
  } else if(view==="tests") {
    html=callout("These are source-bound declarations, not test results. Inspect a test's source and requirement links here. Saved execution results are in Evidence & snapshots; running kernel gates remains separately controlled.")+heading("Declared proofs",`${d.tests.length} records`)+list(d.tests)+'<details><summary>Test modules & fixture helpers</summary>'+list(d.scripts.items.filter(r=>r.category==="test"))+'</details>';
  } else if(view==="evidence") {
    html=callout(d.evidence.limit)+`<div class="source-form"><select id="source-kind" aria-label="Source kind"><option value="evidence">Evidence</option><option value="backup">Backup</option></select><input type="text" id="source-path" aria-label="Absolute receipt directory" placeholder="Absolute path to an existing receipt directory"><button id="add-source">Add directory</button></div>`;
    html+=heading("Registered external receipt directories","Removal changes selection only; files and notes remain.")+snapshot.sources.map((r,i)=>`<div class="card"><strong>${esc(r.path)}</strong><p class="fine">${esc(r.kind)} · ${esc(r.origin||"saved")}${r.source_error?' · '+esc(r.source_error):''}</p><button data-unregister="${i}">Preview removal</button>${r.origin==="launch"?'<p class="fine">Launch argument remains active. Removal requires a separately authorized relaunch.</p>':''}</div>`).join("");
    if(sourceRemoval)html+=`<div class="card"><strong>Removal preview</strong><p>${esc(sourceRemoval.request.path)}</p><p>${esc(sourceRemoval.effects)}</p><p class="fine">${sourceRemoval.removal_count} saved selection(s) · revision ${sourceRemoval.request.revision} · state SHA256 ${esc(sourceRemoval.state_sha256)}</p><button id="apply-source-removal" ${sourceRemoval.request.revision!==snapshot.local_revision?'disabled':''}>Apply this removal</button><button id="cancel-source-removal">Cancel</button></div>`;
    html+=errors(d.evidence.errors)+list(d.evidence.items);
  } else if(view==="pact") {
    html=callout(d.pact.limit,true)+errors(d.pact.errors)+`<label>Current Pact section<select id="pact-section" class="pact-picker">${d.pact.sections.map(r=>`<option value="${esc(r.id)}" ${selected===r.id?"selected":""}>${esc(r.section+" · "+r.title)}</option>`).join("")}</select></label>`;
    const row=d.pact.sections.find(r=>r.id===selected)||d.pact.sections[0];
    if(row) html+=heading(row.section,row.source)+`<p class="fine">Source: ${esc(row.path)} · SHA256 ${esc(row.sealed_sha256||row.sha256)}</p><pre class="pact-text">${esc(row.text)}</pre>`;
  } else if(view==="docs") {
    html=callout("A document is identified by its repository path; existing explicit Document ID / ID metadata is shown when present. Tasks retain their own IDs. Heading anchors identify sections. No new numbering registry is assigned.")+heading("Public documents",d.docs.length+" records")+list(d.docs)+'<details><summary>Requirement owners</summary>'+list(d.requirements)+"</details>";
  } else if(view==="notes") {
    const annotated=[...new Map(allRows().filter(r=>noteFor(r).text||noteFor(r).reviewed_for||drafts.has(r.id)).map(r=>[r.id,r])).values()];
    html=callout("Notes are saved outside Git. Review marks apply only to the displayed observation; they never approve an operation.")+
      (annotated.length?heading("Annotated records",annotated.length+" "+(annotated.length===1?"record":"records"))+list(annotated):
      '<p class="empty">No notes yet. Select a task, tool, commit, document or receipt, then save a working note.</p>');
  } else {
    html=callout(d.method.summary)+`<button class="record" data-record="method:taproot"><strong>Taproot · reusable operating method</strong><p class="sub">${esc(d.method.path)}</p></button><div class="method-steps">${[["Sigil Kernel","Runtime governance, constitutional decisions and persistence. Source stays under src/rss/."],["Sigil Crucible","Development tools, proof navigation, observations, local notes and evidence access. Code stays under tools/crucible/; proofs stay under tests/."],["Taproot","Reusable workflow, postures, attribution and independent review. Its selected public files are observed read-only."],["RSS project owners","ROADMAP chooses work. TESTING describes commands and evidence. BUILD_DISCIPLINE owns promotion. No dashboard replaces them."]].map(([title,text])=>`<div class="card"><h3>${title}</h3><p class="fine">${text}</p></div>`).join("")}</div>`+errors(d.method.errors);
  }
  $("content").innerHTML=html;
  if(view==="activity")mountActivity();
  if(view==="overview")loadBoard().catch(()=>status("Relay board unavailable. Check the local Desk."));
  if(view==="worktrees") {
    const host = $("assigned-trees");
    api("/api/assignments").then(rows=>{
      host.replaceChildren();
      if (!rows.length) host.textContent = "No temporary assignments registered.";
      for (const row of rows) {
        const entry = document.createElement("p");
        entry.textContent = [row.task,row.owner,row.status,row.destination && "Return to "+row.destination,row.path||row.key].filter(Boolean).join(" / ");
        host.append(entry);
      }
    }).catch(error=>host.textContent=error.message);
  }
  if(view==="editor")restoreEditorSelectors();
  renderInspector();
  setInspector(inspectorOpen);
}
function renderInspector() {
  const row=current(), note=noteFor(row), draft=drafts.get(row.id);
  selected=row.id;
  $("record-title").textContent=displayTitle(row);
  $("record-id").textContent=row.id;
  const hidden=new Set(["id","title","text","fingerprint","parents","methods","pact_claims","git"]);
  const detail=Object.entries(row).filter(([key])=>!hidden.has(key)&&!["summary","statement","effects","invocation","headings"].includes(key));
  $("record-detail").innerHTML=`<p class="record-summary">${esc(plain(summary(row)))}</p>`+
    (row.invocation||row.effects?`<details><summary>Command & documented effects</summary><dl>${[["invocation",row.invocation],["effects",row.effects]].filter(([,v])=>v).map(([k,v])=>`<dt>${k}</dt><dd>${esc(v)}</dd>`).join("")}</dl></details>`:"")+
    `<details><summary>Source & observation details</summary><dl>${detail.map(([key,value])=>`<dt>${esc(key.replaceAll("_"," "))}</dt><dd>${esc(typeof value==="object"?JSON.stringify(value,null,2):value)}</dd>`).join("")}</dl></details>`;
  if(row.category==="operator tool")$("record-detail").innerHTML+=`<button data-operator="${esc(row.id)}" class="primary">Open manual controls</button>`;
  if(row.headings?.length) $("record-detail").innerHTML+=`<details><summary>${row.headings.length} section anchors</summary><pre>${esc(row.headings.join("\\n"))}</pre></details>`;
  if(row.methods) $("record-detail").innerHTML+=`<details><summary>${row.methods.length} declared methods</summary><pre>${esc(row.methods.join("\n"))}</pre></details>`;
  $("notes").value=draft?.text ?? note.text ?? "";
  $("reviewed").checked=draft?.fingerprint===row.fingerprint ? draft.reviewed : note.reviewed_for===row.fingerprint;
  $("note-state").textContent=draft?"Unsaved draft":note.updated_at?`Saved ${new Date(note.updated_at).toLocaleDateString()}`:"Saved outside Git";
  $("source-container").open=false;
  $("source-text").textContent="";
  if(row.id.startsWith("evidence:")) {
    const button=document.createElement("button"); button.className="verify"; button.textContent="Verify manifest file bytes";
    button.addEventListener("click",()=>action(async()=>{const result=await api("/api/verify",{id:row.id});$("source-text").textContent=JSON.stringify(result,null,2);$("source-container").open=true;status(`Manifest check: ${result.status}. ${result.scope}`);}));
    $("record-detail").append(button);
  }
}
function editorRequest(){
  const e=editorDraft, request=queueRequest(e);
  if(e.operation==="document")return {operation:e.operation,document:e.document,text:e.text};
  request.task=e.task;
  if(e.operation==="move")request[e.placement||"before"]=e.before;
  if(e.operation==="update") { if(e.next_action.trim())request.next_action=e.next_action; if(e.change_state)request.state=e.state; }
  if(e.operation==="disposition")request.decision_id=e.decision_id||"";
  return request;
}
function editorHTML(d){
  const e=editorDraft, options=d.tasks.filter(r=>r.state!=="closed").map(r=>`<option value="${esc(r.id)}">${esc(r.id+" · "+r.state+" · "+r.title)}</option>`).join("");
  const field=(id,label,value,area=false)=>`<label>${label}${area?`<textarea id="edit-${id}" rows="5" maxlength="16000">${esc(value)}</textarea>`:`<input id="edit-${id}" value="${esc(value)}" maxlength="6000">`}</label>`;
  let html=callout("Only designated documentation can change here. Inspect dependencies and the exact diff before applying. No runtime, generator, backup or Git action is available. Changing tasks or operations resets the form. Copy unsaved text before refreshing.")+`<div class="editor-form"><label>Operation<select id="edit-operation">${[["add_task","Add task"],["add_step","Add step"],["edit_step","Edit step"],["move_step","Move step"],["move","Move priority"],["select","Select current work"],["update","Update next action / pause / block"],["document","Edit workflow notes"],["disposition","Record existing human disposition"]].map(([key,label])=>`<option value="${key}" ${e.operation===key?'selected':''}>${label}</option>`).join("")}</select></label>`;
  if(e.operation!=="document")html+=`<label>${e.operation==="add_task"?"Use workstream and ID family of":"Existing task ID"}<select id="edit-task">${options}</select></label>`;
  html+=queueFields(d,e,field);
  if(e.operation==="move")html+=`<label>Placement<select id="edit-placement"><option value="before">Before</option><option value="after" ${e.placement==='after'?'selected':''}>After</option></select></label><label>Relative to task<select id="edit-before">${options}</select></label>`;
  if(e.operation==="update")html+=field("next_action","New next action (leave empty to retain)",e.next_action,true)+`<label class="editor-check"><input type="checkbox" id="edit-change_state" ${e.change_state?'checked':''}> Also change scheduling state</label><label>State<select id="edit-state"><option value="paused">Paused</option><option value="blocked" ${e.state==='blocked'?'selected':''}>Blocked</option></select></label><button id="edit-load-action">Load current next action</button>`;
  if(e.operation==="document")html+=`<label>Owned document<select id="edit-document">${["docs/SIGIL_CRUCIBLE.md","docs/TESTING.md"].map(p=>`<option ${e.document===p?'selected':''}>${p}</option>`).join("")}</select></label>`+field("text","Replacement Workflow notes block",e.text,true)+`<button id="edit-load-notes">Load existing block</button>`;
  if(e.operation==="disposition")html+=field("decision_id","Latest accepted task receipt ID",e.decision_id||"")+callout("Use Decisions & dependencies to record an existing human decision first. Closure requires the latest matching accepted task receipt. Accepted slices leave the task open. Evidence level is preserved.",true)+`<button data-view="decisions">Open decision form</button>`;
  html+=`</div><div class="quick-actions"><button id="edit-preview" class="primary" ${editorPending?'disabled':''}>Preview exact change</button><button id="edit-apply" ${!editorPreview||editorPending?'disabled':''}>Apply this preview</button><button id="edit-completion" ${editorPending?'disabled':''}>Prepare completion review</button><button id="edit-receipts" ${editorPending?'disabled':''}>Read edit receipts</button></div>`;
  html+='<button data-view="queue">Back to build order</button>';
  if(editorPreview)html+=heading("Exact proposed diff",editorPreview.target)+`<pre id="edit-diff">${esc(editorPreview.diff)}</pre><p class="fine">Expected SHA-256: ${esc(editorPreview.before_sha256)} · ${Object.keys(editorPreview.inputs).length} bound sources. Rechecked on apply.</p><details><summary>Complete preview JSON for CLI or review</summary><pre>${esc(JSON.stringify(editorPreview,null,2))}</pre></details>`;
  if(editorResult)html+=heading("Operation result")+`<pre id="edit-result">${esc(JSON.stringify(editorResult,null,2))}</pre>`;
  return html;
}
function restoreEditorSelectors(){for(const id of ["task","before"])if($("edit-"+id))$("edit-"+id).value=editorDraft[id];}
const linesOf=value=>value.split(/\r?\n/).map(v=>v.trim()).filter(Boolean);
async function loadReadiness(){readiness=await api("/api/editor/readiness");}
function decisionOptions(values,current){return values.map(v=>`<option value="${esc(v)}" ${v===current?'selected':''}>${esc(v||"Choose a decision")}</option>`).join("");}
function decisionField(key,label,area=false){const v=decisionDraft[key];return `<label>${esc(label)}${area?`<textarea id="decision-${key}" rows="4" maxlength="16000">${esc(v)}</textarea>`:`<input id="decision-${key}" maxlength="4000" value="${esc(v)}">`}</label>`;}
function decisionSelect(key,label,values){return `<label>${esc(label)}<select id="decision-${key}">${decisionOptions(values,decisionDraft[key])}</select></label>`;}
function decisionHTML(d){
  const taskOptions=current=>d.tasks.map(r=>`<option value="${esc(r.id)}" ${r.id===current?'selected':''}>${esc(r.id+" · "+r.state)}</option>`).join("");
  let html=callout("Your decision: accept these exact bytes for the stated scope, request changes, or defer. A slice can leave obligations open; completing a task cannot. Recording a decision does not authorize any held action. Drafts stay in this tab until it closes.");
  html+=heading("1 · Define the decision")+`<div class="editor-form"><label>Decision task<select id="decision-task">${taskOptions(decisionDraft.task)}</select></label>`+decisionSelect("completion_boundary","Completion boundary",["slice","task"])+decisionField("scope","Exact proposed scope",true)+decisionField("files","Candidate public files · one path per line",true)+`</div><button id="decision-bind" class="primary" ${decisionPending?'disabled':''}>Bind candidate for review</button>`;
  if(decisionPacket)html+=`<section id="decision-prepared" class="decision-card"><h3>Prepared decision · pending</h3><p>${esc(decisionPacket.question)}</p><p><strong>${esc(decisionPacket.scope)}</strong></p><p class="hash">Candidate SHA-256: ${esc(decisionPacket.candidate.sha256)}</p><p>${esc(decisionPacket.omissions)}</p><details><summary>${Object.keys(decisionPacket.candidate.files).length} bound files and full review packet</summary><pre>${esc(JSON.stringify(decisionPacket,null,2))}</pre></details><button id="decision-copy">Copy prepared packet</button></section>`;
  html+=heading("2 · Record an existing human decision")+callout("The builder cannot accept its own work. Accepted receipts require a declared PASS from a different model family. Verify that the actual review covers the displayed candidate hash. This form records caller assertions; it cannot authenticate the human or the review's meaning.",true)+`<div class="editor-form">`+decisionSelect("decision","Human decision",["","accepted","changes_requested","deferred"])+decisionSelect("review_outcome","Existing review outcome",["pending","pass","changes_requested"])+decisionSelect("builder_family","Builder family",["","OpenAI","Anthropic","Google","xAI"])+decisionSelect("reviewer_family","Reviewer family",["","Anthropic","OpenAI","Google","xAI"])+decisionField("review_reference","Public independent review · path#heading")+decisionField("evidence_references","Public evidence references · one path#heading per line",true)+decisionField("human_statement","Public summary of the actual human decision",true)+decisionField("remaining_obligations","Remaining in-scope obligations · one per line",true)+`<label class="editor-check"><input id="decision-human_disposition" type="checkbox" ${decisionDraft.human_disposition?'checked':''}> I am recording an existing human decision for this scope</label></div><button id="decision-preview" ${!decisionPacket||decisionPending?'disabled':''}>Preview receipt append</button>`;
  html+=heading("3 · Check or edit prerequisites")+`<div class="quick-actions"><button id="dependency-check" ${decisionPending?'disabled':''}>Refresh dependency check</button><label>Dependency task<select id="dependency-task">${taskOptions(dependencyTask)}</select></label><button id="dependency-load">Load declared edges</button></div>`;
  if(readiness){const row=readiness.tasks.find(r=>r.id===dependencyTask);html+=`<section class="decision-card"><h3>${esc(dependencyTask)} · ${esc(row?.status)}</h3>${(row?.reasons||[]).map(v=>`<p>${esc(v)}</p>`).join("")}${(row?.warnings||[]).map(v=>callout(v,true)).join("")}${row?.latest_decision?`<p>Latest decision: ${esc(row.latest_decision.id)} · ${esc(row.latest_decision.decision)} · ${esc(row.latest_decision.current_binding)} · ${esc(row.latest_decision.coverage)} · technical/closure eligible: ${esc(row.latest_decision.technical_eligible)}</p>`:"<p>No structured decision for this task. Historical prose is retained separately.</p>"}<details><summary>All task readiness and retained receipts</summary><pre>${esc(JSON.stringify(readiness,null,2))}</pre></details></section>`;}
  if(dependencyEdges!==null){html+=callout("These declarations are reviewed design inputs. Reordering does not satisfy them. Technical prerequisites require accepted task completion; disposition_recorded means only a decision was recorded, including deferral or requested changes. Authorization edges remain held and cannot be removed here.");
    html+=dependencyEdges.map((edge,i)=>{const locked=edge.kind==="authorization", attr=locked?'disabled':'';const select=(key,values)=>`<label>${esc(key)}<select data-edge="${i}" data-key="${key}" ${attr}>${decisionOptions(values,edge[key])}</select></label>`;return `<section class="decision-card"><div class="editor-form">${select("kind",["sequence","technical","authorization"])}<label>requires<input data-edge="${i}" data-key="requires" value="${esc(edge.requires)}" ${attr}></label>${select("condition",["accepted_task","disposition_recorded","explicit_authorization"])}<label>reason<input data-edge="${i}" data-key="reason" value="${esc(edge.reason)}" maxlength="1000" ${attr}></label></div><button data-remove-edge="${i}" ${attr}>Remove edge ${i+1}</button></section>`;}).join("");
    html+=`<div class="editor-form"><label class="editor-check"><input id="dependency-no-prerequisites" type="checkbox" ${dependencyNoPrerequisites?'checked':''}> Explicitly assess no prerequisites</label><label>No-prerequisite reason<input id="dependency-reason" value="${esc(dependencyReason)}" maxlength="1000"></label><label class="editor-check"><input id="dependency-clear" type="checkbox" ${dependencyClear?'checked':''}> Clear an edge-free assessment to unassessed</label></div><p class="hash">Loaded ROADMAP SHA-256: ${esc(dependencyBaseSha)}</p>`;
    html+=`<div class="quick-actions"><button id="dependency-add">Add prerequisite</button><button id="dependency-preview" ${decisionPending?'disabled':''}>Preview dependency change</button></div>`;
  }
  if(decisionPreview)html+=(Object.keys(decisionPreview.semantic_summary||{}).length?heading("Dependency semantic summary")+`<pre>${esc(JSON.stringify(decisionPreview.semantic_summary,null,2))}</pre>`:"")+heading("Exact proposed diff",decisionPreview.target)+`<pre id="decision-diff">${esc(decisionPreview.diff)}</pre><details><summary>Complete preview JSON for manual CLI apply</summary><pre>${esc(JSON.stringify(decisionPreview,null,2))}</pre></details>`;
  html+=`<button id="decision-apply" class="primary" ${!decisionPreview||decisionPending?'disabled':''}>Apply this exact preview</button>`;
  if(decisionResult)html+=heading("Operation result")+`<pre>${esc(JSON.stringify(decisionResult,null,2))}</pre>`;
  return `<fieldset class="decision-controls" ${decisionPending?'disabled':''}>${html}</fieldset>`;
}
function invalidateDecision(unbind=false){decisionPreview=null;if(unbind){decisionPacket=null;decisionId="";if($("decision-prepared"))$("decision-prepared").hidden=true;}if($("decision-apply"))$("decision-apply").disabled=true;if($("decision-preview")&&unbind)$("decision-preview").disabled=true;if($("decision-diff"))$("decision-diff").textContent="Draft changed. Preview again.";}
document.addEventListener("input",event=>{const t=event.target;if(t.id.startsWith("decision-")&&t.matches("input,textarea,select")){const key=t.id.slice(9);decisionDraft[key]=t.type==="checkbox"?t.checked:t.value;invalidateDecision(["task","scope","completion_boundary","files"].includes(key));}if(t.dataset.edge!==undefined){dependencyEdges[Number(t.dataset.edge)][t.dataset.key]=t.value;invalidateDecision();}});
document.addEventListener("input",event=>{
  const t=event.target;
  if(t.id==="dependency-reason"){dependencyReason=t.value;invalidateDecision();}
  if(t.id==="dependency-no-prerequisites"){dependencyNoPrerequisites=t.checked;if(t.checked){dependencyClear=false;if($("dependency-clear"))$("dependency-clear").checked=false;}invalidateDecision();}
  if(t.id==="dependency-clear"){dependencyClear=t.checked;if(t.checked){dependencyNoPrerequisites=false;if($("dependency-no-prerequisites"))$("dependency-no-prerequisites").checked=false;}invalidateDecision();}
});
document.addEventListener("change",event=>{if(event.target.id==="dependency-task"){dependencyTask=event.target.value;dependencyEdges=null;dependencyBaseSha=null;dependencyReason="";dependencyNoPrerequisites=false;dependencyClear=false;invalidateDecision();render();}});
document.addEventListener("click",event=>{
  const id=event.target.id, remove=event.target.dataset.removeEdge;
  if(remove!==undefined){if(dependencyEdges[Number(remove)].kind==="authorization")return;dependencyEdges.splice(Number(remove),1);invalidateDecision();render();return;}
  if(id==="dependency-load"){if(!readiness){status("Refresh the dependency check before loading edges.");return;}dependencyEdges=structuredClone(readiness.dependencies.edges.filter(e=>e.task===dependencyTask));dependencyBaseSha=readiness.inputs["ROADMAP.md"];dependencyReason=readiness.dependencies.no_prerequisite_reasons?.[dependencyTask]||"";dependencyNoPrerequisites=Boolean(dependencyReason);dependencyClear=false;invalidateDecision();render();return;}
  if(id==="dependency-add"){dependencyNoPrerequisites=false;dependencyClear=false;dependencyEdges.push({task:dependencyTask,kind:"sequence",requires:"",condition:"accepted_task",reason:""});invalidateDecision();render();return;}
  if(!["decision-bind","decision-copy","decision-preview","dependency-check","dependency-preview","decision-apply"].includes(id)||decisionPending)return;
  action(async()=>{decisionPending=true;const preview=decisionPreview;render();try{
    if(id==="decision-bind"){decisionPacket=await api("/api/editor/prepare-decision",{task:decisionDraft.task,scope:decisionDraft.scope,completion_boundary:decisionDraft.completion_boundary,files:linesOf(decisionDraft.files)});decisionId="DEC-"+crypto.randomUUID().replaceAll("-","").slice(0,16);decisionPreview=null;status("Candidate bound. No decision or document was written.");}
    else if(id==="decision-copy"){await navigator.clipboard.writeText(JSON.stringify(decisionPacket,null,2));status("Prepared decision packet copied; still pending.");}
    else if(id==="decision-preview"){if(!decisionPacket)throw new Error("Bind the candidate first.");await loadReadiness();const latest=readiness.tasks.find(r=>r.id===decisionDraft.task)?.latest_decision;const {files,...draft}=decisionDraft;decisionPreview=await api("/api/editor/preview",{operation:"decision",...draft,candidate:decisionPacket.candidate,evidence_references:linesOf(draft.evidence_references),remaining_obligations:linesOf(draft.remaining_obligations),receipt_id:decisionId,supersedes:latest?.id||""});decisionResult=null;status("Receipt preview ready. Inspect before applying.");}
    else if(id==="dependency-check"){await loadReadiness();status("Dependencies checked. No queue change or permission granted.");}
    else if(id==="dependency-preview"){decisionPreview=await api("/api/editor/preview",{operation:"dependencies",task:dependencyTask,edges:dependencyEdges,roadmap_sha256:dependencyBaseSha,...(dependencyNoPrerequisites?{assessed_no_prerequisites:{reason:dependencyReason}}:{}),...(dependencyClear?{clear_assessment:true}:{})});decisionResult=null;status("Dependency preview ready. Inspect before applying.");}
    else{if(!preview)throw new Error("Preview first.");decisionResult=await api("/api/editor/apply",preview);decisionPreview=null;decisionPacket=null;decisionId="";await loadReadiness();await refresh(true);status(decisionResult.receipt_error?"Document applied; receipt warning: "+decisionResult.receipt_error:"One document updated. No execution permission granted.");}
  }catch(error){if(id==="decision-apply")decisionPreview=null;throw error;}finally{decisionPending=false;render();}});
});
document.addEventListener("input",event=>{if(event.target.id.startsWith("edit-")&&event.target.matches("input,textarea,select")){const key=event.target.id.slice(5);editorDraft[key]=event.target.type==="checkbox"?event.target.checked:event.target.value;editorPreview=null;if($("edit-apply"))$("edit-apply").disabled=true;if($("edit-diff"))$("edit-diff").textContent="Draft changed. Preview again.";}});
document.addEventListener("change",event=>{
  const id=event.target.id;
  if(!["edit-operation","edit-task","edit-step"].includes(id))return;
  const e=editorDraft;
  editorDraft=orderDraft(snapshot.data,e.operation,e.task,id==="edit-step"?event.target.value:undefined);
  editorPreview=editorResult=null;
  render();
});
document.addEventListener("click",event=>{
  const btn=event.target.closest("[data-order],[data-handback]");
  if(!btn||!snapshot||editorPending)return;
  const {order,parent,child,handback:task}=btn.dataset;
  if(task) {
    const row=snapshot.data.tasks.find(r=>r.id===task);
    action(async()=>{await navigator.clipboard.writeText(handback(snapshot.data,row));status("Copied "+task+" with its roadmap hash.");});
    return;
  }
  editorDraft=orderDraft(snapshot.data,order,parent,child);
  editorPreview=editorResult=null;
  changeView("editor");
});
document.addEventListener("click",event=>{
  const operator=event.target.closest("[data-operator]");
  if(operator){const row=allRows().find(r=>r.id===operator.dataset.operator);if(!row)return;if(row.id.startsWith("operator:lifecycle.")){lifecycleAction=row.id.split(".").pop();lifecycleRequest=lifecycleAction==="verify"&&lifecyclePlan?JSON.stringify({plan:lifecyclePlan},null,2):"{}";lifecycleResult=null;lifecycleFeedback="Read-only operation selected.";changeView("scripts");$("lifecycle-run")?.focus();return;}const operation={"operator:queue.steps":"add_step","operator:queue.move":"move","operator:queue.select":"select","operator:queue.update":"update","operator:document.notes":"document","operator:completion.record":"disposition"}[row.id];if(operation){editorDraft=orderDraft(snapshot.data,operation);editorPreview=editorResult=null;}changeView(row.ui_view);if(row.id==="operator:source.excerpt")status("Select a document or script, then use Read precisely in its details.");return;}
  const id=event.target.id;
  if(!id.startsWith("edit-"))return;
  if(id==="edit-load-action"){editorDraft.next_action=snapshot.data.tasks.find(r=>r.id===editorDraft.task)?.next_action||"";editorPreview=null;render();return;}
  if(id==="edit-load-notes")action(async()=>{const result=await api("/api/search-source?id="+encodeURIComponent(editorDraft.document));const text=result.text||result.source?.text||"";const start="<!-- crucible:workflow-notes:start -->",end="<!-- crucible:workflow-notes:end -->";if(!text.includes(start)||!text.includes(end))throw new Error("Read the document in Documents; the owned block was not available in this response.");editorDraft.text=text.split(start)[1].split(end)[0].trim();editorPreview=null;render();});
  if(!["edit-preview","edit-apply","edit-completion","edit-receipts"].includes(id)||editorPending)return;
  action(async()=>{editorPending=true;const request=editorRequest(),preview=editorPreview;render();
    try {if(id==="edit-preview"){const proposed=await api("/api/editor/preview",request);if(JSON.stringify(request)!==JSON.stringify(editorRequest()))throw new Error("Draft changed. Preview again.");editorPreview=proposed;editorResult=null;status("Preview ready. Inspect the exact diff before applying.");}
    else if(id==="edit-apply"){if(!preview)throw new Error("Preview first.");editorResult=await api("/api/editor/apply",preview);editorPreview=null;await refresh(true);status(editorResult.receipt_error?"Document applied; receipt warning: "+editorResult.receipt_error:"One document updated. External edit receipt saved; no acceptance inferred.");}
    else if(id==="edit-completion")editorResult=await api("/api/editor/completion?task="+encodeURIComponent(editorDraft.task));
    else editorResult=await api("/api/editor/receipts");}
    catch(error){if(id==="edit-apply")editorPreview=null;throw error;}
    finally{editorPending=false;render();}
  });
});
function changeView(next) {
  status();
  $("sort").disabled=next==="queue";
  $("sort").closest("label").hidden=next==="queue";
  view=next; if(location.hash.slice(1)!==next)location.hash=next; setInspector(false); $("sort").value="source"; $("search").value=""; $("unreviewed").checked=false;
  const options={scripts:["Crucible tool","demo / application"],worktrees:["clean","dirty","unavailable"],evidence:["evidence","backup"],tests:["registered","standalone_suites","test"],queue:["active","paused","blocked","closed"],maps:["Owner surface","Generated","History","Proposal","Archived proposal","Supporting document"],docs:["Mapped owner","Supporting document; no owner claim inferred"]}[view]||[];
  $("filter").innerHTML='<option value="">All records</option>'+options.map(v=>`<option>${esc(v)}</option>`).join("");
  if(view==="method")selected="method:taproot";
  if(view==="pact"&&!selected.startsWith("pact:"))selected=snapshot.data.pact.sections[0]?.id||"project:overview";
  render();
  if(view==="decisions"&&!readiness)action(async()=>{await loadReadiness();render();});
  window.scrollTo({top:0,behavior:"instant"});
}
async function action(fn) { try {status();await fn();}catch(error){status(error.message);} }
async function refresh(force=false) {
  if(busy)return;busy=true;$("refresh").disabled=true;
  try { const first=!snapshot; snapshot=await api(`/api/state?notes=1${force?"&refresh=1":""}`); if(!editorDraft||editorDraft.roadmap_sha256!==snapshot.data.queue.sha256){
      editorDraft=orderDraft(snapshot.data);editorPreview=null;readiness=null;
    }
    if(view==="decisions")await loadReadiness(); if(first)changeView(view);else render(); }
  catch(error){status(error.message);}finally{busy=false;$("refresh").disabled=false;}
}
document.addEventListener("click", event=>{
  const target=event.target.closest("[data-view],[data-record]"); if(!target||!snapshot)return;
  if(target.dataset.view)changeView(target.dataset.view); else selectRecord(target.dataset.record);
});
document.addEventListener("keydown",event=>{if(event.target.matches("circle[data-record]")&&["Enter"," "].includes(event.key)){event.preventDefault();selectRecord(event.target.dataset.record);}});
document.addEventListener("change", event=>{if(event.target.id==="pact-section"){selected=event.target.value;render();}});
document.addEventListener("change", event=>{if(event.target.id==="git-repository"){gitRepository=event.target.value;render();}});
document.addEventListener("click", event=>{if(event.target.id==="add-source")action(async()=>{await api("/api/source",{kind:$("source-kind").value,path:$("source-path").value,revision:snapshot.local_revision});await refresh(true);status("Local receipt directory registered. Nothing was copied or backed up.");});});
document.addEventListener("click",event=>{
  const trigger=event.target.closest("[data-unregister]");
  if(trigger)action(async()=>{sourceRemoval=null;const row=snapshot.sources[Number(trigger.dataset.unregister)];sourceRemoval=await api("/api/source/unregister-preview",{kind:row.kind,path:row.path,revision:snapshot.local_revision});render();status("Removal preview ready. Nothing saved.");});
  if(event.target.id==="apply-source-removal"&&sourceRemoval)action(async()=>{const result=await api("/api/source/unregister-apply",sourceRemoval);sourceRemoval=null;await refresh(true);status(`Removed ${result.removed} saved selection(s). Files and notes preserved.`);});
  if(event.target.id==="cancel-source-removal"){sourceRemoval=null;render();}
});
document.addEventListener("click",event=>{
  if(event.target.id==="run-check")action(async()=>{
    const button=event.target;button.disabled=true;
    try {await api("/api/check",{kind:"navigation"});await pollChecks();} finally {button.disabled=false;}
  });
  if(event.target.id==="copy-check")action(async()=>{
    const job=[...(snapshot.checks?.jobs||[])].reverse().find(j=>j.result);
    if(job){await navigator.clipboard.writeText(JSON.stringify(job,null,2));status("Checker result copied with source hashes. Private notes excluded.");}
  });
});
async function pollChecks(){
  clearTimeout(checkTimer);
  try {
    snapshot.checks=await api("/api/checks");
    if(view==="checks")render();
    if(snapshot.checks.jobs.some(j=>["queued","running"].includes(j.status)))checkTimer=setTimeout(pollChecks,500);
  } catch(error){status(error.message);}
}
window.addEventListener("hashchange",()=>{const next=rememberedView();if(next!==view&&snapshot)changeView(next);});
$("copy-address").addEventListener("click",()=>action(async()=>{
  await navigator.clipboard.writeText(location.origin);status("Local application address copied. Open it in your browser while the workbench is running.");
}));
$("refresh").addEventListener("click",()=>refresh(true));
$("search").addEventListener("input",()=>snapshot&&render());
$("filter").addEventListener("change",()=>snapshot&&render());
$("unreviewed").addEventListener("change",()=>snapshot&&render());
$("sort").addEventListener("change",()=>snapshot&&render());
function draftNote(){if(!snapshot)return;const row=current();drafts.set(row.id,{text:$("notes").value,reviewed:$("reviewed").checked,fingerprint:row.fingerprint});$("note-state").textContent="Unsaved draft";}
$("notes").addEventListener("input",draftNote);$("reviewed").addEventListener("change",draftNote);
$("save-note").addEventListener("click",()=>action(async()=>{const row=current();await api("/api/note",{id:row.id,fingerprint:row.fingerprint,text:$("notes").value,reviewed:$("reviewed").checked,revision:snapshot.local_revision});drafts.delete(row.id);await refresh(true);status("Note saved in the external local store.");}));
function openReader(text,row,line=1){
  $("reader-title").textContent=displayTitle(row);$("reader-id").textContent=row.id+(line>1?" · line "+line:"");
  $("reader-text").textContent=text;
  let offset=0;const sections=[];
  for(const line of text.split("\n")){
    if(/^#{1,6}\s+/.test(line))sections.push([offset,line.replace(/^#+\s+/,"")]);
    offset+=line.length+1;
  }
  $("reader-section").innerHTML='<option value="0">Start of source</option>'+sections.map(([position,title])=>'<option value="'+position+'">'+esc(title)+'</option>').join("");
  $("reader-dialog").showModal();$("reader-text").scrollTop=0;
  if(line>1){const offset=text.split("\n").slice(0,line-1).reduce((sum,l)=>sum+l.length+1,0);requestAnimationFrame(()=>jumpReader(offset));}
}
$("inspect").addEventListener("click",()=>action(async()=>{const row=current(),result=await api(`/api/inspect?id=${encodeURIComponent(row.id)}`);$("source-text").textContent=result.text;openReader(result.text,row);}));
$("close-reader").addEventListener("click",()=>$("reader-dialog").close());
function jumpReader(offset){
  const pre=$("reader-text");
  if(offset===0){pre.scrollTop=0;return;}
  if(!pre.firstChild||!Number.isInteger(offset)||offset>=pre.textContent.length)return;
  const range=document.createRange();range.setStart(pre.firstChild,offset);range.setEnd(pre.firstChild,offset+1);
  pre.scrollTop+=range.getBoundingClientRect().top-pre.getBoundingClientRect().top-12;
}
$("reader-section").addEventListener("change",()=>jumpReader(Number($("reader-section").value)));
$("copy").addEventListener("click",()=>action(async()=>{const row=current(),data={schema_version:snapshot.schema_version,name:snapshot.name,observed_at:snapshot.observed_at,scope:snapshot.scope,record:row};if($("copy-notes").checked)data.local_note=noteFor(row);await navigator.clipboard.writeText(JSON.stringify(data,null,2));status("Selected JSON context copied."+(drafts.has(row.id)?" Unsaved drafts are excluded; save first to include changes.":"")+" Review local paths and any included note before sharing.");}));
$("stop").addEventListener("click",()=>action(async()=>{await api("/api/stop",{});$("auto-refresh").checked=false;status("This workbench has stopped. Close this tab or relaunch the application.");}));
$("toggle-inspector").addEventListener("click",()=>snapshot&&setInspector(!inspectorOpen));
$("close-inspector").addEventListener("click",()=>{setInspector(false);$("toggle-inspector").focus();});
$("open-display").addEventListener("click",()=>$("display-dialog").showModal());
$("close-display").addEventListener("click",()=>$("display-dialog").close());
for(const id of ["density","text-size","quiet-background"])$(id).addEventListener("change",saveDisplay);
$("reset-display").addEventListener("click",()=>{applyDisplay({});$("auto-refresh").checked=true;saveDisplay();});
document.addEventListener("keydown",event=>{
  if($("display-dialog").open||$("reader-dialog").open||$("context-dialog").open||$("excerpt-dialog").open)return;
  const editing=event.target.matches("input,textarea,select,[contenteditable]");
  if(event.key==="/"&&!editing&&!$("view-tools").hidden&&!event.ctrlKey&&!event.metaKey&&!event.altKey){event.preventDefault();$("search").focus();}
  if(event.key==="Escape"&&inspectorOpen){setInspector(false);$("toggle-inspector").focus();}
  if((event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==="s"&&event.target.id==="notes"){
    event.preventDefault();$("save-note").click();
  }
});
try { applyDisplay(JSON.parse(localStorage.getItem(preferenceKey)||"{}")||{}); }
catch { applyDisplay({}); }
setInterval(()=>{if($("auto-refresh").checked&&!["activity","editor","decisions"].includes(view)&&!drafts.size&&!$("source-container").open&&!$("reader-dialog").open&&!$("context-dialog").open&&!$("excerpt-dialog").open&&!$("global-query")?.matches(":focus")&&!document.activeElement?.id.startsWith("context-"))refresh(true);},30000);
refresh();

async function runGlobalSearch(){
  globalQuery=$("global-query").value;globalArea=$("global-area").value;globalMatch=$("global-match").value;
  searchResult=await api(`/api/search?q=${encodeURIComponent(globalQuery)}&area=${encodeURIComponent(globalArea)}&match=${globalMatch}`);
  render();
}
document.addEventListener("click",event=>{
  if(event.target.id==="global-submit")action(runGlobalSearch);
  const target=event.target.closest("[data-search-id]");
  if(target)action(async()=>{
    const id=target.dataset.searchId,row=allRows().find(r=>r.id===id);
    const source=await api(`/api/search-source?id=${encodeURIComponent(id)}`);
    const hit=searchResult?.hits.find(h=>h.id===id&&h.line===Number(target.dataset.line));
    if(view==="discovery"&&hit&&hit.sha256!==source.sha256)throw new Error("Source changed. Search again.");
    selectRecord(id);openReader(source.text,row,Number(target.dataset.line));
  });
});
document.addEventListener("input",event=>{if(event.target.id==="global-query")globalQuery=event.target.value;});
document.addEventListener("change",event=>{if(event.target.id==="global-area")globalArea=event.target.value;if(event.target.id==="global-match")globalMatch=event.target.value;});
document.addEventListener("keydown",event=>{if(event.target.id==="global-query"&&event.key==="Enter")action(runGlobalSearch);});
$("relationships").addEventListener("click",()=>action(async()=>{
  const id=current().id;contextPacket=await api(`/api/context?id=${encodeURIComponent(id)}`);
  $("packet-text").textContent=JSON.stringify(contextPacket,null,2);$("context-scope").textContent=contextPacket.scope;
  const edges=contextPacket.relationships, ids=[...new Set(edges.flatMap(e=>[e.from,e.to]))].filter(i=>i!==id).slice(0,8);
  const height=Math.max(110,ids.length*55+25);
  const svg=`<div class="graph-scroll"><svg class="relation-svg" viewBox="0 0 720 ${height}" role="img" aria-label="First eight direct related records"><rect x="5" y="${height/2-25}" width="240" height="50" rx="8"/><text x="16" y="${height/2+4}">${esc(excerpt(id,31))}</text>${ids.map((other,n)=>`<path d="M245 ${height/2} L420 ${30+n*55}"/><rect x="420" y="${5+n*55}" width="290" height="50" rx="8"/><text x="430" y="${34+n*55}">${esc(excerpt(other,38))}</text>`).join("")}</svg></div>`;
  $("context-map").innerHTML=heading(id,contextPacket.relationship_count+" typed links"+(contextPacket.truncated?" · first 160":""))+svg+
    '<div class="row-list">'+edges.map(e=>`<div class="card"><strong>${esc(e.kind)}</strong><p class="fine">${esc(e.from)} → ${esc(e.to)}${e.line?' · source line '+e.line:''}${e.claim?' · '+esc(e.claim):''}</p><button data-neighbor="${esc(e.from===id?e.to:e.from)}">Open related record</button></div>`).join("")+'</div>'+heading("Receipt text mentions","Search aids, not passing results")+
    contextPacket.receipt_text_mentions.map(r=>`<button class="record" data-neighbor="${esc(r.id)}">${esc(r.path)}</button>`).join("");
  $("context-dialog").showModal();
}));
document.addEventListener("click",event=>{const target=event.target.closest("[data-neighbor]");if(target){$("context-dialog").close();selectRecord(target.dataset.neighbor);}});
$("close-context").addEventListener("click",()=>$("context-dialog").close());
$("copy-packet").addEventListener("click",()=>action(async()=>{await navigator.clipboard.writeText($("packet-text").textContent);status("Context packet copied. Private notes excluded.");}));

document.addEventListener("input",event=>{if(event.target.id==="context-focus")contextFocus=event.target.value;if(event.target.id==="context-query")contextQuery=event.target.value;});
document.addEventListener("change",event=>{if(event.target.id==="context-limit")contextLimit=Number(event.target.value);});
document.addEventListener("click",event=>{
  if(event.target.id==="build-packet")action(async()=>{
    const focus=$("context-focus").value,query=$("context-query").value,max=Number($("context-limit").value),button=event.target;
    button.disabled=true;
    try {
      const packet=await api("/api/packet",{id:focus,query,max_chars:max,previous:previousPackets.get(focus)||null});
      contextFocus=focus;contextQuery=query;contextLimit=max;focusedPacket=packet;
      previousPackets.set(focus,{source_bindings:packet.source_bindings});render();
      status("Focused context assembled from current observed sources. Private notes excluded.");
    } finally {if(button.isConnected)button.disabled=false;}
  });
  if(event.target.id==="copy-focused")action(async()=>{await navigator.clipboard.writeText(JSON.stringify(focusedPacket,null,2));status("Focused packet copied. Selectable JSON is also available below.");});
});
$("focused-context").addEventListener("click",()=>{contextFocus=current().id;focusedPacket=null;changeView("buildcontext");});
$("precise-read").addEventListener("click",()=>{
  $("excerpt-id").textContent=current().id;$("excerpt-text").textContent="";$("excerpt-meta").textContent="";$("excerpt-status").textContent="";$("excerpt-dialog").showModal();
});
$("close-excerpt").addEventListener("click",()=>$("excerpt-dialog").close());
$("load-excerpt").addEventListener("click",async()=>{
  const query=new URLSearchParams({id:$("excerpt-id").textContent,max_chars:"12000"}),mode=$("excerpt-mode").value;
  if(mode==="lines"){query.set("start",$("excerpt-start").value);query.set("end",$("excerpt-end").value);}
  else query.set(mode,$("excerpt-selector").value);
  try {
    const result=await api("/api/excerpt?"+query);
    $("excerpt-text").textContent=result.text;$("excerpt-status").textContent="Source excerpt loaded.";
    $("excerpt-meta").textContent=`${result.path} · lines ${result.start_line}–${result.included_end_line}${result.partial_final_line?" (last line partial)":""} · ${result.characters} characters · ${result.omitted_characters} omitted · SHA256 ${result.sha256}. ${result.scope}`;
  } catch(error){$("excerpt-status").textContent=error.message;}
});

document.addEventListener("input",event=>{if(event.target.id==="lifecycle-request"){lifecycleRequest=event.target.value;lifecycleResult=null;lifecycleFeedback="Draft changed; run again to check current inputs.";if($("lifecycle-feedback"))$("lifecycle-feedback").textContent=lifecycleFeedback;}});
document.addEventListener("change",event=>{if(event.target.id==="lifecycle-action"){lifecycleAction=event.target.value;lifecycleResult=null;lifecycleFeedback="Operation changed. Nothing executed.";render();$("lifecycle-action")?.focus();}});
document.addEventListener("click",event=>{
  if(event.target.id==="lifecycle-use-plan"&&lifecyclePlan){lifecycleAction="verify";lifecycleRequest=JSON.stringify({plan:lifecyclePlan},null,2);lifecycleResult=null;lifecycleFeedback="Plan loaded for read-only freshness verification.";render();$("lifecycle-run")?.focus();return;}
  if(event.target.id!=="lifecycle-run"||lifecyclePending)return;
  action(async()=>{lifecyclePending=true;lifecycleResult=null;lifecycleFeedback="Reading bound sources…";render();
    try{lifecycleResult=await api("/api/lifecycle/"+lifecycleAction,{request_text:lifecycleRequest});if(lifecycleResult.operation==="plan")lifecyclePlan=lifecycleResult;lifecycleFeedback=lifecycleResult.status+" — no files written.";status(lifecycleFeedback);}
    catch(error){lifecycleFeedback="Refused: "+error.message;throw error;}
    finally{lifecyclePending=false;render();$("lifecycle-run")?.focus();}
  });
});
