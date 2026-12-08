"use strict";
const el = id => document.getElementById(id);
const token = document.querySelector('meta[name="crucible-token"]').content;
const labelFor = state => ({waiting:"Waiting for a turn", running:"At Ollama", queued:"Ready to run"})[state] || state;
const bytes = text => new TextEncoder().encode(text).length;
let state, selected = "", outstanding = false, timer;
const drafts = new Map();
async function api(payload) {
  if (payload && !state) throw new Error("Refresh needed before posting.");
  const res = await fetch("/api/inbox" + (payload ? "" : "?id=" + encodeURIComponent(selected)), {
    method: payload ? "POST" : "GET",
    headers: {"X-Crucible-Token": token, "Content-Type": "application/json"},
    body: payload ? JSON.stringify({...payload, project: state.project}) : undefined
  });
  const data = await res.json();
  if (res.status === 403 && data.error === "missing or invalid workbench token") {
    throw new Error("Workbench restarted - reload. Copy any unsaved draft first.");
  }
  if (!res.ok) throw new Error(data.error || "Request unavailable");
  return data;
}
function change(id) {
  drafts.set(selected, el("text").value);
  selected = id;
  el("text").value = drafts.get(id) || "";
  count();
}
function count() {
  const n = bytes(el("text").value);
  el("size").textContent = n.toLocaleString() + " / 5,500 bytes";
  el("text").setCustomValidity(n > 5500 ? "Shorten this excerpt." : "");
  el("subject").setCustomValidity(!selected && bytes(el("subject").value) > 120 ? "Use at most 120 UTF-8 bytes for the subject." : "");
}
function draw() {
  const task = state.tasks.find(t => t.id === selected);
  if (selected && !task) {
    change("");
    throw new Error("Thread unavailable. Refresh or choose a different task.");
  }
  el("workspace").textContent = state.project;
  el("engine").textContent = [state.online ? "Shared Ollama" : "Shared Ollama or model unavailable", state.model, "127.0.0.1:" + state.port].join("  ·  ");
  el("engine").className = state.online ? "online" : "";
  el("threads").replaceChildren();
  el("tasks").replaceChildren();
  if (!state.tasks.length) el("tasks").textContent = "No tasks yet. Each new task has its own history.";
  for (const item of state.tasks) {
    const btn = document.createElement("button"), tag = document.createElement("span");
    btn.textContent = item.title;
    tag.textContent = labelFor(item.state) + " · " + item.kind + " · " + item.id.slice(0,8);
    btn.append(tag);
    btn.classList.toggle("current", item.id === selected);
    btn.onclick = () => update(null, item.id);
    el(item.kind === "thread" ? "threads" : "tasks").append(btn);
  }
  el("title").textContent = task?.title || "New task";
  el("detail").textContent = task ? [task.kind, labelFor(task.state), new Date(task.updated).toLocaleString(),
    task.error, task.state === "unknown" ? "Previous run unconfirmed. No automatic retry." : ""].filter(Boolean).join(" · ")
    : "Queue a private RSS task, then choose Run selected.";
  el("run").hidden = !["queued", "held"].includes(task?.state);
  el("run").disabled = !state.online || Boolean(state.paused);
  if (state.paused) el("notice").textContent = "OL paused or controls unavailable. Unsent tasks stay queued.";
  el("run").textContent = state.tasks.some(t => ["running","waiting"].includes(t.state)) ? "Queue selected run" : "Run selected";
  el("fields").hidden = Boolean(task);
  el("subject").required = !task;
  el("subject").disabled = Boolean(task);
  el("compose").hidden = Boolean(task && task.state !== "draft");
  el("queue").textContent = task ? "Queue follow-up" : "Queue task";
  el("prompt").textContent = task ? "Follow up in this thread" : "Material for this task";
  el("history").replaceChildren();
  for (const message of state.thread || []) {
    const card = document.createElement("section"), label = document.createElement("small"), p = document.createElement("p");
    card.className = message.role === "user" ? "message" : "message answer";
    label.textContent = message.role === "user" ? "RSS INPUT" : "RSS LOCAL · DRAFT";
    p.textContent = message.content;
    card.append(label, p);
    el("history").append(card);
  }
  el("history").scrollTop = el("history").scrollHeight;
}
async function update(action=null, next=selected) {
  if (outstanding) return;
  outstanding = true;
  clearTimeout(timer);
  el("notice").textContent = action ? "Working…" : "";
  el("compose").inert = true;
  try {
    if (next !== selected) change(next);
    if (action) {
      const result = await api(action);
      if (["queue", "follow"].includes(action.op)) {
        el("text").value = "";
        if (action.op === "queue") el("subject").value = "";
        change(result.id);
      }
    }
    state = await api();
    draw();
    if (state.tasks.some(t => ["running","waiting"].includes(t.state))) timer = setTimeout(() => update(), 2200);
  } catch (err) {
    el("notice").textContent = err.message;
    if (!action || (next && !selected)) {
      el("run").hidden = true;
      el("compose").hidden = true;
      el("history").replaceChildren();
      el("title").textContent = "Refresh needed";
    }
  } finally {
    outstanding = false;
    el("compose").inert = false;
  }
}
el("refresh").onclick = () => update();
el("desk").ontoggle = async () => {
  if (!el("desk").open) return;
  const area = el("routes");
  area.textContent = "Checking saved routes…";
  try {
    const response = await fetch("/api/relay-reference", {headers: {"X-Crucible-Token":token}});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error);
    area.textContent = Object.keys(data).length ? "Reference only · live delivery unverified" : "No RSS Desk configured.";
    for (const [name, info] of Object.entries(data)) {
      const row = document.createElement("p"), gm = info.conversation;
      if (info.paused) {
        row.textContent = name + " · Paused in configuration. Verify watcher scope.";
        area.append(row);
        continue;
      }
      row.textContent = [name + " → CX", info.status, "Last acknowledged: " + (info.last || "none"),
        gm ? "Antigravity IDE · " + gm.title + "\n" + gm.id + "\nParent trajectory\n" + gm.parent :
          name === "GM" ? "IDE binding unconfirmed" : ""].join("\n");
      area.append(row);
    }
  } catch (err) { area.textContent = err.message; }
};
el("fresh").onclick = () => { el("kind").value = "question"; return update(null, ""); };
el("chat").onclick = () => {
  const existing = state?.tasks.find(t => t.kind === "thread");
  if (existing) return update(null, existing.id);
  if ((el("text").value || el("subject").value) && !selected) {
    el("notice").textContent = "Queue or clear your new task before starting a thread.";
    return;
  }
  el("kind").value = "thread";
  el("subject").value = "RSS conversation";
  return update(null, "");
};
el("pop").onclick = () => openLocalInbox();
el("run").onclick = () => update({op:"run", id:selected});
if (typeof window !== "undefined") window.addEventListener("beforeunload", event => {
  if (el("text").value || el("subject").value || [...drafts.values()].some(Boolean)) {
    event.preventDefault();
    event.returnValue = true;
  }
});
el("text").oninput = count;
el("subject").oninput = count;
el("compose").onsubmit = event => {
  event.preventDefault();
  const text = el("text").value;
  return update(selected ? {op:"follow", id:selected, text}
    : {op:"queue", title:el("subject").value, kind:el("kind").value, text});
};
update();
