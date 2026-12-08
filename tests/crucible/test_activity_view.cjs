const test=require("node:test"), assert=require("node:assert/strict");
const vm=require("node:vm"), fs=require("node:fs"), path=require("node:path");
const mod=vm.createContext({esc:x=>String(x??"").replaceAll("<","&lt;"),badge:x=>x});
vm.runInContext(fs.readFileSync(path.join(__dirname,"../../tools/crucible/web/activity.js"),"utf8"),mod);
test("active, unverified and historical observations stay distinct",()=>{
 const rows=[["test","running"],["watcher","stale"],["server","running"],["checker","queued"],
             ["test","ended"],["generator","unknown"],["watcher","watching"],["checker","failed"]];
 const groups=mod.activityGroups(rows.map(([kind,state])=>({kind,state})));
 assert.equal(groups.running.length,3);
 assert.equal(groups.tests.length,2);
 assert.equal(groups.services.length,3);
 assert.equal(groups.scripts.length,1);
 assert.equal(groups.history.length,2);
});
test("inventory includes test files without counting them as runs",()=>{
 const items=[{path:"tests/crucible/check.cjs"},{path:"src/rss/kernel.py",category:"kernel module"},{path:"tools/run.py"}];
 assert.equal(mod.inventoryFor("tests",items)[0].path,"tests/crucible/check.cjs");
 assert.equal(mod.inventoryFor("scripts",items).length,1);
 assert.equal(mod.inventoryFor("running",items).length,0);
});
test("row escapes labels and shows reported zeroes without asserting success",()=>{
 const html=mod.activityRow({state:"ended",label:"<img>",kind:"test",tests:0,exit:0,worktree:"Roots"});
 assert.ok(!html.includes("<img>") && html.includes("Exit 0") && html.includes("0 tests reported") && !/passed/i.test(html));
});
