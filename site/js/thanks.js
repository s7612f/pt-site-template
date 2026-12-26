/* The worker redirects here with ?error=... when it would not take the form.
   Set as text, never as HTML, so nothing in the query string can run. */
(function () {
  var msg = new URLSearchParams(location.search).get("error");
  if (!msg) return;
  var box = document.getElementById("error");
  box.textContent = msg.slice(0, 300);
  box.hidden = false;
  document.getElementById("ok").hidden = true;
  document.title = "Not sent";
})();
