/* Reuse the project window without navigating over a pending draft. */
"use strict";
const projectKey = document.querySelector('meta[name="crucible-project"]').content;
const inboxName = "crucibleLocal_" + projectKey;
function openLocalInbox() {
  if (location.pathname === "/inbox") {
    window.name = inboxName;
    window.focus();
    return;
  }
  const target = window.open("", inboxName, "popup,width=980,height=780");
  if (!target) return;
  try {
    if (target.location.href === "about:blank") target.location.replace("/inbox");
    else if (target.location.origin !== location.origin || target.location.pathname !== "/inbox") {
      throw new Error("The original inbox window has moved.");
    }
    target.focus();
  } catch {
    window.alert("The named inbox is no longer on this workbench. Close the old window first.");
  }
}
if (location.pathname === "/inbox") window.name = inboxName;
document.addEventListener("click", event => {
  if (!event.target.closest('a[href="/inbox"]') || event.ctrlKey || event.metaKey || event.shiftKey) return;
  event.preventDefault();
  openLocalInbox();
});
