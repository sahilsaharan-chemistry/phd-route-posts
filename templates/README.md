# @phd.route post templates

Render any carousel with:  `python3 templates/<script> slides.json outdir prefix`  (1080x1350 JPGs).

| Name | Script | Look | Use for |
| --- | --- | --- | --- |
| **Template 1 — Editorial** | `template1_editorial.py` | Cream grid paper, navy Lora serif headlines with a hand-drawn arrow, key words in bold italic with a mint highlighter swipe, line icons in mint tiles beside each point, @phd.route centred at bottom. No mascot. | PhD admissions tips, advice, career posts (default). |
| **Template 2 — Handwritten notebook** | `template2_notebook.py` | Ruled blue-lavender notebook page, red margin and spiral holes, red handwritten boxed titles and arrow headings, navy handwritten text, red boxed equations, red tick boxes, hand-drawn spectra, atom + @phd.route tag top-right. | Chemistry concept notes (spectroscopy, techniques, equations), AI-in-chemistry explainers. |
| **Template 3 — Retro flyer** | `template3_flyer.py` | Warm cream speckled paper, navy italic serif kicker, huge red-orange marquee letters with bulb dots, navy/red line-art doodles (flask, cap, books, atom, pencil), sparkles, wavy corner ribbons, navy rounded tab for the deadline. | New PhD openings: one field per slide (Prof. name, university, topic, deadline). No source links. |
| **Winter** | `template_winter.py` | Light blue sky, falling snow, snow-capped white cards, snowy ground. No mascot unless a slide sets `"mascot": true`. | Announcements, intro and seasonal posts. |
| **Template 4 — Sticker mascot** | `template4_sticker.py` | Soft-focus photo-style scene painted in code (library, chalkboard, lab, warm shelves), dark translucent text box, yellow handwritten title, white letter-spaced notes with yellow labels (Build/Tools/Learn), the lab-coat penguin as a white-outlined sticker, "Swipe !!" and paper-plane @phd.route tag; end slide with round penguin avatar, curved "PhD Route", question and like/comment/share/save icons. | Listicles: skills, tools, projects, tips ("5 things to ..."). |
| **Wrapped template** | `template_wrapped.py` | Music-recap parody (no third-party logos): black background, glowing lime/purple/orange/pink ribbons, lime sound-wave badge, lime italic kickers, huge white italic headlines, lime outline icons, penguin mascot, player card and ranked top-5 list. | Year-end recaps, fun relatable posts, trend formats. |
| **Template 5 — Paper of the Week** | `template5_paper.py` | Pale blue-lavender paper, watercolor wisps, lavender brush-stroke highlights, tall bubbly ALL-CAPS outlined lettering (violet / magenta / teal outlines), pastel DNA helix bands, line-art chemistry doodles along the bottom with the penguin inside a scribbled lavender heart. | Every Monday: one chemistry research article explained (big idea, method, key findings, why it matters, full citation). |

Slide JSON formats are documented at the top of each script; worked examples are in `examples/`.
Approved: Template 1 on 2026-12-06 (first post published). Template 2 saved on 2026-12-06.

## Template 6 — Clean Grid Guide (`template6_guide.py`)
PhD admission posts for USA / Canada / Europe / Australia & NZ (Mon–Thu daily carousel).
White grid paper, teal edge wave, green Poppins titles with two-tone icons, a drawn infographic
panel (`stats`, `timeline`, `checklist`, `compare`), four icon cards and a mint key-fact pill.
Cover: heavy headline with blue band + mascot at a desk with labelled books. CTA: icon rows,
mascot, navy "SAVE this post" pill. No website links or screenshots. Example: `examples/template6.json`.
Template 1 stays for Sunday application-skills posts (and Fri/Sat AI posts).

## From 2026-12-21: every post is a reel (owner's request)
**Info reel** (`reel_info.py`): admissions guides, Paper of the Week, AI news/skills and application tips as native
9:16 kinetic-text reels in the fun-fact style (cream grid, Anton keyword, subtitle pill, Kokoro voice, -16 LUFS,
loops to the opening). Spec JSON = scenes of {kw, say, vis}; visuals: title, stat, list, compare (with "big"), steps, card.
Scene 1 starts mid-animation so frame 1 (the thumbnail) already shows the hook. Aim for 25-35 s, 5-6 scenes, <=15 words per line.
`REEL_THEME=christmas` adds twinkling string lights to info, fun-fact and 3D reels.

