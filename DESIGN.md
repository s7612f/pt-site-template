# DESIGN.md — the look, without design software

For the AI. She has no Illustrator, no Figma, no Photoshop, and does not want
to learn any. She does not need them. Everything here is built from a font
file, a terminal and three small scripts in `tools/`.

**What you are making:** a palette, a wordmark, a favicon, a touch icon and a
share card, all consistent, all hers, none of it generated art.

**What you are not doing: generating a logo with an image model.** It will
come out as a dumbbell inside a circle inside a swoosh, at the wrong aspect
ratio, slightly blurry, with a letterform that is nearly an R. It cannot be
edited, scaled, or recoloured, and she will be stuck with it. A wordmark drawn
from real type outlines beats it on every one of those, and takes two minutes.

Work in this order. Each step depends on the one before.

---

## Setup

```bash
pip3 install fonttools brotli pillow
```

That is the lot. `ffmpeg` is already on most machines and is only needed if she
wants a moving version later.

Check it works before you promise her anything:

```bash
python3 tools/contrast.py
```

---

## Step 1. Look before you ask

Most people already have a look. They have just never written it down: an old
site, a logo someone made them years ago, Instagram covers, a spreadsheet they
colour in every week. Find it first. Starting from what she already uses gets a
better answer than any question you can ask, and it makes her feel recognised
rather than interviewed.

```bash
python3 tools/harvest.py https://her-old-site.example
python3 tools/harvest.py ~/Desktop/logo.png ~/Downloads/flyer.jpg
python3 tools/harvest.py ~/Documents/prices.xlsx
python3 tools/harvest.py ~/Desktop/old-site/
```

It reads HTML, CSS and SVG for declared colours and font names, `.xlsx` for
cell fills and the theme palette, and images for their dominant colours. It
ranks by how often each appears, because a colour used forty times is the brand
and a colour used once is an accident.

Ask her what else exists. Gym signage, a van, a hoodie, a business card, the
colour of her Instagram grid. If there is nothing at all, say so and go to
step 2 with a clean sheet, which is fine.

Then show her three or four of the colours it found and ask **which of these
feel like you**. That is a far better question than "what colours do you like",
which gets you "blue".

---

## Step 2. The questions

Multiple choice. Three or four at a time, not all at once. Every one has a
default, so "I don't mind" is a real answer and you keep moving.

**1. Ground. What is the page sitting on?**

- **A. Near-black.** Serious, photographs look expensive on it, the default in
  this template. Best if her photos are dark or moody.
- **B. Off-white.** Open, calm, easy. Best if her photos are bright, outdoors,
  or full of faces.
- **C. Deep colour.** One dark saturated colour instead of black. Distinctive,
  and harder to keep readable.

If she does not pick, look at her photos and pick for her. Say which and why.

**2. Mood. Three words. Which row is closest?**

- **A.** Hard, direct, strong. Heavy condensed capitals, high contrast.
- **B.** Warm, calm, welcoming. Lighter weights, more space, softer off-white.
- **C.** Clean, clinical, precise. Even weights, tight grid, no flourish.
- **D.** Bold, loud, fun. Big type, one bright accent, more attitude.

This decides the font weight and the spacing more than anything else she says.

**3. One accent colour, or none?**

- **A. None.** Black, off-white, and the photographs do the work. This is what
  the template ships as, and it is the hardest to get wrong.
- **B. One.** A single colour, used sparingly, on almost nothing. Her existing
  colour if step 1 found one.

Two accent colours is where sites start looking cheap. If she wants two, let
her have one now and tell her the second can be added once the first is
earning its place.

**4. The mark. What goes in the logo?**

- **A. Her name.** "CLARA" or "CLARA PT". Almost always the right answer for a
  personal trainer, because she is the product.
- **B. Name plus one word.** Name large, "Coaching" or "PT" small underneath.
- **C. Initials.** Only if the business name is long.

**5. Favicon letter.** One letter, two at an absolute push. A whole wordmark at
16 pixels is a grey smudge, and that smudge is what she sees in her own tab,
her bookmarks and her phone's home screen.

**6. Anything she hates?** Ask straight out. People always have one: a colour
an ex-employer used, a font that reminds them of a hospital, logos with a
dumbbell in them. One sentence here saves two rounds of revisions.

---

## Step 3. The palette

Four values. No more. They are already at the top of `site/css/site.css`, and
nothing below them hardcodes a colour, so changing those four changes the
entire site.

```css
--black: #101010;                      /* ground */
--paper: #F0EFE6;                      /* ink */
--dim: rgba(240, 239, 230, .52);       /* secondary text */
--rule: rgba(240, 239, 230, .14);      /* hairlines */
```

How to choose them, rather than guessing:

- **Never pure `#000000` or `#FFFFFF`.** Pure black makes photographs look
  like holes and pure white glares on a phone at night. Pull both a few
  percent toward each other. `#101010` and `#F0EFE6` are that move.
- **Give the ink a temperature.** `#F0EFE6` is warm, which is why the site
  looks like paper and not like a terminal. A cool ink (`#E6EEF0`) reads
  technical. Pick the one that matches her answer to question 2.
- **The accent, if there is one, must survive the ground.** Run it through the
  checker. A mid-grey or a dark colour on near-black fails, and no amount of
  liking it fixes that.
- **Secondary text is where palettes fail.** A dim grey looks right on a big
  monitor in a dark room and is invisible on a phone outdoors, which for a gym
  site is most of the audience.

Then prove it:

```bash
python3 tools/contrast.py
python3 tools/contrast.py '#101010' '#F0EFE6' '#D94F30'
```

4.5 is the floor for body text, 3.0 for large or bold. These are not opinions.
Below 4.5 there are people who simply cannot read it. If something fails,
lighten the text or darken the ground. Do not lower the standard instead.

