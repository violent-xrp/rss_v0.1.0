// Window reuse and refresh checks with no browser or provider calls.
const test = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const source = name => require("fs").readFileSync(require("path").join(__dirname,"../../tools/crucible/web",name),"utf8");

test("sidebar and board reuse the project window without navigating a draft",()=>{
  let click, focus=0, opened=0;
  const location={origin:"http://127.0.0.1:9000",pathname:"/"};
  const child={focus(){focus++;},location:{href:"about:blank",replace(path){
    opened++;
    Object.assign(this,{href:location.origin+path,origin:location.origin,pathname:path});
  }}};
  const context={location,window:{open(url,name){
    assert.equal(name,"crucibleLocal_RSS-a");
    assert.equal(url,"");
    return child;
  }},document:{querySelector:()=>({content:"RSS-a"}),addEventListener:(_,fn)=>click=fn}};
  vm.runInNewContext(source("inbox-window.js"),context);
  for (const file of ["index.html","board.js"]) {
    assert.match(source(file),/href="\/inbox">/);
    click({target:{closest:()=>true},preventDefault(){}});
  }
  assert.equal(focus,2);
  assert.equal(opened,1);
  assert.match(source("inbox.js"),/onclick = \(\) => openLocalInbox\(\)/);
});

test("expired token stops refresh and never repeats a submitted write",async()=>{
  const src=source("app.js");
  const request=src.slice(src.indexOf("async function api("),src.indexOf("function status("));
  let calls=0;
  const box={checked:true};
  const context={token:"stale",$:()=>box,fetch:async()=>{
    calls++;
    return {status:403,ok:false,json:async()=>({error:"missing or invalid workbench token"})};
  }};
  await assert.rejects(vm.runInNewContext(request+'\napi("/api/note",{})',context),/Workbench restarted - reload/);
  assert.equal(calls,1);
  assert.equal(box.checked,false);
});