## Everyday chemistry diagram (approved 2026-12-29)
Replaces the fun-fact and 3D molecule reels. Model: `reel_diagram_soap.py` ("Soap vs Grease"), shared runner `reel_story.py`.
One labelled scene that changes as the voice explains it: two-colour title, numbered tags, white subtitle box, 25-30 s.
Everyday topics only. No spinning molecules and no "fun fact" label. Ends with a question answerable in one word.
Shared drawing kit: `diagram_kit.py` (panel, tags, balls). More examples: `reel_diagram_apple.py`, `reel_diagram_cake.py`.

## PhD Translator, PhD life (approved 2026-12-29)
Model: `reel_life_says.py`, shared runner `reel_story.py`. Yellow dotted background, blue "says" and orange "you hear" bubbles, penguin.
A separate hook pair, 4 numbered pairs, then a recap that asks viewers to reply with a number. About 25 s.
Change STEPS, PAIRS, the hook pair, the bubble labels and the title for each topic. Kind humour only: no real people, no insults.
Other topics: `--spec topic.json` (examples: fri_family and sun_plans in `week/2026-12-28/specs/`).

## Weekly openings roundup (approved 2026-12-29)
`reel_roundup.py spec.json out.mp4`: five funded PhDs in one reel in the Template 3 flyer look. Example: `week/2026-12-28/specs/sun_openings.json`.

## Lab Notes series, FT-IR first (approved 2026-12-29, one reel a week)
`reel_notes_ftir.py`: notebook-style labelled reel that draws itself, runner `reel_story.py`. Part 1 is "Acetone or ethanol?".
New part: change STEPS, the title and the draw scenes. Keep the "simplified sketch" label on any curve that isn't measured data.
Topics 2 to 6, sources and quiz answers: `lab_notes_series.md` (topics 2 to 6 still need a fact-check).
Font: Kalam Regular and Bold (google/fonts `ofl/kalam`) in /usr/share/fonts/truetype/google-fonts/ofl/kalam/.

## Short silent reels (approved by Sahil 2026-12-29, from the week of January 11, 2027)
Music, no voice, 9 to 12 seconds. One of each a week, inside the four PhD life reels. Run `script.py out.mp4`, or `script.py --preview sheet.jpg`.
- `reel_relatable_repeat.py`: lab joke. Two short lines on top, a small scene acting it out below. Copy it for a new joke and draw a new scene.
- `reel_drawn_plan_vs_real.py`: one idea as one hand-drawn picture that draws itself. Copy it for a new idea.
- `reel_drawn_jan1_plan.py`: a day plan that writes itself line by line (New Year joke). Change ROWS for another day.
- `reel_relatable_four_chemists.py`: one question, four kinds of chemist. Change Q, SAYS and the drawings for the next one.
- `reel_silent.py`: shared runner. Handwriting font: `fonts/kalam` (OFL).
Jokes are kind, about the work and never about a person. Words, drawings and layout are our own.

## Owner's voice (Chatterbox, MIT licence, runs in our own container)
Off by default. When `VOICE_REF` is set, `kokoro_lines()` in reel3d.py sends every line to `voice_clone.py` and the reel re-times itself. If a line can't be made, the render stops, so the default voice never slips in.
Setup once: `python3 -m venv /tmp/voice/v`, then `pip install --index-url https://download.pytorch.org/whl/cpu torch==2.6.0 torchaudio==2.6.0` and `pip install chatterbox-tts "setuptools<81" faster-whisper num2words`.
Run any template with `VOICE_REF=<private reference wav> VOICE_PY=/tmp/voice/v/bin/python VOICE_CACHE=/tmp/voice/cache python3 templates/<script> ...`.
- Background music: `REEL_MUSIC=0` gives voice only, `REEL_MUSIC=0.3` a quieter bed.
- Style: `VOICE_EXAG` (expression), `VOICE_CFG` (lower = slower), `VOICE_PAUSE` (seconds between sentences), `VOICE_RATE` (letters per second, evens out the speed between lines). Calm: 0.4, 0.3, 0.45, 12.5. Lively: 0.75, 0.35, 0.25, 14.5.
- About 5 s of work per second of speech. At most 2 renders at once: each needs about 5 GB of memory.
- Read the log. `CHECK` means the transcript differs from the script: look at that line before using the reel. Very short openers ("Quick chat?") are the weak spot.
- NEVER commit the recording, the reference wav, the cache or a model. This repo is public. Only for the owner's own reels.
- Post with Instagram's AI label on (`is_ai_generated: true`).
