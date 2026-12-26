# AGENTS.md — read this first

You are setting up a personal training website for the person you are talking
to. This folder is a working copy of a site that is already live, with the
owner's name, photos and words taken out.

**Do not start editing files yet.** The build is twenty minutes of work. The
reason most PT sites do not get enquiries is not the build, it is that nobody
decided who the site is talking to. So the order is: ask, then write, then
deploy.

Two things have to be true at the end:

1. **The forms work.** Someone fills one in, it is stored, and she gets an
   email about it. Tested end to end, not assumed.
2. **The positioning is right.** The page speaks to the people she actually
   wants to train, in a way that gets them to start.

Everything else is decoration.

---

## How to run this

**First question, before anything else: is anyone else doing the words?**

Ask her straight:

> Is someone helping you with the positioning, the messaging, or the Instagram
> side? If so I will build everything around what they give you rather than
> write my own version.

If the answer is yes, that settles it. Go to Section 0 and do not run the
interview. Two people writing a brand voice in parallel produces two voices,
and hers is the one that has to live on the site and on Instagram at the same
time.

If the answer is no, offer the choice:

> I can either ask you about your business properly, about fifteen minutes of
> questions, or just take the basics and get it live. The questions make a
> better site. Which do you want?

- Someone else is on the positioning → **Section 0**.
- She wants the questions → **Section 1**.
- She wants it quick, or does not pick → **Section 2**. Do not push.
- She starts answering in detail unprompted → you are in Section 1 already.

**If she has no logo or colours**, that is `DESIGN.md`, a separate guide in
this folder. It builds a palette, a wordmark, a favicon and a share card from a
font file and three scripts in `tools/`, with no design software and no image
generation. Do it after the words are settled. If she mentions the design at
any point, or says "look at the design bit", read `DESIGN.md` and start there.

**Ask in small batches** wherever you are asking anything. Three or four
questions a message. Nobody fills in a wall of questions in a chat window, and
the useful answers come from the follow-ups.

---

## 0. Somebody else is doing the positioning

This is the most likely case and the easiest to get wrong. Your job is to be
ready for their words, not to produce your own set first.

**Do not** write sample copy "to show her the shape", run the interview in
Section 1 "just to help", or fill the placeholders with your best guess and say
she can swap it later. Draft copy on a live page is very hard to argue with,
and it quietly becomes the thing nobody got round to changing.

What to do instead:

1. Ask what is coming and roughly when. A headline? A full page? Instagram
   bio and captions as well? Written, or a voice note?
2. Ask for anything already settled. Even one agreed sentence is worth more
   than a page of yours.
3. Build everything that does not depend on the words. The Cloudflare set-up
   from Section 4 onwards is most of the work and none of it needs copy: the
   domain, the forms, storage, the notification email, the admin page, the
   deploy. Do that now and test it.
4. Leave the `{{PLACEHOLDERS}}` in the pages. They are obviously unfinished,
   which is the point. Do not deploy to the live domain with placeholders on
   it; keep it to `wrangler dev` until the words land.
5. Tell her what you will need and in what shape, so whoever is writing knows
   the slots. Not a form to fill in, just a list:
   - a headline, one sentence
   - two short paragraphs introducing her
   - three paragraphs on how she works
   - a line about what someone gets back from the long form
   - a one line description for the share card and search results

When the copy arrives, **use it as written**. Fix a typo. Do not improve it,
tighten it, or make it consistent with the other sections. If something will
not fit a slot, say which slot and why, and ask for a shorter version rather
than cutting it yourself.

If you genuinely think a line will not work on the page, say so once, in one
sentence, and then do what she says.

If the words are slow and she wants something up, put the site live with the
forms working and the copy sections removed rather than filled in. A short
honest page that takes enquiries beats a full page of writing nobody approved.

## 1. The full version

Only if nobody else is doing the words. Her answers become the copy. Where she says something well, use her words
rather than your own: a real sentence from her beats a polished one from you,
every time.

### Who she trains

1. Who are your clients at the moment? Describe two or three real ones, not a
   type. What do they do, roughly how old, what did they come to you for?
2. Who do you actually want more of? Is that the same as the people you have?
3. Who is not a good fit for you? Who would you rather send elsewhere?
4. What do people usually come to you for, in their own words rather than in
   training terms? ("I want to feel like myself again" is the kind of answer
   this question is after.)

### What they are thinking when they land on the page

