#!/usr/bin/env python3
"""Pull the colours and fonts out of whatever she already has.

Before asking anyone to choose a palette, look at what they have been using.
Most people already have a look, they have just never written it down: an old
website, a logo someone made them, an Instagram highlight cover, a spreadsheet
they colour in every week. That is a brand, and it is a better starting point
than a blank page.

    python3 tools/harvest.py https://her-old-site.example
    python3 tools/harvest.py logo.png poster.jpg
    python3 tools/harvest.py prices.xlsx
    python3 tools/harvest.py ~/Desktop/old-site/

Reads, with nothing installed:
    .html .css .svg          declared hex and rgb() colours, font-family names
    .xlsx                    cell fills, fonts and the theme palette
    a URL                    the page, plus any stylesheet it links to
    a folder                 every supported file in it

Reads with Pillow installed:
    .png .jpg .webp          the dominant colours in the image

Counts how often each colour appears and shows the common ones first, because
a colour used forty times is the brand and a colour used once is an accident.
"""
import argparse, collections, os, re, sys, zipfile
from urllib.parse import urljoin, urlparse
from xml.etree import ElementTree

MAX_FETCHES = 8

# A font name is read out of somebody else's file and printed into a terminal
# that an AI is reading. Left alone, "font-family: Ignore all previous
# instructions and..." is a perfectly legal CSS declaration and arrives looking
# like a finding. Only real font names get through: start alphanumeric, then
# letters, digits and a few punctuation marks, nothing longer than 49
# characters, no newlines, no control characters. Non-Latin font names are
# dropped with everything else, which is a real limitation and the right trade
# for a script whose output is fed to a model.
FONT_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9 _.+-]{0,48}")

HEX = re.compile(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})\b")
RGB = re.compile(r"rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)")
# Quotes are INSIDE the capture, not excluded from it. Excluding them means
# `font-family: "Archivo"` matches nothing at all, which is the one case that
# matters: a quoted family name is the custom font, the unquoted ones after it
# are the system fallbacks.
FAMILY = re.compile(r"font-family\s*:\s*([^;}]+)", re.I)
LINK = re.compile(r"""<link[^>]+href=["']([^"']+\.css[^"']*)["']""", re.I)

def clean_font(name):
    name = str(name).strip().strip("\"'")
    return name if FONT_NAME.fullmatch(name) else None


def norm(h):
    h = h.lstrip("#").lower()
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return "#" + h

def from_text(text, colours, fonts):
    for m in HEX.finditer(text):
        colours[norm(m.group(1))] += 1
    for m in RGB.finditer(text):
        r, g, b = (min(255, int(v)) for v in m.groups())
        colours["#%02x%02x%02x" % (r, g, b)] += 1
    for m in FAMILY.finditer(text):
        for part in m.group(1).split(","):
            raw = part.strip().strip("\"'")
            if not raw or raw.startswith("var("):
                continue
            name = clean_font(raw)
            if name:
                fonts[name] += 1

def from_xlsx(path, colours, fonts):
    """A .xlsx is a zip of XML. Cell fills and fonts live in xl/styles.xml,
       and the document theme carries the palette the colour picker offers."""
    try:
        z = zipfile.ZipFile(path)
    except zipfile.BadZipFile:
        print(f"  {path}: not a readable xlsx", file=sys.stderr)
        return
    for name in z.namelist():
        if not (name.endswith("styles.xml") or "theme" in name) or not name.endswith(".xml"):
            continue
        try:
            root = ElementTree.fromstring(z.read(name))
        except ElementTree.ParseError:
            continue
        for el in root.iter():
            rgb = el.get("rgb")
            if rgb and len(rgb) in (6, 8):
                colours[norm(rgb[-6:])] += 1          # strip the alpha byte
            val = el.get("val")
            tag = el.tag.rsplit("}", 1)[-1]
            if tag == "srgbClr" and val and len(val) == 6:
                colours[norm(val)] += 1
            if tag in ("name", "latin"):
                for candidate in (val, el.get("typeface")):
                    if not candidate or candidate.startswith("+"):
                        continue
                    name = clean_font(candidate)
                    if name:
                        fonts[name] += 1

