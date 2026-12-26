/* {{SITE_NAME}} — the whole back end.
 *
 * Serves the static site, takes the two forms, and shows you what came in.
 *
 *   POST /api/enquiry   both forms post here. Stored in KV, then emailed.
 *   GET  /admin         the submissions, newest first.
 *   GET  /admin/<id>    one submission in full.
 *
 * Everything else falls through to the static files.
 *
 * /admin is behind HTTP Basic auth against the ADMIN_KEY secret. The key is
 * deliberately NOT a query parameter: these pages carry whatever people wrote
 * in the forms, and a key in the URL ends up in browser history, in
 * screenshots, and in any link that gets pasted somewhere by accident. Any
 * username works; the password is the key.
 *
 * A submission emails you through Cloudflare Email Routing's send_email
 * binding, so there is no third party mail provider and no API key. The email
 * is a nudge, not a copy of the submission: it carries a name, which form it
 * was, and the first line of what they want, then a link to /admin. Anything
 * sensitive stays behind the login rather than sitting in an inbox and in
 * every backup of that inbox.
 *
 * Mail is best effort. If sending throws, the submission is already in KV and
 * the person still gets their thank you page. Losing a notification is
 * annoying; losing someone's fifteen minutes of typing is not acceptable.
 *
 * Set-up, bindings and secrets: see AGENTS.md at the root of this template.
 */
import { EmailMessage } from "cloudflare:email";

const MAX_BODY = 64 * 1024;       // a long intake is about 8 KB of text
const MAX_FIELD = 4000;           // longer than any maxlength on the forms
const RATE_MAX = 5;               // submissions
const RATE_WINDOW = 3600;         // per hour, per IP

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    // Typing the domain into a phone browser usually tries http first.
    // Send it to https before anything else happens, so the form pages and
    // the Strict-Transport-Security header are never reached over plain http.
    // url.protocol is not reliable here: in wrangler dev the worker is handed
    // the production hostname over http, so trusting it would send the live
    // site into a redirect loop. Cloudflare states the visitor's real scheme
    // in CF-Visitor, with X-Forwarded-Proto as the fallback. When neither is
    // present (local dev) nothing is redirected.
    if (visitorScheme(request) === "http") {
      url.protocol = "https:";
      return Response.redirect(url.toString(), 301);
    }

    // One canonical host. www sends people to the apex, keeping the path.
    if (url.hostname === "www.{{DOMAIN}}") {
      url.hostname = "{{DOMAIN}}";
      return Response.redirect(url.toString(), 301);
    }

    if (url.pathname === "/api/enquiry") {
      if (request.method !== "POST") return new Response("Method not allowed", { status: 405 });
      return handleEnquiry(request, env, url);
    }

    if (url.pathname === "/admin" || url.pathname.startsWith("/admin/")) {
      return handleAdmin(request, env, url);
    }

    return env.ASSETS.fetch(request);
  }
};

// The scheme the visitor actually used, as Cloudflare reports it.
// "" when it cannot be determined, which means do nothing.
function visitorScheme(request) {
  const cf = request.headers.get("CF-Visitor");
  if (cf) {
    try {
      const scheme = JSON.parse(cf).scheme;
      if (scheme === "http" || scheme === "https") return scheme;
    } catch { /* malformed header, fall through */ }
  }
  const fwd = (request.headers.get("X-Forwarded-Proto") || "").split(",")[0].trim();
  return fwd === "http" || fwd === "https" ? fwd : "";
}

/* ---------------------------------------------------------------- intake */

