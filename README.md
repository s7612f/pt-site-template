# PT site template

A personal training website with working forms. One Cloudflare Worker serves
the pages and handles the enquiries, so there is no separate backend, no
database server, no mail provider, and on Cloudflare's free plan, no bill.

It is a copy of a site that is already live, with the owner's name, photos and
words taken out.

**What you get**

- A one page site: who you are, how you work, what it costs, where you train
  people, and how to get in touch.
- Two forms. A one minute enquiry, and a fifteen minute intake form for people
  who want a proper answer back.
- Submissions stored privately and read on a password protected `/admin` page.
- An email to you every time somebody fills one in.
- Bot honeypot, rate limiting, strict content security policy, no cookies, no
  analytics, no third party scripts.

**What it is not:** a CMS, a blog, or anything with a build step. It is HTML
and CSS you edit by hand, which is the point. It loads instantly and it will
still work in five years.

---

## How to set it up

```bash
git clone https://github.com/s7612f/pt-site-template.git
cd pt-site-template
```

Then open the folder with Claude Code and say:

> Read AGENTS.md and set this up for my PT site. My domain is `example.com`.

`AGENTS.md` is written for the AI, not for you. It will start by asking whether
you want to answer some questions about your business first, or just get it
live. Both are fine. The questions make a better site, and skipping them gets
you a working one today.

You will need:

- A domain, with its DNS on Cloudflare (free).
- A Cloudflare account.
- Fifteen minutes of clicking in the Cloudflare dashboard, which it will walk
  you through. There are three things only you can do: turn on Email Routing,
  confirm the email address your enquiries go to, and approve the login.

It will not ask you for your password or an API key. If it does, something is
wrong.

---

## Doing it yourself instead

```bash
# 1. replace every placeholder
grep -rno '{{[A-Z_]*}}' .

# 2. account
npx wrangler login && npx wrangler whoami         # -> account_id

# 3. storage
npx wrangler kv namespace create ENQUIRIES        # -> id

# 4. admin password
openssl rand -base64 24
cd site && npx wrangler secret put ADMIN_KEY --config wrangler.jsonc

# 5. in the Cloudflare dashboard: Email Routing on, destination address Verified

# 6. ship
npx wrangler deploy --config wrangler.jsonc
```

Full detail, and the things that catch people out, in `AGENTS.md`.

## No logo yet?

`DESIGN.md` is a second guide for the AI. It builds a colour palette, a
wordmark, a favicon, a phone icon and the picture that shows up when you send
the link in WhatsApp, with no design software at all. It asks multiple choice
questions, it starts from anything you already have (an old site, a logo, even
a spreadsheet you colour in), and it makes the logo out of real type rather
than generating a picture of one, so it stays sharp at any size and can be
changed later.

Say to Claude: **look at the design bit**.

## Making it yours

- **Colour and type:** the top of `site/css/site.css`. Four custom properties,
  and nothing below them hardcodes a colour.
- **Logo:** replace `site/assets/brand/wordmark.svg`. Keep it an image, do not
  retype it in a font.
- **Photos:** `site/img/README.md` says what goes where and at what size. No
  photos yet is fine, delete the image blocks and the page still works.
- **Questions:** add and remove form fields freely. The worker stores whatever
  arrives and the admin page renders whatever it finds, so it does not need to
  know your field names. Four are special and they are listed in a comment at
  the top of `site/intake.html`.
- **Privacy page:** ships as a draft with square brackets in it. Fill them in.
  It is a starting point, not legal advice. If you change the forms, change
  that page too.

## Licence

The site code is yours, do what you like with it. Archivo is under the SIL Open
Font License 1.1, which has to stay with it: `site/fonts/OFL.txt`.