This is the set that makes the difference. Push a bit harder here.

5. Someone finds your site. What has just happened in their life that made
   them look? Was it a photo, a birthday, a doctor, a breakup, a wedding?
6. What are they afraid of? Not about training, about getting in touch.
   Looking stupid, being judged, wasting money, being sold to, being shouted
   at, being too far gone?
7. What do they wrongly assume about working with a PT, that you spend your
   first session undoing?
8. What makes someone hesitate and not message you, even though they wanted
   to?
9. When someone does get in touch, what do they say first? What is the
   opening line of a typical message?

### Her, and the offer

10. Why do your clients stay? Ask one of them if you are not sure. The answer
    is usually not the thing a trainer thinks it is.
11. What do you actually sell: sessions, blocks, online programmes, a mix?
    What does it cost? Is there flexibility, and who gets it?
12. Where do you train people, and what is the smallest and largest commitment
    someone can make?
13. What do you want someone to do on this page: fill in the long form, send a
    short enquiry, or message you? Only one of those can be the main thing.
14. Is there anything you do not want on the site? A price, a photo, a claim,
    a qualification you would rather not lead with?

### Then, before you write anything

Tell her back, in four or five lines: who you think the page is for, what that
person is feeling when they arrive, what the page has to do about it, and what
you are asking them to do. Get that wrong on purpose rather than vaguely, so
she corrects you. Her correction is the brief.

**Then write the copy and show it to her before deploying.** Not a description
of the copy. The actual sentences.

### What the answers are for

| Answer | Where it lands |
|---|---|
| 5, 6, 7, 8 | `{{HEADLINE}}` and `{{HOW_I_WORK_*}}`. The headline speaks to the hesitation, not to her credentials. |
| 1, 2, 4 | `{{INTRO_PARAGRAPH}}`, and who the whole page is pitched at |
| 10 | `{{HOW_I_WORK_*}}`, the bit that says what working with her is like |
| 11 | `{{PRICE_SINGLE}}`, `{{PRICE_BLOCK}}`, `{{PRICE_NOTE}}` |
| 12 | `{{LOCATION}}` and the Where rows |
| 13 | which row sits first under Start, and what the jump rows say |
| 9 | the hint text on the form fields, in the words people already use |
| 14 | what you delete |

---

## 2. The fast version

Also only if nobody else is doing the words. Six questions. Ask them in two messages.

1. Business name as it should appear, and the one word that goes under the
   logo (Coaching, Training, PT).
2. Where do you train people, and are you doing online as well as in person?
3. What do you charge? A single session and a block, if you do blocks.
4. Email address for enquiries, phone number for WhatsApp, Instagram handle.
5. In a sentence or two, who do you want training with you and what do you
   help them with?
6. Send me two or three photos, and say if there is anything you do not want
   on the site.

Write the copy from that, show it to her, and deploy. Then tell her one true
thing: the page will work, and it will get better if she ever wants to spend
twenty minutes on the questions in Section 1.

---

## 3. Writing the copy

House style of the original, worth keeping:

- Plain words. No "unlock your potential", no "transform your journey", no
  "elevate". If a sentence could sit on any PT's website, it is doing nothing.
- No em dashes, no emoji.
- Short paragraphs. Two or three sentences.
- Speak to one person. "You", never "clients".
- Do not promise outcomes. "I will help you get stronger" is fine. "You will
  lose 10kg in 8 weeks" is a claim she has to stand behind.
- Say the awkward thing. The pages that work name what the reader is actually
  worried about.

### The tells

Most copy does not read as AI because of the words. It reads as AI because of
the shapes. These are the ones to watch for in your own drafts, and they are
hard to see from the inside:

- **Three of everything.** Three adjectives, three clauses, three short
  sentences in a row. Real writing is lumpy: a long sentence, then four words.
- **"Not X. Just Y."** Also "It's not about X, it's about Y", and "No X. No Y.
  Just Z." It sounds decisive and it is a formula.
- **The symmetrical pair.** "Strong body, strong mind." "Train hard, recover
  harder." If it would fit on a gym wall, cut it.
- **Opening on a rhetorical question.** "Ever felt like the gym isn't for
  you?" Nobody speaks like this.
- **Reassurance as a sentence of its own.** "And that's okay." "That's
  normal." Once on a page is a voice. Three times is a tic.
- **Every paragraph the same length.** The clearest giveaway on a finished
  page, and the easiest to fix.