async function handleEnquiry(request, env, url) {
  const ip = request.headers.get("CF-Connecting-IP") || "unknown";

  // Rate limit, per IP per hour. Only submissions that are actually stored
  // count against it, so someone who mistypes their email five times is not
  // locked out of their own enquiry for an hour.
  const rateKey = `rate:${ip}:${Math.floor(Date.now() / 1000 / RATE_WINDOW)}`;
  const seen = parseInt((await env.ENQUIRIES.get(rateKey)) || "0", 10);
  if (seen >= RATE_MAX) {
    return fail(url, "That is a lot of messages from one connection. Give it an hour, or just email me.");
  }

  // Read the body, capped.
  let form;
  try {
    // Checked before reading, so an oversized body is refused instead of being
    // pulled into memory first. The length check after it still stands: a
    // request can arrive chunked with no Content-Length at all.
    const declared = parseInt(request.headers.get("Content-Length") || "0", 10);
    if (declared > MAX_BODY) return fail(url, "That was too long to send. Email it to me instead.");
    const raw = await request.text();
    if (raw.length > MAX_BODY) return fail(url, "That was too long to send. Email it to me instead.");
    form = new URLSearchParams(raw);
  } catch {
    return fail(url, "Something went wrong reading that. Try again, or email me.");
  }

  // Honeypot. Bots fill every field; people never see this one.
  // Pretend it worked so they do not learn anything.
  if ((form.get("website") || "").trim() !== "") {
    return Response.redirect(new URL("/thanks.html", url), 303);
  }

  const data = {};
  for (const [k, v] of form.entries()) {
    if (k === "website") continue;
    const val = String(v).slice(0, MAX_FIELD).trim();
    if (val) data[k] = val;
  }

  if (!data.name || !data.email) return fail(url, "I need at least a name and an email.");
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.email)) return fail(url, "That email address does not look right.");
  if (data.consent !== "yes") return fail(url, "I need the tick box at the end before I can store this.");

  const kind = data.form === "intake" ? "intake" : "enquiry";
  const now = new Date();
  // Key sorts newest-last in KV's lexical list, so we reverse on read.
  const id = `sub:${now.toISOString()}:${crypto.randomUUID().slice(0, 8)}`;

  const record = {
    id,
    kind,
    received: now.toISOString(),
    name: data.name,
    email: data.email,
    ip,
    country: request.headers.get("CF-IPCountry") || "",
    answers: data
  };

  await env.ENQUIRIES.put(id, JSON.stringify(record), {
    metadata: { kind, name: data.name, email: data.email, received: record.received }
  });
  await env.ENQUIRIES.put(rateKey, String(seen + 1), { expirationTtl: RATE_WINDOW * 2 });

  // Deliberately after the put, and deliberately swallowed: the submission is
  // saved by this point and nothing below may cost the person their answers.
  try {
    await notify(env, record, url.origin);
  } catch (err) {
    console.error("notification failed, submission is still stored:", err);
  }

  return Response.redirect(new URL("/thanks.html", url), 303);
}

function fail(url, message) {
  const to = new URL("/thanks.html", url);
  to.searchParams.set("error", message);
  return Response.redirect(to, 303);
}

/* ------------------------------------------------------------------ mail */

/* The sender has to be an address on a zone in this Cloudflare account. It
   does not need a mailbox behind it and nobody ever reads replies to it,
   because Reply-To below points at the person who filled the form.
   The recipient must be a VERIFIED destination address in Email Routing, and
   must match destination_address in wrangler.jsonc, or send() throws. */
const NOTIFY_FROM = "forms@{{DOMAIN}}";
const NOTIFY_TO = "{{EMAIL}}";

