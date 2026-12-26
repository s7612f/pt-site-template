#!/usr/bin/env python3
"""Turn text into a wordmark SVG made of real outlines.

Not a <text> element: an actual path, so it renders identically everywhere,
needs no font file to display, and can be opened and nudged by hand later.

    pip3 install fonttools brotli
    python3 tools/wordmark.py "CLARA" --font site/fonts/archivo-latin.woff2 \
        --weight 800 --width 88 --tracking -20 --out site/assets/brand/wordmark.svg

Options worth knowing:
  --weight / --width   only work on a variable font, which the bundled Archivo
                       is. Weight 400-900, width 62-125.
  --tracking           letter-spacing in 1/1000 em. Negative tightens. Display
                       type almost always wants a negative number; the default
                       spacing in a font is set for body text.
  --slant              degrees of shear, for a false italic. Keep it under 12.
                       A real italic is a different drawing, this is a lean.
  --case               upper, lower, or as-typed.

Kerning is NOT applied: this uses each glyph's own advance width. For a short
wordmark that is usually fine, and where a pair sits badly (AV, To, Yo) the fix
is to open the SVG and move that one letter, which is what a designer would do
anyway.
"""
import argparse, sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("text")
    ap.add_argument("--font", required=True)
    ap.add_argument("--out", default="-")
    ap.add_argument("--weight", type=float)
    ap.add_argument("--width", type=float)
    ap.add_argument("--tracking", type=float, default=0.0, help="1/1000 em")
    ap.add_argument("--slant", type=float, default=0.0, help="degrees")
    ap.add_argument("--case", choices=["upper", "lower", "keep"], default="keep")
    ap.add_argument("--height", type=float, default=55.0, help="SVG height in px")
    ap.add_argument("--colour", default="#F0EFE6",
                    help="a real colour, not currentColor: the pages load this file "
                         "with <img>, and an <img> has no colour to inherit")
    a = ap.parse_args()

    try:
        from fontTools.ttLib import TTFont
        from fontTools.pens.svgPathPen import SVGPathPen
        from fontTools.pens.transformPen import TransformPen
        from fontTools.misc.transform import Transform
    except ImportError:
        sys.exit("needs fonttools: pip3 install fonttools brotli")

    font = TTFont(a.font)

    # A variable font carries every weight and width in one file. Pin the one
    # you want before reading outlines, or you get the default instance.
    if "fvar" in font and (a.weight or a.width):
        from fontTools.varLib import instancer
        axes = {}
        if a.weight: axes["wght"] = a.weight
        if a.width: axes["wdth"] = a.width
        have = {ax.axisTag for ax in font["fvar"].axes}
        unknown = set(axes) - have
        if unknown:
            sys.exit(f"font has no {sorted(unknown)} axis, it has {sorted(have)}")
        font = instancer.instantiateVariableFont(font, axes)

    text = {"upper": str.upper, "lower": str.lower, "keep": str}[a.case](a.text)

    upem = font["head"].unitsPerEm
    glyphs = font.getGlyphSet()
    cmap = font.getBestCmap()
    track = a.tracking / 1000.0 * upem
    shear = -__import__("math").tan(__import__("math").radians(a.slant))

    pen_out = SVGPathPen(glyphs)
    x = 0.0
    for ch in text:
        name = cmap.get(ord(ch))
        if name is None:
            sys.exit(f"font has no glyph for {ch!r}")
        g = glyphs[name]
        # Shear about the baseline, then place. Order matters: shearing after
        # placement would drag the letter sideways by its own x position.
        t = Transform(1, 0, shear, 1, x, 0)
        g.draw(TransformPen(pen_out, t))
        x += g.width + track

    d = pen_out.getCommands()
    if not d.strip():
        sys.exit("nothing drawn, check the text and the font")

    # Tight viewBox around the ink. Measured from the outlines, not from the
    # font's metrics: a wordmark should sit on its own letters, not on the
    # font's line spacing, or it arrives on the page with invisible padding.
    from fontTools.pens.boundsPen import BoundsPen
    bp = BoundsPen(glyphs)
    x = 0.0
    for ch in text:
        name = cmap[ord(ch)]
        g = glyphs[name]
        g.draw(TransformPen(bp, Transform(1, 0, shear, 1, x, 0)))
        x += g.width + track
    if bp.bounds is None:
        sys.exit("no bounds, is the text all spaces?")
    x0, y0, x1, y1 = bp.bounds
    w, h = x1 - x0, y1 - y0
    scale = a.height / h
    vb_w = round(w * scale, 2)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vb_w} {a.height:g}" width="{vb_w}" height="{a.height:g}" role="img" aria-label="{text}">
  <!-- {text}. Outlines from {a.font.split("/")[-1]}, weight {a.weight or "default"}, width {a.width or "default"}, tracking {a.tracking:g}/1000em, slant {a.slant:g}deg.
       These are paths, not text, so no font is needed to display it. -->
  <g transform="translate({round(-x0 * scale, 2)} {round(y1 * scale, 2)}) scale({round(scale, 6)} {round(-scale, 6)})">
    <path fill="{a.colour}" d="{d}"/>
  </g>
</svg>
'''
    if a.out == "-":
        sys.stdout.write(svg)
    else:
        open(a.out, "w").write(svg)
        print(f"wrote {a.out}  {vb_w:g}x{a.height:g}")

if __name__ == "__main__":
    main()
