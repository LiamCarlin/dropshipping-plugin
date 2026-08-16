# Veo 3.1 prompt construction for UGC

## Prompt formula

Written as flowing prose, not labels:

```
[Camera & framing] + [Character Bible verbatim] + [Action] + [Setting & lighting]
+ [Dialogue in quotes] + [Audio direction] + [Look & texture] + [exclusion clause]
```

Google's own five-part version is Cinematography + Subject + Action + Context +
Style/Ambiance. The UGC formula above is that, with a locked character block and an
audio slot added.

## Hard constraints

| Thing | Value |
|---|---|
| Clip length | 4, 6, or 8 seconds. 8s is the working unit |
| Aspect / resolution | 9:16, 1080p |
| Speech budget | ≤18 words per 8s clip; 14–16 sounds natural |
| Speakers | One per clip. Two-handers desync |
| On-screen text | Never ask for it. Veo garbles letterforms |

## The Character Bible

One 40–60 word paragraph, pasted **byte-identical** into every clip prompt. This plus a
reference image is the only thing keeping the face from re-rolling between generations.
Paraphrasing it between clips produces a different person.

Include: age, build, hair (color, length, styling), complexion detail (freckles, tan,
undereye shadow), exact wardrobe with colors, accessories, and voice —
*"speaks with a warm, slightly raspy mid-20s American voice, casual and fast."*
Never name a real person or celebrity.

## Dialogue syntax

```
She says, "I bought this to stop the 3pm crash and it just... worked."
```

Quoted, attributed, one speaker. Add delivery notes outside the quotes
("said flatly, mid-eyeroll" / "leaning toward the camera, half-whispering").

## Audio direction

Native audio is generated whether you specify it or not — so specify it, or you inherit
defaults. State three things: room tone, background sound, and whether music exists.
Silence is a choice: write *"no music, only room tone and the hum of the fridge."*

Sound effects: `SFX: the cap clicks open.`
Ambient: `Ambient noise: distant traffic through a cracked window.`

## Shot-on-phone realism

The tell that something is an AI ad is rarely the face — it's lighting that's too good
and framing that's too centered. Specify:

- front-facing phone camera, arm's-length selfie framing
- handheld with slight natural sway, small reframes mid-sentence
- uneven natural light: window light from one side, overhead kitchen light, car window light
- slightly imperfect framing, head not centered, mild wide-lens distortion up close
- no color grading

**Avoid** these words entirely: cinematic, film grain, dramatic lighting, shallow depth of
field, bokeh, crane shot, dolly, golden hour, professionally lit. If output still looks
like a commercial, *remove adjectives* rather than adding "realistic".

## Exclusions

Google recommends describing absence rather than bare negation. Do both:

Appended clause in the prompt body:
> "a clean frame with no captions, no subtitles, no on-screen text, no logos or
> watermarks, and no other people in the background."

Separate negative-prompt field:
> `subtitles, captions, text overlay, watermark, logo, distorted hands, extra fingers, warped product label, mouth desync, plastic skin, slow motion`

## Consistency features

- **Ingredients to Video** — feed 1–3 reference images (character, product, setting).
  Generate the character still first with Gemini 2.5 Flash Image (Nano Banana), prompted
  to look like an iPhone front-camera photo. Reuse that exact image for every clip.
- **First and Last Frame** — for a controlled move between two exact images.
- **Timestamp prompting** — multiple shots inside one generation:
  ```
  [00:00-00:03] Selfie shot, she pulls the jar out of a tote bag. SFX: zipper.
  [00:03-00:08] Close-up of her hands twisting the lid open on a kitchen counter.
  ```

## What Veo should NOT generate

Any close-up where the product's **label, logo, or packaging text must be legible** —
Veo will produce plausible-looking gibberish. Mark those shots for real footage: the
user's own phone video, supplier B-roll, or a still photo held for 1–2 seconds. Say this
plainly in the output rather than shipping a garbled label.