async function notify(env, record, origin) {
  if (!env.NOTIFY) return;                      // binding absent, e.g. local dev

  const long = record.kind === "intake";
  const name = headerSafe(record.name, 80) || "Someone";
  const subject = `${long ? "Intake" : "Enquiry"}: ${name}`;

  // Only enough to decide whether to open it now or later. Deliberately not
  // the whole submission: see the note at the top of the file.
  const goal = oneLine(record.answers && record.answers.goal, 400);
  const body = [
    `${long ? "Long intake form" : "Short enquiry form"}, ${record.received}`,
    "",
    `Name:  ${oneLine(record.name, 120)}`,
    `Email: ${oneLine(record.email, 160)}`,
    record.answers && record.answers.phone ? `Phone: ${oneLine(record.answers.phone, 60)}` : null,
    "",
    goal ? `What they want:\n${goal}` : "They did not write a goal.",
    "",
    "Read it in full:",
    `${origin}/admin`,
    "",
    "Reply to this email to answer them directly."
  ].filter(v => v !== null).join("\r\n");

  const headers = [
    `From: {{SHORT_NAME}} forms <${NOTIFY_FROM}>`,
    `To: ${NOTIFY_TO}`,
    validEmail(record.email) ? `Reply-To: ${headerSafe(record.email, 160)}` : null,
    `Subject: ${encodeHeader(subject)}`,
    `Message-ID: <${crypto.randomUUID()}@{{DOMAIN}}>`,
    `Date: ${new Date().toUTCString()}`,
    "MIME-Version: 1.0",
    'Content-Type: text/plain; charset="utf-8"',
    "Content-Transfer-Encoding: base64"
  ].filter(v => v !== null).join("\r\n");

  const raw = `${headers}\r\n\r\n${b64(body)}\r\n`;
  await env.NOTIFY.send(new EmailMessage(NOTIFY_FROM, NOTIFY_TO, raw));
}

/* A bare CR or LF inside a header value starts a new header, which is how a
   stranger's name in a form becomes an extra Bcc. They are stripped, not
   escaped. Tabs go too, because a leading tab folds a header onto the one
   before it. */
function headerSafe(value, max) {
  return String(value == null ? "" : value).replace(/[\r\n\t]+/g, " ").slice(0, max).trim();
}

function oneLine(value, max) {
  return String(value == null ? "" : value).replace(/\s+/g, " ").slice(0, max).trim();
}

function validEmail(value) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(value || ""));
}

/* Anything non-ASCII in a subject has to be encoded or it arrives as mojibake,
   and a name with an accent in it is not an edge case. */
function encodeHeader(text) {
  return /^[\x20-\x7E]*$/.test(text) ? text : `=?UTF-8?B?${b64(text)}?=`;
}

function b64(text) {
  const bytes = new TextEncoder().encode(text);
  let bin = "";
  for (const byte of bytes) bin += String.fromCharCode(byte);
  return btoa(bin);
}

/* ----------------------------------------------------------------- admin */

async function handleAdmin(request, env, url) {
  if (!env.ADMIN_KEY || !timingSafeEqual(basicAuthPassword(request), env.ADMIN_KEY)) {
    return new Response("Unauthorized", {
      status: 401,
      headers: {
        "WWW-Authenticate": 'Basic realm="{{SITE_NAME}} admin", charset="UTF-8"',
        "cache-control": "no-store",
        "x-robots-tag": "noindex, nofollow"
      }
    });
  }

  const single = url.pathname.startsWith("/admin/") ? decodeURIComponent(url.pathname.slice(7)) : null;

  if (single) {
    if (!single.startsWith("sub:")) return new Response("Not found", { status: 404 });
    const raw = await env.ENQUIRIES.get(single);
    if (!raw) return new Response("Not found", { status: 404 });
    return html(renderOne(JSON.parse(raw)));
  }

  /* KV lists keys lexically, and these keys start with the timestamp, so the
     newest submission is at the END of the list. One list() with a limit would
     therefore return the OLDEST page and silently hide every recent enquiry,
     which is the worst way for this page to fail: it would look like nobody
     had been in touch. Read the whole prefix, then reverse. The page cap is
     20,000 keys, which is years of submissions. */
  const rows = [];
  let cursor;
  for (let page = 0; page < 20; page++) {
    const list = await env.ENQUIRIES.list({ prefix: "sub:", limit: 1000, cursor });
    rows.push(...list.keys);
    if (list.list_complete) break;
    cursor = list.cursor;
  }
  rows.reverse();
  return html(renderList(rows));
}

// Password half of an Authorization: Basic header. Any username is accepted.
function basicAuthPassword(request) {
  const auth = request.headers.get("Authorization") || "";
  if (!auth.startsWith("Basic ")) return "";
  try {
    const decoded = atob(auth.slice(6));
    const i = decoded.indexOf(":");
    return i === -1 ? "" : decoded.slice(i + 1);
  } catch {
    return "";
  }
}

