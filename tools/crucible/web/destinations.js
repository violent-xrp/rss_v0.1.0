/* RSS conversation selection. Changes only the local CL reference. */
"use strict";
(() => {
  const byId = id => document.getElementById(id);
  const dialog = byId("destinations"), content = byId("dest-content");
  const save = byId("dest-save"), reload = byId("dest-refresh"), notice = byId("dest-notice");
  let data, reading = false, saving = false;
  function enable() {
    const selected = content.querySelector("input:checked");
    save.disabled = reading || saving || !data || Boolean(data.blocked) ||
      !selected || selected.value === data.current;
    reload.disabled = reading || saving;
    byId("dest-close").disabled = saving;
  }
  function draw() {
    const rows = data.choices.map(item => {
      const current = item.session === data.current;
      return `<label class="dest-option"><input type="radio" name="cl-thread" value="${esc(item.session)}" ${current ? "checked" : ""}>
        <span><strong>${esc(item.title)}</strong>${current ? "<small>Current</small>" : ""}<code>${esc(item.session)}</code></span></label>`;
    });
    content.innerHTML = `<p class="dest-help">RSS · ${esc(data.workspace)} · Saved Claude Code sessions in the selected profile</p>
      <fieldset><legend>CL · Claude Code</legend>${rows.join("")}</fieldset>
      <div class="dest-route">CX · Codex · Return watcher ${esc(data.watcher)} · ${esc(data.senders.join(" + ") || "No routes")}<code>${esc(data.thread)}</code></div>
      <div class="dest-route">GM · Antigravity · ${data.gm_paused ? "Paused in configuration. Verify watcher scope." : "Managed separately"}</div>
      <div class="dest-step"><strong>CL pickup · ${esc(data.pickup)}</strong>
        <p class="dest-help">Switching saves the CL destination only. Start the tracked task in that conversation to receive new requests. Existing mail and CX return pins stay in place.</p>
        <button id="dest-copy" type="button" ${data.blocked ? "disabled" : ""}>Copy setup for current CL</button></div>`;
    notice.textContent = data.blocked || "Confirm the conversation title and ID before switching.";
    enable();
  }
  async function refreshDestinations(message="") {
    if (reading || saving) return;
    reading = true;
    data = null;
    content.replaceChildren();
    notice.textContent = "Checking saved conversations…";
    enable();
    try {
      data = await api("/api/destinations");
      draw();
      if (message) notice.textContent = message;
    } catch (err) { notice.textContent = err.message; }
    finally { reading = false; enable(); }
  }
  document.addEventListener("click", event => {
    if (event.target.id !== "open-destinations") return;
    dialog.showModal();
    refreshDestinations();
  });
  byId("dest-close").onclick = () => dialog.close();
  dialog.addEventListener("cancel", event => { if (saving) event.preventDefault(); });
  reload.onclick = () => refreshDestinations();
  content.onchange = () => {
    enable();
    if (data && !data.blocked) notice.textContent = save.disabled ?
      "The current destination is selected." : "Saving changes the pickup reference. It sends no message.";
  };
  content.onclick = async event => {
    if (event.target.id !== "dest-copy" || !data || data.blocked || saving || reading) return;
    const session = data.current;
    const setup = "CL · RSS pickup only. Confirm this is Claude Code session "+session+
      " in the RSS Roots worktree. If it matches, start one tracked background task from that root using "+
      "python -I -S -B -X utf8 tools/crucible/cl_inbox_watch.py --session "+session+
      ". No detached shell or scheduled model calls. Report the task ID. On wake, check the exact ID and hash and follow only CR-authorized work. No additional authority is granted.";
    try {
      await navigator.clipboard.writeText(setup);
      notice.textContent = "Setup copied. Paste it in the current CL conversation.";
    } catch { notice.textContent = setup; }
  };
  save.onclick = async () => {
    if (save.disabled || !data) return;
    const session = content.querySelector("input:checked").value;
    saving = true;
    enable();
    content.querySelector("fieldset").disabled = true;
    try {
      const saved = await api("/api/destinations/cl", {session,revision:data.revision});
      saving = false;
      await refreshDestinations("Saved "+saved.title+". Start pickup in that conversation.");
      if (byId("relay-board")) render();
    } catch (err) {
      data = null;
      content.replaceChildren();
      notice.textContent = err.message+" Refresh to verify the current selection.";
    } finally { saving = false; enable(); }
  };
})();
