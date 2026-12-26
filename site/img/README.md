# Images

Replace these with your own and keep the filenames, or change the `src` in the
pages.

| File | Used by | Size |
|---|---|---|
| `grain.png` | every page, the film grain layer | 96x96 tile, leave it alone |
| `portrait.jpg` | `index.html`, the pair at the top | 4:5, about 900x1125 |
| `portrait-2.jpg` | `index.html`, the pair at the top | 4:5, about 900x1125 |
| `feature.jpg` | `index.html`, the full width shot | about 1400 wide |
| `og.jpg` | the share card in every page's `<head>` | exactly 1200x630 |

Two rules worth keeping:

- **Never upscale.** `max-width` in the CSS should be no larger than the file's
  real pixel width. A photo stretched past its own resolution goes soft, and
  soft looks worse than small.
- **The grain is a PNG tile, not an SVG filter.** It used to be a live
  `feTurbulence` filter over the viewport. On a phone that is a filter the size
  of a poster, recomputed every paint, and iOS Safari gives up: the page comes
  back blank or the tab reloads itself. Do not "improve" it back into a filter.
