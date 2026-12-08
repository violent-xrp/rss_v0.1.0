/* Read-only RSS activity. Deliberately separate observations from inventory. */
const activityTabs = {running:"Running", tests:"Tests", scripts:"Scripts", services:"Services", history:"History"};
let runTab="running", runQuery="", runSuite="", runTimer, runRequest=0;
function activityGroups(rows) {
  const past=new Set(["ended","completed","failed"]);
  const current=rows.filter(r=>!past.has(r.state));
  return {
    running:current.filter(r=>["running","watching"].includes(r.state)),
    tests:current.filter(r=>["test","checker"].includes(r.kind)),
    scripts:current.filter(r=>["script","generator"].includes(r.kind)),
    services:current.filter(r=>["watcher","server"].includes(r.kind)),
    history:rows.filter(r=>past.has(r.state))
  };
}
function activityShell() {
  return `<section class="runs" aria-label="Project activity">
    <div class="run-head"><span id="run-time" role="status">Reading local activity…</span>
    <button id="run-refresh">Refresh activity</button></div>
    <div class="run-tabs" id="run-tabs" role="group" aria-label="Activity views"></div>
    <div class="run-filters"><input type="search" id="run-query" aria-label="Search activity" placeholder="Find a path, worker, PID or test" value="${esc(runQuery)}">
    <select id="run-suite" aria-label="Filter test suite" hidden>${["","Crucible","Kernel","Taproot","unclassified"].map(v=>`<option value="${v}" ${v===runSuite?"selected":""}>${v||"All suites"}</option>`).join("")}</select></div>
    <div id="run-warnings"></div><div id="run-rows"></div>
    <p class="fine">Local RSS records, checker jobs and visible Windows launches with explicit project paths. Relative, short or unregistered runs can be missed. History covers recorded runs and this session’s checks. A missing record cannot prove inactivity.</p>
  </section>`;
}
function runDate(value) {
  if(!value)return "";
  const d=new Date(value);
  return Number.isNaN(d.getTime())?"Time unknown":d.toLocaleString();
}
function activityRow(r) {
  const title=esc(r.label), running=["running","watching"].includes(r.state);
  const who=[r.owner,r.app,r.source].filter(Boolean).map(esc).join(" · ");
  const meta=[r.pid?"PID "+r.pid:"",r.port?"Port "+r.port:"",r.suite,r.head?.slice(0,8),r.started?runDate(r.started):"",
              r.ended?"Ended "+runDate(r.ended):"",r.exit!=null?"Exit "+r.exit:"",
              r.tests!=null?r.tests+" tests reported":""].filter(Boolean).map(esc);
  return `<article class="run-row"><div class="run-head"><strong>${title}</strong>${badge(r.state,running?"live":"")}</div>
    <div class="run-meta">${[esc(r.kind),...meta].join(" · ")}</div>
    <code>${esc(r.worktree)}</code>${r.location?`<code>${esc(r.location)}</code>`:""}
    <div class="fine">${who}</div>${r.detail?`<div class="fine">${esc(r.detail)}</div>`:""}
    ${r.run_id?`<small>Run ${esc(r.run_id)}</small>`:""}</article>`;
}
function inventoryFor(tab, items) {
  return items.filter(r=>tab==="tests" ? r.category==="test"||r.path.startsWith("tests/") :
    tab==="scripts" && r.category!=="test" && !r.path.startsWith("tests/") && r.category!=="kernel module");
}
function drawActivity(data) {
  const groups=activityGroups(data.rows);
  $("run-tabs").innerHTML=Object.entries(activityTabs).map(([id,label])=>
    `<button data-run-tab="${id}" aria-pressed="${runTab===id}">${label} <span>${groups[id].length}</span></button>`).join("");
  $("run-time").textContent="Checked "+runDate(data.observed)+" · "+data.root.split(/[\\/]/).pop();
  $("run-warnings").innerHTML=data.warnings.map(w=>callout(w,true)).join("");
  $("run-suite").hidden=runTab!=="tests";
  const matches=r=>JSON.stringify(r).toLowerCase().includes(runQuery.toLowerCase().trim());
  const rows=groups[runTab].filter(r=>matches(r)&&(runTab!=="tests"||!runSuite||r.suite===runSuite));
  const labels={running:"Confirmed running",services:"Servers and watchers",tests:"Tests and checker jobs",scripts:"Script and generator runs",history:"Recorded history"};
  let html=heading(labels[runTab],rows.length+" shown");
  if(!rows.length) html+='<p class="empty">No matching observations in this view.</p>';
  html+=rows.map(activityRow).join("");
  if(runTab==="history"&&data.omitted_history)html+=callout(data.omitted_history+" older ledger entries omitted.");
  if(["tests","scripts"].includes(runTab)) {
    const isTest=runTab==="tests";
    const catalog=inventoryFor(runTab,snapshot.data.scripts.items).filter(r=>matches(r.path));
    if(snapshot.data.scripts.errors?.length)html+=callout("Some files could not be indexed. See Tools & scripts for details.",true);
    html+=heading(isTest?"Test files in this checkout":"Scripts in this checkout","Source inventory · independent of runs");
    html+='<p class="fine">Select a path for source details. The suite filter applies to run records.</p>';
    const sets=new Map();
    for(const row of catalog) {
      const folder=row.path.includes("/")?row.path.slice(0,row.path.lastIndexOf("/")):"Project root";
      if(!sets.has(folder))sets.set(folder,[]);
      sets.get(folder).push(row);
    }
    for(const [folder,items] of sets){
      html+=`<details data-run-folder="${esc(folder)}" ${runQuery?"open":""}><summary>${esc(folder)} · ${items.length}</summary>`+
        items.map(r=>`<button class="run-file" data-record="${esc(r.id)}">${esc(r.path)}</button>`).join("")+"</details>";
    }
    html+=`<div class="quick-actions"><button data-view="${runTab}">${isTest?"Proofs & tests":"Tools & scripts"}</button><button data-view="checks">Checker details</button></div>`;
  }
  const expanded=new Set([...$("run-rows").querySelectorAll("details[open]")].map(el=>el.dataset.runFolder));
  $("run-rows").innerHTML=html;
  for(const el of $("run-rows").querySelectorAll("details"))if(expanded.has(el.dataset.runFolder))el.open=true;
}
function mountActivity() {
  const host=$("run-rows");
  let data=null;
  clearTimeout(runTimer);
  const load=async()=>{
    const ticket=++runRequest;
    if(!host.isConnected)return;
    clearTimeout(runTimer);
    $("run-refresh").disabled=true;
    try {
      const result=await api("/api/activity");
      if(!host.isConnected||ticket!==runRequest)return;
      data=result;
      drawActivity(result);
    } catch(error) {
      if(!host.isConnected||ticket!==runRequest)return;
      data=null;host.innerHTML="";$("run-tabs").innerHTML="";
      $("run-time").textContent="Activity unavailable";
      $("run-warnings").innerHTML=callout(error.message,true);
    } finally {
      if(host.isConnected&&ticket===runRequest) {
        $("run-refresh").disabled=false;
        const tick=()=>{
          if(!host.isConnected||ticket!==runRequest)return;
          if($("auto-refresh").checked&&!document.hidden)load();
          else runTimer=setTimeout(tick,30000);
        };
        runTimer=setTimeout(tick,30000);
      }
    }
  };
  $("run-refresh").onclick=load;
  $("run-tabs").onclick=e=>{
    const key=e.target.closest("[data-run-tab]")?.dataset.runTab;
    if(data&&Object.hasOwn(activityTabs,key)){runTab=key;drawActivity(data);}
  };
  $("run-query").oninput=e=>{runQuery=e.target.value;if(data)drawActivity(data);};
  $("run-suite").onchange=e=>{runSuite=e.target.value;if(data)drawActivity(data);};
  load();
}