---

## Step 4. The wordmark

Real outlines from a real typeface, written out as SVG paths. Not a `<text>`
element, not a picture of text: a path, so it renders identically everywhere,
needs no font to display, scales to a billboard, and can be nudged by hand
later.

```bash
python3 tools/wordmark.py "CLARA" \
  --font site/fonts/archivo-latin.woff2 \
  --weight 800 --width 85 --tracking -25 \
  --out site/assets/brand/wordmark.svg
```

The knobs, and what they are for:

| Flag | Does | Sensible range |
|---|---|---|
| `--weight` | thickness | 700-900 for a mark, 400-500 is too thin to be a logo |
| `--width` | condensed to extended | 62-125. Condensed reads harder and more athletic |
| `--tracking` | letter-spacing, 1/1000 em | **negative**, -10 to -40 |
| `--slant` | false italic, degrees | 0, or 6-10 for forward lean. Over 12 looks like a sticker |
| `--case` | upper / lower / keep | upper for most marks |

**The tracking one matters most and is the one people miss.** A font's default
spacing is drawn for paragraphs at 16px. At 200px it looks loose and amateur.
Pull it in. That single adjustment is most of the difference between type that
looks set and type that looks placed.

Make three versions and show her all three rather than asking her to imagine
one. Different weight, different width, different tracking. Choosing between
three real things is easy; describing a logo in advance is impossible.

```bash
for w in 700 800 900; do
  python3 tools/wordmark.py "CLARA" --font site/fonts/archivo-latin.woff2 \
    --weight $w --width 85 --tracking -25 --out /tmp/mark-$w.svg
done
```

**Another font.** Download the variable `.ttf` from fonts.google.com and point
`--font` at it. Good pairs for this: Archivo, Inter, Manrope, Space Grotesk,
Bricolage Grotesque. Check the licence allows commercial use, and if you
replace the bundled font you must also replace the `@font-face` files in
`site/fonts/` and keep its licence file next to them.

**Kerning is not applied.** The script uses each glyph's own advance. On a
short mark that is almost always fine. If a pair sits badly (AV, To, Yo),
open the SVG and move that one letter. That is what a designer does too.

---

## Step 5. Favicon, touch icon, share card

```bash
python3 tools/icons.py --monogram C \
  --font site/fonts/archivo-latin.woff2 --weight 800 --width 85 \
  --ground '#101010' --ink '#F0EFE6' \
  --og-title "Clara PT" --og-text "Personal training in Saffron Walden" \
  --out site
```

Writes `favicon.svg`, `favicon.ico`, `apple-touch-icon.png` and
`img/og.jpg`, all from the same font and weight as the wordmark, so they
cannot drift apart.

The share card is the one nobody checks and everybody sees: it is the picture
that appears when she sends the link in WhatsApp. Open `site/img/og.jpg` and
look at it before you call this done.

---

## Step 6. Putting it on the site

1. The four colours at the top of `site/css/site.css`.
2. `site/assets/brand/wordmark.svg` replaced by step 4.
3. The icons from step 5 are already in the right place.
4. Check the `width` and `height` on the `<img class="mark">` tags in
   `index.html`, `enquiry.html`, `intake.html`, `thanks.html` and `404.html`
   match the new SVG's viewBox ratio, or it will be squashed.
5. `python3 tools/contrast.py` again, because the palette moved.

Then look at it. Actually look:

- The favicon at 16px in a real tab, not zoomed in.
- The whole page on a phone, outdoors if you can.
- The share card.
- The page with photos and without, in case hers arrive later.

---

## What makes it look like slop

Worth knowing the list, because every one of these is a thing a model reaches
for by default:

- **A gradient on everything.** Especially purple to blue. It is the single
  clearest tell.
- **Drop shadows under flat elements.** A shadow implies the thing is lifted
  off the page. Rows and text are not lifted.
- **Rounded corners on everything, at 12px.** Pick 0 or pick something
  deliberate. The template uses 2px on photographs and nothing else.
- **Five colours.** Two, and maybe an accent. That is the whole budget.
- **A swoosh, a dumbbell, or an abstract figure mid-lunge.** Every gym in the
  country has one. Her name, set properly, is more distinctive than all of
  them.
- **Emoji as iconography.** 💪 in a heading ages in about four months.
- **Stock photos of a gym she does not train at.** Worse than no photo. People
  can tell, and it is the first thing that makes a site feel fake.
- **Centred body text.** Headings can centre. Paragraphs read badly centred.
- **Three typefaces.** One, in two or three weights, is a design. Three fonts
  is a ransom note.
- **Default font spacing at display size.** Covered above, and it is the
  difference nobody can name but everybody sees.

The restraint is the design. This template has no accent colour, no
animation, no icons and two type sizes, and it looks considered precisely
because of what is not in it. When in doubt, take something out.

---

## If she wants motion later

`ffmpeg` is already there. A wordmark that wipes on, over a still, is a few
lines:

```bash
# wordmark fading up over a photo, 3 seconds, for Instagram
ffmpeg -loop 1 -i photo.jpg -loop 1 -i wordmark.png -filter_complex \
  "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[bg]; \
   [1:v]format=rgba,fade=in:st=0.3:d=0.8:alpha=1[mark]; \
   [bg][mark]overlay=(W-w)/2:(H-h)/2" -t 3 -pix_fmt yuv420p out.mp4
```

Render the wordmark to PNG first. Nothing here reads SVG, so that needs one
more install:

```bash
pip3 install cairosvg
python3 -c "import cairosvg; cairosvg.svg2png(url='site/assets/brand/wordmark.svg', write_to='/tmp/wordmark.png', output_width=1400)"
```

Do not do this before the static identity is settled. Motion on an unfinished
logo is time spent twice.