/* The address came from a stranger's form. The validator allows ? and &,
   which in a mailto URL start the header fields, so an address like
   a@b.com?bcc=them@example.com turns a click on this link into a prefilled
   email to somebody else. Percent-encoding the address closes that: it is a
   recipient here, never a query string. */
function mailto(address) {
  const value = String(address == null ? "" : address);
  return value ? `mailto:${encodeURIComponent(value)}` : "";
}

function renderList(rows) {
  const shown = rows.slice(0, 300);
  const body = rows.length === 0
    ? "<p>Nothing yet.</p>"
    : `<table>
        <tr><th>When</th><th>Form</th><th>Name</th><th>Email</th></tr>
        ${shown.map(k => {
          const m = k.metadata || {};
          return `<tr>
            <td><a href="/admin/${encodeURIComponent(k.name)}">${esc(fmtDate(m.received))}</a></td>
            <td>${esc(m.kind || "")}</td>
            <td>${esc(m.name || "")}</td>
            <td><a href="${esc(mailto(m.email))}">${esc(m.email || "")}</a></td>
          </tr>`;
        }).join("")}
      </table>`;
  const note = rows.length > shown.length
    ? `${rows.length} stored, showing the newest ${shown.length}.`
    : `${rows.length} stored. Newest first.`;
  return page("Enquiries", `<h1>Enquiries</h1><p class="fine">${note}</p>${body}`);
}

function renderOne(rec) {
  const skip = new Set(["form", "consent"]);
  const fields = Object.entries(rec.answers)
    .filter(([k]) => !skip.has(k))
    .map(([k, v]) => `<tr><th>${esc(label(k))}</th><td><pre>${esc(v)}</pre></td></tr>`)
    .join("");
  return page(`${rec.name} — ${rec.kind}`, `
    <p class="fine"><a href="/admin">Back to all</a></p>
    <h1>${esc(rec.name)}</h1>
    <p class="fine">${esc(rec.kind)} form &middot; ${esc(fmtDate(rec.received))} &middot;
       <a href="${esc(mailto(rec.email))}">${esc(rec.email)}</a>
       ${rec.country ? "&middot; " + esc(rec.country) : ""}</p>
    <table>${fields}</table>`);
}

/* Field names become column headings. Anything not in this map is title-cased
   with underscores turned into spaces, so "why_now" reads as "Why now" without
   being listed. Only add entries here for names that come out wrong, such as
   abbreviations or jargon. */
function label(k) {
  const names = {
    // why_now: "Why now",
    // dob: "Date of birth",
  };
  if (names[k]) return names[k];
  return k.charAt(0).toUpperCase() + k.slice(1).replace(/_/g, " ");
}

function page(title, inner) {
  return `<!doctype html><html lang="en"><head>
    <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <meta name="robots" content="noindex,nofollow">
    <title>${esc(title)}</title>
    <link rel="stylesheet" href="/css/site.css">
    </head><body><main class="wide admin">${inner}</main></body></html>`;
}

function html(s) {
  return new Response(s, {
    headers: {
      "content-type": "text/html; charset=utf-8",
      "cache-control": "no-store",
      "x-robots-tag": "noindex, nofollow"
    }
  });
}

function fmtDate(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  // Your timezone and date format, not the visitor's: these pages are only
  // ever read by you.
  return d.toLocaleString("en-GB", { timeZone: "Europe/London", dateStyle: "medium", timeStyle: "short" });
}

function esc(s) {
  return String(s == null ? "" : s)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

// Constant time as far as it matters. Length is allowed to leak.
function timingSafeEqual(a, b) {
  if (typeof a !== "string" || typeof b !== "string") return false;
  if (a.length !== b.length) return false;
  let out = 0;
  for (let i = 0; i < a.length; i++) out |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return out === 0;
}
