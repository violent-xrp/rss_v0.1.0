/* Operator controls. A requested pause and observed worker state are separate. */
"use strict";
async function loadControls() {
  const host = $("lane-controls");
  if (!host) return;
  try {
    const data = await api("/api/lanes");
    if (!host.isConnected) return;
    const buttons = [["CL","CL pickup"],["CX","CX returns"],["OL","OL runs"],["GK RSS Team","GK route"]];
    host.innerHTML = '<strong>Operator controls</strong>' + buttons.map(([lane,label]) => {
      const paused = data.paused.includes(lane);
      const blocked = lane==="GK RSS Team" && paused && data.gk_verified !== true;
      return '<button type="button" data-lane="'+lane+'" '+(blocked?"disabled":"")+
        '>'+label+' · '+(blocked?"Off":paused?"Resume":"Pause")+'</button>';
    }).join("") + '<button type="button" data-restart '+(data.supervised?"":"disabled")+
      '>Restart</button><small>OL checks before each run. CL and CX pause requests require updated workers. Older watchers can keep running.</small>';
    host.onclick = async event => {
      const button = event.target.closest("button");
      if (!button || button.disabled) return;
      const lane = button.dataset.lane;
      button.disabled = true;
      try {
        if (lane) {
          const pause = !data.paused.includes(lane);
          await api("/api/lanes", {project:data.project, revision:data.revision, lane, pause});
          status(lane + (pause ? " pause requested." : " pause cleared.") + " Check worker state.");
          await loadControls();
        } else if (confirm("Restart this workbench? Preserve edits first. A running local request may take up to four minutes to finish.")) {
          await api("/api/restart", {});
          $("auto-refresh").checked = false;
          status("Restart requested. Reload when the server is ready.");
        }
      } catch (err) { status(err.message); }
      finally { button.disabled = false; }
    };
  } catch (err) { host.textContent = err.message; }
}
loadControls();
