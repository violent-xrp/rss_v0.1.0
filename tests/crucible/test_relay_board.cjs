// Rendering checks only. No live inbox or delivery calls.
const { test } = require("node:test");
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const vm = require("node:vm");

const source = name => readFileSync(join(__dirname, "../../tools/crucible/web", name), "utf8");
const helpers = source("app.js").split("const plain =")[0];

async function render(data) {
  const el = {};
  const filter = {addEventListener: (_, fn) => { filter.click = scope => fn({target:{dataset:{scope}}}); }};
  const get = id => el[id] ||= {};
  Object.assign(get("relay-board"), {isConnected:true, querySelector:()=>filter});
  const context = {
    document: {getElementById:get, querySelectorAll:()=>[]},
    snapshot: {data:{tasks:[]}},
    api: async path => {
      if (path === "/api/inbox") return {tasks:[], online:false};
      assert.equal(path, "/api/relay-board");
      if (data instanceof Error) throw data;
      return data;
    }
  };
  await vm.runInNewContext(helpers + "\n" + source("board.js") + "\nloadBoard()", context);
  return {el,filter};
}

test("CL-only process, GM pause, safe metadata and mailbox filters", async () => {
  const row = {id:"review", sender:"CL", recipient:"CX", subject:"<img>", task:"work",
    updated:"2026-12-05T00:00:00Z", verdict:"PASS", phase:"acknowledged", cue:"queued"};
  const {el,filter} = await render({
    routes:{CL:{status:"Return executable matches", pickup:"watching", target:{title:"<title>"}},
            GM:{paused:true}}, senders:["CL"], watcher:"running", mode:"normal", thread:"target",
    exchanges:[row, {...row,id:"pending",phase:"reply pending",cue:"held"}]
  });
  assert.match(el["watch-state"].innerHTML, /CL → CX · running.*10 min \(configured\)/);
  assert.match(el["peer-list"].innerHTML, /Pickup · watching.*?/);
  assert.match(el["peer-list"].innerHTML, /Paused in configuration.*Verify watcher scope/);
  assert.doesNotMatch(el["peer-list"].innerHTML, /Excluded from returns/);
  assert.doesNotMatch(el["peer-list"].innerHTML, /<title>/);
  const list = el["relay-list"];
  assert.match(list.innerHTML, /CX acknowledged/);
  assert.match(list.innerHTML, /Cue queued/);
  assert.doesNotMatch(list.innerHTML, /<img>|class="good">PASS/);
  assert.ok(list.innerHTML.indexOf("Cue held") < list.innerHTML.indexOf("Cue queued"));
  filter.click("open");
  assert.doesNotMatch(list.innerHTML, /CX acknowledged/);
  filter.click("all");
  assert.ok(list.innerHTML.indexOf("Cue queued") < list.innerHTML.indexOf("Cue held"));
});

test("GK return binding does not claim direct pickup or delivery", async () => {
  const data = await render({
    routes:{CL:{status:"Return executable matches"}, GM:{paused:true},
      "GK RSS Team":{status:"Return executable matches"}},
    gk_direct:"Held · check RSS destination and Grok Bot executable",
    senders:["CL"], watcher:"running", thread:"target", exchanges:[]
  });
  assert.match(data.el["peer-list"].innerHTML, /Grok Bot.*Held.*Return executable matches/s);
  assert.doesNotMatch(data.el["peer-list"].innerHTML, /delivered|Cursor/i);
});

test("missing configuration and mismatched routes have distinct labels", async () => {
  assert.equal((await render({})).el["watch-state"].textContent, "Desk not connected");
  assert.match((await render(new Error())).el["watch-state"].textContent, /route mismatch/);
});

test("pickup, an unrelated reply and a queued return leave distinct evidence", async () => {
  const board = exchanges => render({
    routes:{CL:{status:"Return executable matches"}, GM:{paused:true}},
    senders:["CL"], watcher:"running", thread:"target", exchanges
  });
  const first = {id:"RSS-R-0041", sender:"CX", recipient:"CL", task:"BUILD-15",
    subject:"Review one", phase:"request pending"};
  const second = {...first, id:"RSS-R-0042", subject:"Review two", phase:"awaiting reply"};
  const mixed = await board([first, second]);
  assert.match(mixed.el["peer-list"].innerHTML, /1 unacknowledged · 1 awaiting reply/);

  const picked = {...first, phase:"awaiting reply"};
  const reply = {...second, sender:"CL", recipient:"CX", phase:"reply pending",
    verdict:"CORRECTIONS", cue:"queued"};
  const overlap = await board([picked, reply]);
  assert.match(overlap.el["peer-list"].innerHTML, /1 awaiting reply/);
  assert.match(overlap.el["peer-list"].innerHTML, /1 reply pending/);
  assert.match(overlap.el["relay-list"].innerHTML, /Cue queued/);
  assert.doesNotMatch(overlap.el["relay-list"].innerHTML, /delivered|CX acknowledged/i);

  const note = {...reply, id:"RSS-N-0001", kind:"peer note", phase:"note pending", verdict:null};
  const returned = await board([{...reply, id:first.id, subject:first.subject},
    {...reply, phase:"acknowledged"}, note]);
  assert.doesNotMatch(returned.el["peer-list"].innerHTML, /awaiting reply|unread/);
  assert.match(returned.el["peer-list"].innerHTML, /1 reply pending · 1 note pending/);
  returned.filter.click("open");
  assert.match(returned.el["relay-list"].innerHTML, /RSS-R-0041/);
  assert.doesNotMatch(returned.el["relay-list"].innerHTML, /RSS-R-0042/);
});

test("route warnings preserve each participant's own open work", async () => {
  const request = (id, recipient, phase) => ({id, sender:"CX", recipient, phase,
    task:"BUILD-15", subject:"Parallel reviews"});
  const {el} = await render({
    routes:{CL:{status:"Return executable changed", pickup:"off"},
            GM:{paused:true}}, senders:["CL"], watcher:"running", thread:"target",
    exchanges:[
      request("R1","CL","request pending"), request("R2","CL","awaiting reply"),
      request("R3","GM","awaiting reply"), request("R4","GM","awaiting reply"),
      request("R5","GK RSS Team","request pending"),
      request("R6","GK RSS Team","superseded")
    ]
  });
  const cards = el["peer-list"].innerHTML.split('<div class="peer">');
  const card = name => cards.find(c => c.includes('class="peer-title">'+name+'<'));
  assert.match(card("CL"), /Return executable changed.*1 unacknowledged · 1 awaiting reply.*Pickup · off/s);
  assert.match(card("GM"), /Paused in configuration.*2 awaiting reply.*Verify watcher scope/s);
  assert.match(card("GK RSS Team"), /Unconfigured.*1 unacknowledged.*Mailbox only · pickup unverified/s);
  assert.match(card("CX"), /Inbox clear/);
});

test("peer notes disclose attribution and authority in the rendered row", async()=>{
  const {el}=await render({routes:{CL:{status:"offline"},GM:{paused:true}},senders:[],
    thread:"target", watcher:"off", exchanges:[{id:"RSS-N-0001", sender:"CL",recipient:"CX",
    subject:"Discussion", task:"BUILD-15", phase:"note pending",kind:"peer note"}]});
  assert.match(el["relay-list"].innerHTML,/peer note .*declared sender .*no authority/);
});
