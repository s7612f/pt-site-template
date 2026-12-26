#!/usr/bin/env python3
"""Check a palette is readable, before it goes on the site.

    python3 tools/contrast.py                       # reads site/css/site.css
    python3 tools/contrast.py --css path/to.css
    python3 tools/contrast.py '#101010' '#F0EFE6' '#D94F30'

Nothing to install.

With a CSS file it reads the custom properties at the top (--black, --paper,
--dim, --rule) and checks the pairs the site actually puts together. With bare
colours it checks the first one as the background against all the rest.

The numbers are WCAG contrast ratios. 4.5 is the floor for body text, 3.0 for
large or bold text and for the edges of a control. These are not a style
opinion. Below 4.5 there are people who cannot read it, including anyone
outdoors on a phone, which for a gym site is most of the audience.

The one that catches people: a dim grey for secondary text. It looks right on
a big bright monitor in a dark room and disappears entirely in daylight.
"""
import argparse, re, sys, os

def rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return None
    try:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return None

def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = c
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)

def ratio(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

def over(bg, fg, alpha):
    """What a translucent colour actually looks like once it is on the page.
       --dim is rgba, and judging it by its own hex is how a palette passes a
       checker and still fails on screen."""
    return tuple(round(b + (f - b) * alpha) for b, f in zip(bg, fg))

def verdict(r, label):
    if r >= 7: return f"  {label:<28} {r:5.2f}  comfortable"
    if r >= 4.5: return f"  {label:<28} {r:5.2f}  ok for body text"
    if r >= 3: return f"  {label:<28} {r:5.2f}  large or bold text only"
    return f"  {label:<28} {r:5.2f}  FAILS, people cannot read this"

def from_css(path):
    text = open(path, encoding="utf-8").read()
    found = {}
    for name, value in re.findall(r"--([a-z0-9-]+)\s*:\s*([^;]+);", text, re.I):
        value = value.strip()
        c = rgb(value)
        if c:
            found[name] = (c, 1.0)
            continue
        m = re.match(r"rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)(?:[,\s/]+([\d.]+))?", value)
        if m:
            r_, g_, b_, a_ = m.groups()
            found[name] = ((int(r_), int(g_), int(b_)), float(a_) if a_ else 1.0)
    return found

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("colours", nargs="*")
    ap.add_argument("--css", default="site/css/site.css")
    a = ap.parse_args()

    failures = 0

    if a.colours:
        cols = [(c, rgb(c)) for c in a.colours]
        bad = [c for c, v in cols if v is None]
        if bad:
            sys.exit(f"not a colour: {', '.join(bad)}")
        bg_name, bg = cols[0]
        print(f"\nBackground {bg_name}\n")
        for name, c in cols[1:]:
            r = ratio(bg, c)
            print(verdict(r, name))
            failures += r < 4.5
    else:
        if not os.path.exists(a.css):
            sys.exit(f"no {a.css}. Pass colours instead, or --css.")
        found = from_css(a.css)
        if "black" not in found or "paper" not in found:
            sys.exit(f"{a.css} has no --black and --paper to work from.")
        bg = found["black"][0]
        print(f"\nFrom {a.css}, background --black {'#%02x%02x%02x' % bg}\n")
        for name, (c, alpha) in found.items():
            if name == "black":
                continue
            effective = over(bg, c, alpha) if alpha < 1 else c
            label = f"--{name}" + (f" at {alpha:g}" if alpha < 1 else "")
            r = ratio(bg, effective)
            # Rules and hairlines are allowed to be faint. They carry no words.
            if "rule" in name:
                print(f"  {label:<28} {r:5.2f}  rule, no minimum")
                continue
            print(verdict(r, label))
            failures += r < 4.5

    print()
    if failures:
        print(f"{failures} pair(s) below 4.5. Lighten the text or darken the")
        print("background. Do not lower the standard instead.")
        sys.exit(1)
    print("Everything carrying words is readable.")
    print("Now look at it on a phone outdoors. The checker cannot do that bit.")

if __name__ == "__main__":
    main()
