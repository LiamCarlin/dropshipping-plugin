# Image pipeline — why the store looks grainy, and the four places it happens

"The images are low quality" was raised three times on one build and had a
different cause each time. Work through these in order; each check is cheap and
they compound.

## 1. The `sizes` attribute — the usual culprit

An `srcset` without an accurate `sizes` is worse than no `srcset`. The browser
picks a candidate using `sizes`, **before layout**, so an under-declared value
makes it fetch a small file and upscale it into a large box.

```
sizes: '46vw'                                → picked the 480w candidate. Grainy.
sizes: '(min-width: 990px) 720px, 100vw'     → picked 1600w. Sharp.
```

Declare the **rendered CSS width at that breakpoint**, not a guess. Measure it
in the browser rather than reasoning about it:

```js
const i = document.querySelector('.gallery img');
({ displayed: i.clientWidth, dpr: devicePixelRatio,
   sizes: i.getAttribute('sizes'), natural: i.naturalWidth })
```

`natural` should be at least `displayed × dpr`. On a 2× screen a 639px-wide
image needs ~1278px of pixels.

## 2. Export quality — chroma subsampling, not the quality number

Default JPEG export subsamples colour (4:2:0), which destroys exactly the thing
these stores sell: soft skin gradients and fabric texture on a white ground.

```bash
convert in.jpg -sampling-factor 1x1 -quality 95 -strip out.jpg
```

**Never upscale.** Export at native resolution. If the source is 800px and the
slot needs 1600px, the answer is a better source image, not a bigger file — say
so rather than shipping a soft one.

## 3. Shopify stores a small master

Shopify never upscales. If the stored master is small, every `width=` request
returns the small file and nothing in the theme can fix it.

Check what's actually stored:

```js
const p = await (await fetch('/products/HANDLE.js')).json();
p.media.map(m => [m.src.split('/').pop().split('?')[0], m.width + 'x' + m.height]);
```

Watch for a **constant pixel area** across images with different aspect ratios
(e.g. everything near 318k px²) — that's a resize during import, not a
coincidence. URL-based CSV import is the common cause. Fix by uploading
full-resolution files directly to product media.

## 4. Your browser is lying to you

The most expensive false alarm on the build. `naturalWidth` reported 504px while
the server was serving 1122px, because the tab held a cached response from
before the images were replaced.

**Never diagnose resolution from a rendered `<img>`.** Fetch it fresh:

```js
const base = img.currentSrc.split('?')[0];
const b = await fetch(base + '?width=1600', {cache:'no-store'})
  .then(r => r.blob()).then(createImageBitmap);
({ w: b.width, h: b.height });
```

Do this for **every** gallery image before you tell the operator it's fixed. And
when it is fixed, tell them to hard-refresh — otherwise they see the cached
version and reasonably conclude you didn't do it.

Note: adding an unknown query parameter to a Shopify CDN URL for cache-busting
returns an undecodable response. Use `{cache:'no-store'}` on the real URL.

## Colourway galleries

When the gallery is reserved for colourways (three images per colour, swapping
on swatch click), the theme has to know which image belongs to which colour.

**Detect from the filename first, alt text second.** Filenames survive
re-uploading; alt text does not, and re-uploading images is exactly what you do
when fixing resolution. Name files `sand-1-full.jpg`, `espresso-2-styled.jpg`.

Fail open: if filtering would leave **zero** visible slides, show everything.
A gallery that silently empties is worse than one that shows too much.

## Before shipping

- [ ] Every gallery image: fresh-fetched natural width ≥ displayed × 2
- [ ] Every image exported at native resolution with `1x1` sampling
- [ ] Stored masters checked via `product.js` — no constant-area signature
- [ ] `sizes` measured in-browser at mobile and desktop, not assumed
- [ ] Colourway filter driven by filename, failing open
- [ ] Told the operator to hard-refresh
