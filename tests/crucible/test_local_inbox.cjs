// Run the real inbox UI against a minimal document and local response stubs.
const {test} = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const path = require("node:path");
const script = fs.readFileSync(path.join(__dirname, "../../tools/crucible/web/inbox.js"), "utf8");

async function page() {
  const nodes = {}, requests = [];
  const widget = () => ({value:"", textContent:"", children:[], classList:{toggle(){}},
    setCustomValidity(error){this.error=error;}, append(...items){this.children.push(...items);},
    replaceChildren(){this.children=[];}});
  const get = name => nodes[name] ||= widget();
  const data = {online:true,project:"RSS-test",tasks:[{id:"key",state:"queued",title:"Task"},
    {id:"work",state:"running",title:"In progress"}]};
  const context = {document:{getElementById:get,querySelector:()=>({content:"test"}),createElement:widget},
    TextEncoder,clearTimeout(){},setTimeout(){},fetch:async(url,options)=>{
      requests.push([url,options]);
      return {ok:true,json:async()=>url==="/api/relay-reference" ? {GM:{paused:true}} : data};
    }};
  await vm.runInNewContext(script,context);
  return {get,requests,data};
}

test("UTF-8 title budget only applies to new tasks", async()=>{
  const {get}=await page();
  const title=get("subject");
  title.value="é".repeat(60);
  title.oninput();
  assert.equal(title.error,"");
  title.value+="a";
  title.oninput();
  assert.match(title.error,/120/);
  await get("tasks").children[0].onclick();
  assert.equal(title.error,"");
  assert.equal(title.disabled,true);
  assert.equal(get("run").textContent,"Queue selected run");
  await get("fresh").onclick();
  assert.match(title.error,/120/);
});

test("missing thread clears selection and refresh uses empty ID", async()=>{
  const {get,requests,data}=await page();
  await get("tasks").children[0].onclick();
  data.tasks=[];
  await get("refresh").onclick();
  assert.match(get("notice").textContent,/unavailable/);
  await get("refresh").onclick();
  assert.equal(requests.at(-1)[0],"/api/inbox?id=");
  assert.equal(get("title").textContent,"New task");
  assert.ok(requests.every(([,opts])=>opts.headers["X-Crucible-Token"]==="test"));
});

test("a partial route list still shows its configured status", async()=>{
  const {get}=await page();
  get("desk").open=true;
  await get("desk").ontoggle();
  assert.match(get("routes").textContent,/Reference only/);
  assert.equal(get("routes").children[0].textContent,"GM · Paused in configuration. Verify watcher scope.");
});
