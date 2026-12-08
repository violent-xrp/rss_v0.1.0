/* Sigil Crucible · RSS relay overview. AGPLv3. Reads never cue or acknowledge. */
"use strict";
let boardScope = "recent";
function boardShell() {
  return `<section id="relay-board" aria-labelledby="relay-title">
    <div class="relay-top"><h2 id="relay-title">Relay board</h2><div id="watch-state" role="status">Reading local routes…</div>
      <button type="button" id="open-destinations" aria-haspopup="dialog">Destinations</button></div>
    <div id="lane-controls"></div>
    <div class="peers" id="peer-list"></div>
    <div class="relay-toolbar"><div class="relay-filter" aria-label="Filter relay history">
      <button data-scope="recent">Pending first</button><button data-scope="open">Pending</button><button data-scope="all">All</button>
    </div><span id="board-time"></span></div>
    <div id="relay-list"></div><div id="relay-binding"></div>
  </section>`;
}
function peer(name, app, state, note, tone, link) {
  const body = `<span class="peer-title">${esc(name)}<span>${esc(app)}</span></span>
    <strong class="peer-state ${tone}">${esc(state)}</strong><span class="peer-foot">${esc(note)}</span>`;
  return link ? `<a class="peer" href="/inbox">${body}</a>` : `<div class="peer">${body}</div>`;
}
function isOpen(r) {
  return ["request pending","reply pending","awaiting reply","note pending"].includes(r.phase);
}
function pendingSummary(rows) {
  const count = phase => rows.filter(r => r.phase === phase).length;
  const requests = count("request pending"), picked = count("awaiting reply");
  const replies = count("reply pending"), notes = count("note pending");
  return [
    requests && requests+" unacknowledged",
    picked && picked+" awaiting reply",
    replies && replies+(replies === 1 ? " reply pending" : " replies pending"),
    notes && notes+(notes === 1 ? " note pending" : " notes pending")
  ].filter(Boolean).join(" · ");
}
function boardRows(data) {
  const all = data.exchanges;
  const pending = all.filter(isOpen);
  const rows = boardScope === "all" ? all : boardScope === "open" ? pending :
    [...pending, ...all.filter(r=>!isOpen(r))].slice(0,5);
  for (const btn of document.querySelectorAll("#relay-board [data-scope]")) {
    btn.setAttribute("aria-pressed", String(boardScope === btn.dataset.scope));
    if (btn.dataset.scope === "open") btn.textContent = "Pending · " + pending.length;
  }
  $("relay-list").innerHTML = rows.map(r=>{
    const date = new Date(r.updated);
    const stamp = Number.isFinite(date.getTime()) ? date.toLocaleString(undefined, {month:"short",day:"numeric",hour:"numeric",minute:"2-digit"}) : "Time unknown";
    const tone = r.verdict === "PASS" ? "" : r.verdict || isOpen(r) ? "wait" : "";
    const phase = r.phase === "acknowledged" ? "CX acknowledged" : r.phase;
    const cue = r.cue ? `<small class="${r.cue === "held" ? "wait" : ""}">${esc(r.cue === "no receipt" ? "No cue receipt" : "Cue " + r.cue)}</small>` : "";
    const route = `<span class="relay-path">${esc(r.sender)} <i aria-label="to">→</i> ${esc(r.recipient)}</span>`;
    const task = snapshot.data.tasks.some(t=>t.id===r.task)
      ? `<button class="relay-work" data-record="${esc(r.task)}">${esc(r.task)}</button>` : esc(r.task);
    return `<div class="exchange"><div>${route}<small>${esc(r.id)}${r.kind === "peer note" ? " · peer note · declared sender · no authority" : ""}</small></div>
      <div class="relay-copy"><strong>${esc(r.subject)}</strong><small>${task} · ${esc(stamp)}</small></div>
      <div class="relay-state"><strong class="${tone}">${esc(r.verdict || phase)}</strong>${r.verdict ? "<small>"+esc(phase)+"</small>" : ""}${cue}</div></div>`;
  }).join("") || '<p class="relay-empty">No relays in this view.</p>';
}
async function loadBoard() {
  const panel = $("relay-board");
  if (!panel) return;
  if (typeof loadControls === "function") loadControls();
  const [desk, inbox] = await Promise.allSettled([api("/api/relay-board"),api("/api/inbox")]);
  if (!panel.isConnected) return;
  const data = desk.value, local = inbox.value;
  const tasks = local?.tasks || [];
  const working = tasks.filter(t=>["waiting","running"].includes(t.state)).length;
  const held = tasks.filter(t=>["held","unknown"].includes(t.state)).length;
  const drafts = tasks.filter(t=>t.state==="draft").length;
  const localCard = peer("OL · RSS Local ↗", "Ollama", !local ? "Unavailable" : local.paused ? "Runs paused" : working ? working+" submitted" : local.online ? "Shared model" : "Offline",
    !local ? "Open inbox" : held ? held+" held · Open inbox" : drafts+(drafts===1 ? " draft" : " drafts")+" · Open inbox", held ? "wait" : local?.online ? "good" : "", true);
  $("board-time").textContent = "Read " + new Date().toLocaleTimeString();
  if (!data?.routes) {
    $("watch-state").textContent = desk.status === "rejected" ? "Desk unavailable or route mismatch" : "Desk not connected";
    $("peer-list").innerHTML = localCard;
    $("relay-list").textContent = "Relay activity unknown. Refresh after checking the RSS Desk.";
    panel.querySelector(".relay-filter").hidden = true;
    return;
  }
  const running = data.watcher === "running";
  const scope = data.senders?.length ? data.senders.join(" + ")+" → CX" : "Return watcher";
  const interval = {normal:"10 min", speed:"30 sec"}[data.mode];
  $("watch-state").innerHTML = `<span class="watch-badge ${running?"good":"wait"}">${esc(scope)} · ${esc(data.watcher)}</span> ${interval ? esc(interval)+" (configured)" : ""}`;
  const pendingFor = name => data.exchanges.filter(r=>r.recipient===name && isOpen(r));
  const withPending = (summary, detail) => [summary, detail].filter(Boolean).join(" · ");
  const cx = pendingFor("CX");
  const cards = [peer("CX","Codex",pendingSummary(cx) || "Inbox clear", "Return thread · "+data.thread.slice(0,8),cx.length?"wait":"good")];
  for (const [name, app] of [["CL","Claude"],["GM","Antigravity"]]) {
    const route = data.routes[name], pending = pendingFor(name);
    const summary = pendingSummary(pending);
    if (route.paused) {
      cards.push(peer(name,app,"Paused in configuration",withPending(summary,"Verify watcher scope"),"wait"));
      continue;
    }
    const bound = route.status === "Return executable matches";
    const pickup = name === "CL" ? "Pickup · "+(route.pickup || "unconfigured") : "";
    const state = !bound ? route.status : summary || pickup || "No open requests";
    const detail = name === "GM" ? route.conversation?.title || "IDE thread unconfirmed" :
      [route.target?.title, pending.length || !bound ? pickup : ""].filter(Boolean).join(" · ");
    cards.push(peer(name,app,state,bound ? detail : withPending(summary,detail),!bound || pending.length ? "wait" :
      name === "CL" ? (route.pickup === "watching" ? "good" : "wait") : ""));
  }
  const gk = data.routes["GK RSS Team"];
  const gkSummary = pendingSummary(pendingFor("GK RSS Team"));
  const gkState = data.gk_direct || "Unconfigured";
  const gkReturn = gk?.status || "Mailbox only · pickup unverified";
  cards.push(peer("GK RSS Team","Grok Bot",gkState,
    withPending(gkSummary,gkReturn),gkSummary || gkState.startsWith("Held") ? "wait" : ""));
  $("peer-list").innerHTML = cards.join("") + localCard;
  const gm = data.routes.GM.conversation, cl = data.routes.CL.target;
  $("relay-binding").innerHTML = `<details><summary>Thread references &amp; delivery limits</summary>
    <p>${esc(scope)} · <code>${esc(data.thread)}</code></p>
    <p>GM · ${data.routes.GM.paused ? "Paused in configuration. Verify watcher scope." : gm ? esc(gm.title)+" · <code>"+esc(gm.id)+"</code>" : "No verified IDE binding"}</p>
    <p>CL · ${cl ? esc(cl.title)+" · <code>"+esc(cl.session)+"</code>" : "No selected Claude session"}</p>
    <p>The return watcher only cues CX. CL checks its inbox every 45 seconds in a separate background task. A fresh heartbeat confirms the local process. Verify the Claude window separately. After reading and acknowledging each batch, CL rearms its tracked task.</p>
    <p>Running means the process identity and configured pins match. Rows show mailbox status and cue receipts. A queued cue still needs confirmation in the destination chat. CX acknowledgement and reviewer PASS do not grant human approval.</p></details>`;
  panel.querySelector(".relay-filter").addEventListener("click", event=>{
    if (event.target.dataset.scope) { boardScope = event.target.dataset.scope; boardRows(data); }
  });
  boardRows(data);
}
