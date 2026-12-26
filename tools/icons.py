#!/usr/bin/env python3
"""Favicon, touch icon and share card, from the same font as the wordmark.

    pip3 install pillow fonttools brotli
    python3 tools/icons.py --monogram C --font site/fonts/archivo-latin.woff2 \
        --weight 800 --ground '#101010' --ink '#F0EFE6' \
        --og-text "Personal training in Saffron Walden" --out site

Writes, into --out:
    favicon.svg            outlines, what modern browsers use
    favicon.ico            16/32/48, for the ones that still ask for it
    apple-touch-icon.png   180x180, the home screen icon
    img/og.jpg             1200x630, the picture that appears when the link
                           is pasted into WhatsApp, iMessage or a group chat

A favicon is 16 pixels wide in a browser tab. One letter, or two at the very
most. A whole wordmark shrunk to 16px is a grey smudge, and that smudge is
what people see in their tab list and their bookmarks.

If Pillow cannot read the .woff2, download the .ttf of the same font from
fonts.google.com and point --font at that instead. Same outlines, container
Pillow always understands.
"""
import argparse, os, sys, math

def hex_rgb(value):
    v = value.lstrip("#")
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    if len(v) != 6:
        sys.exit(f"colour must be #rgb or #rrggbb, got {value!r}")
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))

def monogram_svg(text, font_path, weight, width, ink, ground, size=64, pad=0.16):
    """The favicon as outlines, centred optically rather than mathematically."""
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.misc.transform import Transform

    font = TTFont(font_path)
    if "fvar" in font and (weight or width):
        from fontTools.varLib import instancer
        axes = {}
        if weight: axes["wght"] = weight
        if width: axes["wdth"] = width
        font = instancer.instantiateVariableFont(font, axes)

    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()

    def draw(pen):
        x = 0.0
        for ch in text:
            name = cmap.get(ord(ch))
            if name is None:
                sys.exit(f"font has no glyph for {ch!r}")
            g = glyphs[name]
            g.draw(TransformPen(pen, Transform(1, 0, 0, 1, x, 0)))
            x += g.width

    bp = BoundsPen(glyphs); draw(bp)
    if bp.bounds is None:
        sys.exit("nothing to draw")
    x0, y0, x1, y1 = bp.bounds
    w, h = x1 - x0, y1 - y0

    # Fit by the larger dimension so a wide pair of letters and a tall single
    # letter end up visually the same weight in the tab.
    box = size * (1 - 2 * pad)
    scale = box / max(w, h)
    dx = (size - w * scale) / 2 - x0 * scale
    dy = (size - h * scale) / 2 + y1 * scale

    pen = SVGPathPen(glyphs); draw(pen)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  <!-- {text}, outlines. No font needed to display it. -->
  <rect width="{size}" height="{size}" fill="{ground}"/>
  <g transform="translate({dx:.3f} {dy:.3f}) scale({scale:.6f} {-scale:.6f})">
    <path fill="{ink}" d="{pen.getCommands()}"/>
  </g>
</svg>
'''

def instanced_ttf(font_path, weight, width):
    """Pillow reads a font file, it does not understand variable axes. So pin
       the weight and width with fontTools, write a plain .ttf next to nothing,
       and hand Pillow that. Without this the icons come out at the font's
       default weight while the SVG wordmark is at the weight you asked for,
       and the two quietly stop matching."""
    import tempfile
    from fontTools.ttLib import TTFont
    font = TTFont(font_path)
    if "fvar" not in font or not (weight or width):
        return font_path
    from fontTools.varLib import instancer
    axes = {}
    if weight: axes["wght"] = weight
    if width: axes["wdth"] = width
    font = instancer.instantiateVariableFont(font, axes)
    tmp = tempfile.NamedTemporaryFile(suffix=".ttf", delete=False)
    font.save(tmp.name)
    return tmp.name


def raster_monogram(text, font_path, size, ink, ground):
    """Same letters, drawn by Pillow, for the formats that must be pixels."""
    from PIL import Image, ImageDraw, ImageFont
    try:
        f = ImageFont.truetype(font_path, int(size * 0.72))
    except OSError:
        sys.exit(f"Pillow cannot read {font_path}. Use the .ttf from fonts.google.com.")
    im = Image.new("RGB", (size, size), ground)
    d = ImageDraw.Draw(im)
    # Measured, not guessed. anchor="mm" centres on the text's own box, which
    # is not the same as the font's line box, and the difference is obvious at
    # 180px and fatal at 16.
    box = d.textbbox((0, 0), text, font=f)
    d.text(((size - (box[2] - box[0])) / 2 - box[0],
            (size - (box[3] - box[1])) / 2 - box[1]), text, font=f, fill=ink)
    return im

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--monogram", required=True, help="one letter, two at a push")
    ap.add_argument("--font", required=True)
    ap.add_argument("--weight", type=float)
    ap.add_argument("--width", type=float)
    ap.add_argument("--ground", default="#101010")
    ap.add_argument("--ink", default="#F0EFE6")
    ap.add_argument("--out", default="site")
    ap.add_argument("--og-text", default="", help="one line on the share card")
    ap.add_argument("--og-title", default="", help="defaults to the monogram")
    a = ap.parse_args()

    text = a.monogram
    if len(text) > 2:
        print("warning: more than two letters will not read at 16px", file=sys.stderr)

    os.makedirs(os.path.join(a.out, "img"), exist_ok=True)
    ground, ink = hex_rgb(a.ground), hex_rgb(a.ink)

    svg_path = os.path.join(a.out, "favicon.svg")
    open(svg_path, "w").write(monogram_svg(text, a.font, a.weight, a.width, a.ink, a.ground))
    print("wrote", svg_path)

    raster_font = instanced_ttf(a.font, a.weight, a.width)

    big = raster_monogram(text, raster_font, 180, ink, ground)
    touch = os.path.join(a.out, "apple-touch-icon.png")
    big.save(touch); print("wrote", touch, "180x180")

    ico = os.path.join(a.out, "favicon.ico")
    big.save(ico, sizes=[(16, 16), (32, 32), (48, 48)]); print("wrote", ico, "16/32/48")

    # --- share card -------------------------------------------------------
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1200, 630
    card = Image.new("RGB", (W, H), ground)
    d = ImageDraw.Draw(card)
    title = a.og_title or text
    try:
        f_title = ImageFont.truetype(raster_font, 92)
        f_line = ImageFont.truetype(instanced_ttf(a.font, 500, a.width), 34)
    except OSError:
        sys.exit(f"Pillow cannot read {a.font}. Use the .ttf from fonts.google.com.")

    margin = 84
    tb = d.textbbox((0, 0), title, font=f_title)
    # Measure the title before placing the line under it. Positioning the
    # second line by a guessed offset is how a share card ends up with the
    # strapline printed through the middle of the name.
    title_h = tb[3] - tb[1]
    y = (H - title_h - (56 if a.og_text else 0)) / 2
    d.text((margin - tb[0], y - tb[1]), title, font=f_title, fill=ink)
    if a.og_text:
        dim = tuple(round(i + (g - i) * 0.55) for i, g in zip(ink, ground))
        d.text((margin, y + title_h + 28), a.og_text, font=f_line, fill=dim)

    og = os.path.join(a.out, "img", "og.jpg")
    card.save(og, quality=88, optimize=True)
    print("wrote", og, "1200x630")
    print("\nCheck the favicon at its real size before you keep it:")
    print("  open", svg_path, "and shrink the window until it is a tab icon")

if __name__ == "__main__":
    main()
