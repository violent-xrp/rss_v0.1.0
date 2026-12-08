const test = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const path = require("node:path");
const data = {
  queue:{sha256:"1".repeat(64),assessed:[],edges:[]},
  tasks:[
    {id:"BUILD-12",project_key:"RSS/BUILD-12",rank:1,title:"Queue",state:"active",workstream:"Crucible",
     evidence:"unreviewed",next_action:"Inspect",steps:[{id:"BUILD-12.3",scope:"<read>",phase:"building",owner:"CX",check:"Look"}]},
    {id:"KERNEL-03",rank:2,state:"paused",workstream:"Kernel"},
    {id:"BUILD-16",rank:3,state:"paused",workstream:"Crucible"},
    {id:"DOCS-04",rank:null,state:"closed"}
  ]
};
function setup(keep=()=>true) {
  const context=vm.createContext({esc:x=>String(x??"").replaceAll("<","&lt;"), plain:String,
    filtered:rows=>rows.filter(keep),list:rows=>rows.map(r=>r.id).join(","),badge:x=>x,
    $:()=>({value:""}),callout:String});
  vm.runInContext(fs.readFileSync(path.join(__dirname,"../../tools/crucible/web/queue.js"),"utf8"),context);
  return context;
}
test("interleaved workstreams retain global order and rank when filtered",()=>{
  const text=setup().queueHTML(data);
  assert.ok(text.indexOf("KERNEL-03")>0 && text.indexOf("KERNEL-03")<text.indexOf("BUILD-16"));
  assert.ok(text.includes("BUILD-12.3") && text.includes("&lt;read>") && !text.includes("<read>"));
  assert.ok(text.indexOf("DOCS-04")>text.indexOf("Disposition history"));
  const filtered=setup(r=>r.id==="BUILD-16").queueHTML(data);
  assert.match(filtered,/q-rank">03</);
  assert.doesNotMatch(filtered,/KERNEL-03/);
});
test("row actions bind the displayed version and retain the actual child",()=>{
  const c=setup(), draft=c.orderDraft(data,"edit_step","BUILD-12","BUILD-12.3");
  const request=c.queueRequest(draft);
  assert.equal(request.step,"BUILD-12.3");
  assert.equal(request.scope,"<read>");
  assert.equal(request.roadmap_sha256,data.queue.sha256);
  assert.equal(c.orderDraft(data).task,"BUILD-12");
  assert.equal(c.orderDraft(data,"move","KERNEL-03").before,"BUILD-12");
  assert.equal(c.orderDraft(data,"add_step","BUILD-12").scope,"");
});
test("handoff discloses missing assessment, digest and truncation",()=>{
  const c=setup();
  const text=c.handback(data,data.tasks[0]);
  for(const item of ["RSS/BUILD-12","BUILD-12.3","unassessed",data.queue.sha256])assert.ok(text.includes(item));
  const long=c.handback(data,{...data.tasks[0],next_action:"x".repeat(5000)});
  assert.ok(long.length<=4000 && long.includes("More in ROADMAP.md"));
});
test("phase and owner stay declared and retired steps cannot anchor moves",()=>{
  const c=setup(), d=structuredClone(data), row=d.tasks[0];
  row.steps.unshift({...row.steps[0],id:"BUILD-12.1",phase:"retired"});
  for (const text of [c.handback(d,row),c.queueHTML(d)]) {
    assert.match(text,/Declared phase: building/);
    assert.match(text,/Declared owner: CX/);
  }
  assert.doesNotMatch(c.queueHTML(d),/data-order="move_step"/);
  row.steps.push({...row.steps[1],id:"BUILD-12.5"});
  const draft=c.orderDraft(d,"move_step",row.id,"BUILD-12.3");
  assert.equal(draft.step_anchor,"BUILD-12.5");
  assert.doesNotMatch(c.queueFields(d,draft),/BUILD-12\.1/);
  assert.match(c.queueHTML(d),/data-order="move_step"/);
});
test("reserved IDs appear as searchable references without task controls",()=>{
  const c=setup(()=>false);
  c.$=id=>({value:id==="search"?"build-13":""});
  const html=c.queueHTML({...data,queue:{...data.queue,mentions:[
    {id:"BUILD-13",line:20,excerpt:"Reserved proposal"}, {id:"BUILD-18",line:30,excerpt:"Unrelated"}
  ]}});
  assert.match(html,/IDs outside the build order · 1/);
  assert.match(html,/line 20/);
  assert.doesNotMatch(html,/data-parent="BUILD-13"|BUILD-18/);
});