- **Hedging adverbs.** "Simply", "truly", "genuinely", "really". Delete them
  and the sentence is almost always better.
- **"Whether you're X or Y"** as an opener.

If she said something good in her own words, use the sentence as she said it,
including the bit that is slightly wrong. A real sentence with a wobble in it
reads as a person. A corrected one reads as a brochure.

When a draft feels flat, read it out loud. The bits you stumble on are the
bits that were written in shapes.

Do not invent a price, a location, a qualification, a client result or a
testimonial. If something is missing, leave the placeholder in and ask her. A
made-up credential on a real trainer's site is her problem, not yours.

Every `{{PLACEHOLDER}}` must be gone before it goes live:

```bash
grep -rno '{{[A-Z_]*}}' . --include='*.html' --include='*.jsonc' --include='*.txt' --include='*.xml'
```

The fixed ones:

| Placeholder | What it is | Example |
|---|---|---|
| `{{DOMAIN}}` | apex domain, no scheme, no www | `clarapt.fit` |
| `{{SITE_NAME}}` | full name, titles and footer | `Clara PT` |
| `{{SHORT_NAME}}` | short form, logo alt and home screen name | `Clara` |
| `{{EMAIL}}` | where enquiries go, and the public address | `hello@clarapt.fit` |
| `{{WORKER_NAME}}` | the Worker's name, lowercase and hyphens | `clarapt-fit` |
| `{{CLOUDFLARE_ACCOUNT_ID}}` | section 5 | 32 hex characters |
| `{{KV_NAMESPACE_ID}}` | section 6 | 32 hex characters |
| `{{WHATSAPP_NUMBER}}` | international, digits only, no `+` | `447700900000` |
| `{{INSTAGRAM_HANDLE}}` | without the `@` | `clarapt` |

Delete what she is not using rather than leaving it empty. A WhatsApp row
pointing at no number is worse than no WhatsApp row.

### Photos