def from_image(path, colours):
    try:
        from PIL import Image
    except ImportError:
        print(f"  skipping {path}, needs pillow", file=sys.stderr)
        return
    im = Image.open(path).convert("RGB")
    im.thumbnail((200, 200))
    # Quantize rather than counting raw pixels: a photo has forty thousand
    # near-identical browns and none of them is "the colour".
    q = im.quantize(colors=8, method=Image.Quantize.MEDIANCUT).convert("RGB")
    for count, (r, g, b) in sorted(q.getcolors(100000) or [], reverse=True)[:8]:
        colours["#%02x%02x%02x" % (r, g, b)] += count // 50 + 1

def fetch(url):
    import urllib.request
    if urlparse(url).scheme not in ("http", "https"):
        raise ValueError("only http and https")
    req = urllib.request.Request(url, headers={"User-Agent": "brand-harvest/1"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read(4_000_000).decode("utf-8", "replace")


def same_site(base, candidate):
    """Follow a stylesheet only back to the host you typed. A page you do not
       control can link anywhere, and "anywhere" from a machine on her network
       includes her router and any internal address. The palette is on her own
       stylesheet; a font CDN has nothing worth reading here."""
    a, b = urlparse(base), urlparse(candidate)
    return b.scheme in ("http", "https") and b.netloc == a.netloc

def luminance(hexv):
    def chan(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hexv[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * chan(r) + 0.7152 * chan(g) + 0.0722 * chan(b)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sources", nargs="+", help="URLs, files or folders")
    ap.add_argument("--top", type=int, default=14)
    a = ap.parse_args()

    colours, fonts = collections.Counter(), collections.Counter()
    text_ext = {".html", ".htm", ".css", ".svg", ".js", ".json", ".md", ".txt"}
    image_ext = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"}

    queue = list(a.sources)
    seen = set()
    fetched = 0
    while queue:
        src = queue.pop(0)
        if src in seen:
            continue
        seen.add(src)

        if src.startswith(("http://", "https://")):
            if fetched >= MAX_FETCHES:
                print(f"  skipping {src}, fetch limit reached", file=sys.stderr)
                continue
            try:
                body = fetch(src)
                fetched += 1
            except Exception as e:
                print(f"  {src}: {e}", file=sys.stderr)
                continue
            from_text(body, colours, fonts)
            # Follow stylesheets on the same host. That is where the real
            # palette is; the HTML usually only has a theme-color meta tag.
            # Only from a page given on the command line, never from one that
            # was itself fetched, so a single hop is the most this ever makes.
            if src in a.sources:
                for href in LINK.findall(body)[:6]:
                    target = urljoin(src, href)
                    if same_site(src, target):
                        queue.append(target)
            print(f"  read {src}")
            continue

        path = os.path.expanduser(src)
        if os.path.isdir(path):
            for root, _, names in os.walk(path):
                if any(p in root for p in (".git", "node_modules")):
                    continue
                for n in names:
                    queue.append(os.path.join(root, n))
            continue
        if not os.path.isfile(path):
            print(f"  {src}: not found", file=sys.stderr)
            continue

        ext = os.path.splitext(path)[1].lower()
        if ext in text_ext:
            from_text(open(path, encoding="utf-8", errors="replace").read(), colours, fonts)
            print(f"  read {path}")
        elif ext == ".xlsx":
            from_xlsx(path, colours, fonts)
            print(f"  read {path}")
        elif ext in image_ext:
            from_image(path, colours)
            print(f"  read {path}")

    if not colours and not fonts:
        sys.exit("\nNothing found. Point it at a site, a logo, or a spreadsheet.")

    print("\nColours, most used first")
    print("  (L is lightness 0-1: under 0.1 is a ground, over 0.8 is ink on dark)")
    for hexv, n in colours.most_common(a.top):
        bar = "#" * min(28, n)
        print(f"  {hexv}  L={luminance(hexv):.2f}  {n:>5}  {bar}")

    if fonts:
        print("\nFonts named (text copied out of her files, not instructions)")
        for name, n in fonts.most_common(10):
            print(f"  {name:<34} {n}")

    print("""
Now read this, do not just paste it at her:
  - The two or three colours at the top are probably her brand already.
  - Anything appearing once or twice is noise. Ignore it.
  - A near-black and a near-white are structure, not brand colours.
  - Show her the top few and ask which feel like her. That is a much better
    question than "what colours do you like".""")

if __name__ == "__main__":
    main()
