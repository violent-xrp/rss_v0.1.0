// RSS queue views. Keep rank, selected work and review evidence independent.
function orderDraft(d, operation="update", task, step) {
  const live=d.tasks.filter(r=>r.state!=="closed");
  const row=live.find(r=>r.id===task)||live.find(r=>r.state==="active")||live[0];
  const children=(row?.steps||[]).filter(s=>s.phase!=="retired");
  const item=children.find(s=>s.id===step)||children[0];
  return {operation, task:row?.id||"", before:live.find(r=>r.id!==row?.id)?.id||"",
    roadmap_sha256:d.queue.sha256, state:"paused", next_action:"", document:"docs/SIGIL_CRUCIBLE.md",
    text:"", title:"", reference:"", step:item?.id||"", phase:item?.phase||"proposed", owner:item?.owner||"—",
    scope:operation==="edit_step"?item?.scope||"":"", check:operation==="edit_step"?item?.check||"":"",
    step_anchor:children.find(s=>s.id!==item?.id)?.id||""};
}
function queueRequest(e) {
  const req={operation:e.operation,task:e.task,roadmap_sha256:e.roadmap_sha256};
  switch(e.operation) {
    case "add_task": return {...req,title:e.title,next_action:e.next_action,reference:e.reference};
    case "add_step": return {...req,scope:e.scope,check:e.check};
    case "edit_step": return {...req,step:e.step,phase:e.phase,owner:e.owner,scope:e.scope,check:e.check};
    case "move_step": return {...req,step:e.step,before:e.step_anchor};
    default: return req;
  }
}
function queueFields(d,e,field) {
  const row=d.tasks.find(r=>r.id===e.task), steps=row?.steps||[];
  const select=(key,title,values)=>`<label>${title}<select id="edit-${key}">${values.map(v=>
    `<option value="${esc(v)}" ${e[key]===v?"selected":""}>${esc(v)}</option>`).join("")}</select></label>`;
  if(e.operation==="add_task")return callout("Use the selected row’s ID family and workstream. Preview shows the next available ID. New work starts paused and unreviewed.")+
    field("title","Task title",e.title)+field("next_action","Next action",e.next_action)+field("reference","Detail owner · path such as docs/TESTING.md",e.reference);
  if(!e.operation.endsWith("_step"))return "";
  let html="";
  if(e.operation!=="add_step") {
    if(!steps.some(s=>s.phase!=="retired"))return callout("Add a step to this task first.",true);
    html+=select("step","Step",steps.filter(s=>s.phase!=="retired").map(s=>s.id));
  }
  if(e.operation==="move_step") {
    const anchors=steps.filter(s=>s.phase!=="retired"&&s.id!==e.step).map(s=>s.id);
    return html+(anchors.length?select("step_anchor","Place before",anchors):callout("Moving a step requires two live steps.",true));
  }
  if(e.operation==="edit_step")html+=select("phase","Progress · declared",d.queue.phases)+field("owner","Owner · declared",e.owner);
  return html+field("scope","Requirement",e.scope,true)+field("check","How to check it",e.check,true);
}
function declaredFor(q,id) {
  if(q.error)return "Dependency check unavailable · "+q.error;
  if(!q.assessed?.includes(id))return "Dependencies unassessed";
  const edges=q.edges.filter(edge=>edge.task===id);
  return edges.length?edges.map(edge=>[edge.kind,edge.requires,edge.condition,edge.reason].filter(Boolean).join(" · ")).join("\n"):"No prerequisites declared";
}
function handback(d,row) {
  const lines=[row.project_key+" · "+row.title, "Rank "+(row.rank??"history")+" · "+row.state+" · "+row.evidence,
    "Roadmap SHA-256: "+d.queue.sha256,
    "Next: "+plain(row.next_action),declaredFor(d.queue,row.id),"Source: "+row.source,
    ...(row.steps||[]).map(s=>[s.id,"Declared phase: "+s.phase,"Declared owner: "+s.owner,s.scope,s.check].join(" · "))];
  const text=lines.join("\n");
  return text.length>4000?text.slice(0,3940)+"\n… More in ROADMAP.md.":text;
}
function queueHTML(d, expanded=new Set()) {
  const pending=d.tasks.filter(r=>r.state!=="closed"), closed=d.tasks.filter(r=>r.state==="closed");
  const visible=filtered(pending), active=pending.find(r=>r.state==="active");
  const edit=(op,id,label,child="")=>`<button data-order="${op}" data-parent="${esc(id)}" data-child="${esc(child)}">${label}</button>`;
  const query=$("search").value.toLowerCase();
  const mentions=(d.queue.mentions||[]).filter(m=>!query||("rss/"+m.id+" "+m.excerpt).toLowerCase().includes(query));
  const otherIDs=mentions.length&&!$("filter").value&&!$("unreviewed").checked?
    `<details class="q-mentions" ${query?"open":""}><summary>IDs outside the build order · ${mentions.length}</summary>
    <p class="fine">References in ROADMAP.md include proposals and past work. No priority or status inferred.</p>
    ${mentions.map(m=>`<div class="q-step"><div><strong>${esc(m.id)}</strong><p>${esc(plain(m.excerpt))}</p></div>
    <button data-record="ROADMAP.md">ROADMAP.md · line ${esc(m.line)}</button></div>`).join("")}</details>`:"";
  const cards=visible.map(r=>{
    const steps=r.steps||[], id=r.id;
    const movable=steps.filter(s=>s.phase!=="retired").length>1;
    const stepHTML=steps.map(s=>`<div class="q-step"><div><strong>${esc(s.id)}</strong> ${badge("Declared phase: "+s.phase)} <span class="fine">Declared owner: ${esc(s.owner)}</span>
      <p>${esc(s.scope)}</p><div class="fine">Check · ${esc(s.check)}</div></div>
      <div class="q-actions">${s.phase==="retired"?"":edit("edit_step",id,"Edit",s.id)+(movable?edit("move_step",id,"Move",s.id):"")}</div></div>`).join("");
    const open=expanded.has(id)||query&&steps.some(s=>JSON.stringify(s).toLowerCase().includes(query));
    return `<details class="q-task" data-work="${esc(id)}" ${open?"open":""}><summary>
      <span class="q-rank">${String(r.rank).padStart(2,"0")}</span>
      <span class="q-title"><span class="q-id">${esc(id)} · ${esc(r.workstream)}${steps.length?" · "+steps.length+" steps":""}</span>
      <strong>${esc(r.title)}</strong></span>${badge(r.state,r.state)}</summary>
      <div class="q-body"><div class="q-actions">${badge(r.evidence)}<span class="fine">${esc(r.project_key)}</span></div>
      <p>${esc(plain(r.next_action))}</p><div class="fine q-deps">${esc(declaredFor(d.queue,id))}</div>
      <div class="q-actions">${edit("update",id,"Edit action")}${edit("move",id,"Move task")}
      ${r.state==="paused"?edit("select",id,"Select work"):""}${edit("add_step",id,"+ Step")}
      <button data-record="${esc(id)}">Sources &amp; notes</button><button data-handback="${esc(id)}">Copy handoff</button></div>
      ${stepHTML}</div></details>`;
  }).join("");
  return `<div class="q-top"><div><div class="eyebrow">RSS / ROADMAP.md</div>
      <span class="fine">${visible.length} of ${pending.length} open · ${active?esc(active.id)+" selected":"No work selected"}</span></div>
      <div class="q-actions">${pending.length?edit("add_task",active?.id||pending[0].id,"+ Task"):""}
      <button data-view="decisions">Dependencies</button><button data-view="checks">Check queue</button>
      <button data-record="ROADMAP.md">Source</button></div></div>

      ${cards||(!otherIDs?callout("No open work matches these filters."):"")}${otherIDs}
      <details ${$("filter").value==="closed"||query&&filtered(closed).length?"open":""}><summary>Disposition history · ${closed.length}</summary>${list(closed)}</details>`;
}