`site/img/README.md` lists the files and sizes. Two rules: never upscale (the
CSS `max-width` must not exceed the file's real pixel width), and crop the two
top images to 4:5 before they go in, or the pair goes uneven.

If she has no photos yet, delete the image blocks and ship without them. An
empty frame or a stock photo of a dumbbell is worse than nothing, and a page
with no pictures still takes enquiries.

---

## 4. What she has to do, and what you can do

Be straight about which is which rather than pretending a step worked.

**Her, in a browser, logged in to Cloudflare:**

1. Own the domain, with the zone in the Cloudflare account being deployed to.
2. Turn on **Email Routing** for that zone, and **verify the destination
   address** the notifications go to. She gets a confirmation email and has to
   click the link.
3. Approve the `wrangler login` prompt.

**You, from a terminal:** everything else. KV, the secret, the deploy, testing
the forms end to end, deleting the test records.

Never ask her for her Cloudflare password, an API token, or a one-time code.
If a token is needed, she creates it and puts it in the environment herself.

---

## 5. Account, and which account

```bash
npx wrangler login          # or export CLOUDFLARE_API_TOKEN=...
npx wrangler whoami         # prints the account name and ID
```

Put that ID in `site/wrangler.jsonc` as `account_id`. Set it explicitly even
with only one account: if a second ever appears, an unpinned config silently
deploys to the wrong one.

**The trap, worth checking before you start.** A Worker can only take a custom
domain on a zone in its own account. If the domain is in account A and you
deploy to account B, everything succeeds until the custom domain step, which
fails with a message that does not say why. There is no flag for it. Either
deploy to the account holding the zone, or move the zone.

```bash
npx wrangler zones list 2>/dev/null || \
  curl -s -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
    "https://api.cloudflare.com/client/v4/zones?name={{DOMAIN}}" | head -c 400
```

If a token cannot read zones or Email Routing, that is a token scope limit,
not a broken account. Say so and let her look in the dashboard.

---

## 6. KV, for the submissions

```bash
npx wrangler kv namespace create ENQUIRIES
```

It prints an `id`. Put it in `site/wrangler.jsonc` under `kv_namespaces`.

KV is **eventually consistent**. After a submission, `/admin` can take 20 to 60
seconds to list it. Wait before deciding it is broken, and never "fix" a
working form because the first check came back empty.

---

## 7. The admin password

`/admin` is HTTP Basic auth. Any username; the password is the `ADMIN_KEY`
secret.

```bash
openssl rand -base64 24
cd site && npx wrangler secret put ADMIN_KEY --config wrangler.jsonc
```

Paste the value at the prompt. Secrets never go in the config file and never
in git.

Give her the password the way she already handles passwords. Do not put it in
a commit, an issue, a chat log, a shared doc, or any file in this repository.
If you write it down for her, put it outside the repo, `chmod 600` it, and tell
her where it is.

With no `ADMIN_KEY` set, `/admin` returns 401 to everyone including you. That
is the intended failure, not a bug.

---

## 8. Email notifications

Cloudflare Email Routing's `send_email` binding. It can only send to a
**verified destination address** on the account, and that is the whole security
model: pin it and the Worker has nowhere else to send.

Before deploying, she must:

1. Zone → **Email** → **Email Routing** → enable it for `{{DOMAIN}}`.
2. **Destination addresses** → add `{{EMAIL}}` → click the link in the
   confirmation email → it shows **Verified**.

Then in `site/wrangler.jsonc`:

```jsonc
"send_email": [
  { "name": "NOTIFY", "destination_address": "{{EMAIL}}" }
]
```

It must match the verified address exactly or `send()` throws at runtime.

What catches people out:

- **Inbound routing rules are a different feature.** Receiving mail at
  `@{{DOMAIN}}` and a Worker sending mail out are unrelated. You do **not**
  need a routing rule, and the catch-all can stay on **Drop**. Nothing on the
  site reads mail at the domain, and a catch-all set to forward just collects
  spam.
- **The From address needs no mailbox.** `forms@{{DOMAIN}}` never receives
  anything. `Reply-To` is the person who filled the form, so replying goes to
  them.
- **A missing binding does not crash anything.** `notify()` returns early when
  `env.NOTIFY` is absent, so `wrangler dev` works with no mail set up at all.
- **Mail failures are swallowed on purpose**, and logged with `console.error`.
  The submission is in KV before the send is attempted.

---

## 9. Deploy

```bash
cd site
npx wrangler deploy --config wrangler.jsonc
```

Read the output. It lists every binding, and a missing `NOTIFY` or `ENQUIRIES`
means the forms will half-work in a way the site will never tell you about:

```
env.ASSETS    Assets
env.ENQUIRIES KV Namespace
env.NOTIFY    Send Email
```

**On a brand new domain, wait for the certificate.** Cloudflare issues the
Universal SSL cert a while after the zone activates. Until it lands, `http://`
works and `https://` fails the TLS handshake outright. Change nothing, and do
not point anything at the new site until `https://` answers. Your own machine
may also have cached a negative DNS answer from before the records existed, so
`curl` can say "could not resolve host" while the domain is fine. Check with
`dig @1.1.1.1 {{DOMAIN}}` before believing it.

---

## 10. Test it properly

A form that looks fine and silently drops people is the worst possible outcome
here. Test the real thing.

```bash
curl -si https://{{DOMAIN}}/api/enquiry \
  --data-urlencode 'form=enquiry' \
  --data-urlencode 'name=ZZ TEST' \
  --data-urlencode 'email=test@example.com' \
  --data-urlencode 'goal=Checking the form works' \
  --data-urlencode 'consent=yes' | head -20
```

Expect `303` to `/thanks.html`.

**The mistake to avoid.** The worker reads the body with `request.text()` and
`URLSearchParams`, so it only accepts `application/x-www-form-urlencoded`.
`curl -F` and `--form-string` send multipart, every field arrives empty, and
you get "I need at least a name and an email" back from a form that is working
perfectly. Real browser forms have no `enctype`, so they send urlencoded and
are fine.

Also check, in a browser:

- The long form, filled in properly, arrives with every answer intact.
- Missing the consent tick is refused, and stores nothing.
- Filling the hidden `website` field looks like success and stores nothing.
- `/admin` with no credentials returns 401; with the password it lists the
  submission.
- The notification email actually arrives. `wrangler tail` often shows nothing
  useful, so the inbox is the proof.
- The pages on a real phone, not a narrow desktop window.

Then **delete every test record** so her admin page starts empty:

```bash
cd site
npx wrangler kv key list --binding ENQUIRIES --config wrangler.jsonc
npx wrangler kv key delete --binding ENQUIRIES --config wrangler.jsonc '<key>'
```

Delete the `rate:` counters too, or the IP you tested from stays rate limited
for the rest of the hour.

Last thing before you tell her it is done: send yourself one submission through
the real form in a browser, and confirm the email landed. That is the only
check that proves the whole chain.

---

## 11. Do not break these

Things that look like mess and are load-bearing.

- **`run_worker_first: true`** in the assets config. Without it Cloudflare
  serves static files before the worker runs, and `POST /api/enquiry` 404s.
- **The https redirect reads `CF-Visitor`, not `url.protocol`.** In
  `wrangler dev` the worker is handed the production hostname over http, so
  trusting `url.protocol` sends the live site into a redirect loop.
- **The grain is a PNG tile, not an SVG filter.** A full-viewport
  `feTurbulence` filter blanks the page on iOS Safari. Device emulation in a
  desktop browser never reproduces it. Leave it as a tile.
- **CR, LF and tab are stripped from anything reaching a mail header.** A
  newline in a stranger's name field is how a contact form becomes a mail relay
  for somebody else's Bcc.
- **The admin key is not a query parameter.** Basic auth keeps it out of
  history, screenshots and pasted links.
- **The rate limit increments only after a successful store**, so someone who
  mistypes their email five times is not locked out of their own enquiry.
- **The CSP in `_headers` forbids inline styles and inline scripts.** That is
  why there are spacing utility classes and a separate `js/thanks.js`. An
  inline `style=` or `<script>` will be blocked in the browser and work fine in
  your head. Add a class or a file.
- **Cloudflare caches hard at the edge.** After a deploy a page can serve the
  old copy for a while, and `?x=$RANDOM` with `Cache-Control: no-cache` does
  not reliably defeat it. If a check disagrees with what you just deployed,
  look at `cf-cache-status` in the response headers before concluding the
  deploy failed.
- **The wordmark is an image asset.** Never retype it in a font.

---

## 12. Health questions and the law

The long form asks about injuries, conditions and medication. In the UK and EU
that is special category data, and a PT has a real reason to collect it. So:

- The consent tick box has to be explicit about it, and cannot be pre-ticked or
  bundled with anything else.
- `privacy.html` has to name what is collected and why. It ships as a draft
  with square brackets in it. Fill them in with her real answers. It is a
  starting point, not legal advice, and she should have it checked if she is
  unsure.
- The notification email stays a nudge with a link, not a copy of the answers.
  Email gets forwarded, backed up and read on borrowed phones; the answers stay
  behind the admin login.
- If she does not actually need a field, delete it. Collecting it "just in
  case" is what turns a contact form into a liability.

Also worth telling her once, plainly: these submissions are her clients'
private information, and the admin password is the only thing in front of
them.

---

## 13. Day to day

```bash
cd site
npx wrangler deploy --config wrangler.jsonc    # publish
npx wrangler dev --config wrangler.jsonc       # local, no mail, no live KV
npx wrangler tail --name {{WORKER_NAME}}       # live logs
npx wrangler deployments list --name {{WORKER_NAME}}
npx wrangler rollback --name {{WORKER_NAME}}   # previous version
```

---

## 14. What is in here

```
AGENTS.md         this file: interview, then Cloudflare set-up
DESIGN.md         palette, wordmark, favicon and share card, no design software
tools/
  harvest.py      pull colours and fonts out of her old site, logo or spreadsheet
  wordmark.py     text into a logo, as real outlines
  icons.py        favicon, touch icon and share card from the same font
  contrast.py     prove the palette is readable
site/
  index.html        the page
  enquiry.html      short form, 1 minute
  intake.html       long form, 15 minutes
  thanks.html       success AND failure, switched by js/thanks.js
  privacy.html      draft, needs her real answers
  404.html
  _headers          security headers and the CSP
  .assetsignore     keeps worker source out of the published assets
  wrangler.jsonc    bindings, domain, account
  worker/index.js   forms, storage, mail, admin
  css/site.css      the whole design, four colours at the top
  js/thanks.js      shows the error message on the thanks page
  fonts/            Archivo, self-hosted, SIL OFL (see fonts/OFL.txt)
  img/              grain tile and her pictures, see img/README.md
  assets/brand/     wordmark placeholder, replace it
```

The forms do not need the worker to know their field names: it stores whatever
arrives and the admin page renders whatever it finds. So questions can be added
and removed freely. Four names are special, and they are listed in a comment at
the top of `intake.html`.

Fonts are self-hosted so the CSP can stay at `'self'` for `font-src`, and so no
third party sees who visits the site. Keep `OFL.txt` with them: that is the
licence condition.
