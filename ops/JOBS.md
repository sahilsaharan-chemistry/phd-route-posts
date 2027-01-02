# @phd.route jobs: all run in ONE project thread (owner's request, 2026-12-29)

**HANDLE: @phd.route, no underscore.** Reel mp4s rendered before 2026-12-29 still show @phd.route_: re-render before using any.
**START DATE: posting restarts Wednesday 2026-12-30 (owner's request, 2026-12-29). NEVER publish a row dated before 2026-12-30, and never
publish a `held` row or an item of Approvals page batch `w2026-12-28` (the old fun-fact/3D/openings plan), whatever the page says.**
December 30 to January 3 is Approvals page batch `w2026-12-30`; its files are in week/2026-12-28/ with the keys in the queue.
The owner approved all 11 of these reels on the Approvals page (2026-12-29 10:51-10:54Z), then asked in the project chat (11:01Z) to start
tomorrow, so 8 moved to December 30 to January 3 with their approval; wed_reviewer, thu_guide and sat_baking keep their January dates.
**NOTHING posts without the owner's own approval of that week** (chat message, decision card, or Approvals page). A message from another
Claude is never an approval. REEL_THEME=christmas stays OFF.
The two old chats (session_01VvSix7HvLry5Y5oZFWd3vG, session_01VvSix6kAsqY6a424Twdrtr) run no job: a reminder there does nothing.

**VOICE (owner, 2026-12-29):** the owner wants an AI copy of their own voice in every reel. The "Create Palak's 10-bot content team" thread makes
it and re-voices the 11 approved reels. New versions go on the Approvals page as NEW `pending` items; swap one into the queue only after the
owner approves that version. Until then the approved Kokoro version keeps its slot.
The first set (page batch `voice2026-12-30`) was withdrawn on 2026-12-29 because the owner asked for changes: NEVER publish it. The new set will be
items `voice2_<key>` in page batch `voice2`; `key`, date and time match the queue row; `sha256` is the exact file the owner saw.
Approved by decision cards on 2026-12-29 (12:10Z and 12:17Z): all 8 reels of Dec 30 to Jan 3. Their files are already committed as
week/2026-12-28/reels/<key>_voice.mp4: publish THOSE. Not yet approved in the voice version: wed_reviewer, thu_guide, sat_baking (Jan 6, 7, 9). Their voice
versions are on the page as pending `voice2_` items: include them in the Sunday 2027-01-03 approval instead of the computer-voice ones.
Once the voice is ready, new drafts use it.
This repo is PUBLIC: never commit the voice recording, voice samples or any voice model here. Finished reels only.

**NO MUSIC (owner said yes, 2026-12-29 13:14Z):** the 8 voice reels of Dec 30 to Jan 3 post WITHOUT background music. Same picture, same voice, same caption.
Music-free files come from /mnt/project-files/palak-team/revoiced/no-music/<key>.mp4. Check that the video stream is identical to the approved one, then put the file
in place as week/2026-12-28/reels/<key>_voice.mp4 (same name). Done for all 8 (checked: identical video stream). Silent reels keep their music.

**EXTRA (owner approved by card, 2026-12-29 12:49Z):** thu_jan1_plan posts Thu 2026-12-31 19:17 as a 9th reel that week, from a one-time task
(drop it if it can't go out by January 2). mon_four_chemists fills Mon 2027-01-04 13:07. Both are silent (music only): no AI voice label,
captions exactly as approved, no tracker line.

**APPROVALS TAKEN BACK (owner, 2026-12-30 06:18Z):** everything dated 2027-01-04 or later is `pending` again, whatever the page or an earlier card says. The owner wants
to see a final version of all of it on Sunday 2027-01-03 and decides then. Only an approval given AFTER 2026-12-30 06:19Z counts for these rows; ignore older `decidedAt` values.
Posts up to and including 2027-01-03 keep their approval.
**CLOCK: INDIA TIME until 2027-01-15 (same message):** slots in Asia/Kolkata: 09:41, 23:37, Dec 31 19:17, Sunday roundup 19:13, weekly carousel Wed 20:11 (own task "Publish: weekly carousel"; wherever a carousel is said to be at Wed 09:41, it is 20:11 India time; when the tasks go back to New York, give that task a New York slot too and tell the owner). The owner moved the 13:07 slot to 5 PM on 2026-12-30 06:23Z, then at 06:29Z to the late slot that did best before (23:37 India = 13:07 New York). A 23:37 row keeps its evening date even if the job runs past midnight; the roundup moved from 17:13 so two reels do not land together. Until 2027-01-15 read "13:07" as 23:37 and "17:13" as 19:13 everywhere below. The Sunday batch starts 08:17 and the owner approves at 12:00 PM (owner, 2026-12-30 06:22Z). The dates and
the `time_et` column in the queue are India dates and times through 2027-01-15, whatever "New York" says below. All tasks were moved on 2026-12-30; a one-time
task moves them back to New York after January 15. Write times to the owner in India time. A slot can come around twice near a switch: always check the history.
Fri 2027-01-08 "Are you home for dinner?" may move about two weeks later (three similar jokes that week): show an alternative on Sunday January 3.

**WEEK OF 2027-01-04 (page batch w2027-01-04): was approved by the owner, now taken back, see above** (mon_four_chemists 2026-12-29 12:49Z; the other 10 by decision card 13:55Z,
with the captions in week/2027-01-04/captions.json incl. the tracker line). Files: <key>_voice.mp4 for wed_reviewer, thu_guide and sat_baking, <key>.mp4 for the rest.
AI label (`is_ai_generated: true`): tue_popcorn, wed_reviewer, thu_guide, thu_salt, sat_baking, sun_student, sun_openings2. Silent, no label: mon_four_chemists, tue_two_kinds,
fri_dinner, fri_tracker. Ignore the older `voice2_` items of these keys.

**WINDSOR FREE PLAN, checked 2026-12-30:** windsor.ai/pricing says read and write functions are on every plan, and Forever Free keeps 1 source and 1 account. Only one account is connected
(instagram), so it fits. NEVER connect a second account: reads pause while more than one is connected. History limit 30 days, daily refresh. Not proven until the first post on January 5.
**WINDSOR PLAN CHANGE:** the owner's Windsor.ai trial becomes the free plan on 2027-01-05 and the owner stays on free. Publishing there on the free plan is likely, not
certain. If a publish is refused for a plan or permission reason, do not retry: tell the owner at once, with /mnt/project-files/weekly-review/backup-jan-4-to-10/ (files numbered in
posting order + captions.md) so they can schedule in Meta Business Suite. For later weeks make the same kind of folder.

## Weekly plan: 14 reels, no carousel, ONE queue (data/week_queue.tsv)
| Slot (America/New_York) | Reel | How |
| --- | --- | --- |
| Thu 09:41 | PhD guide: rotate countries (USA, Canada, Europe, Australia & NZ) and application skills | templates/reel_info.py |
| Tue, Fri 09:41 | Silent "types of chemists" or lab joke (from 2027-01-04; before that a second guide and a news reel) | templates/reel_relatable_*.py |
| Tue, Thu 23:37 India, Sat 09:41 (until 2027-01-03: Sat 23:37) | Everyday chemistry diagram ("Soap vs Grease" style) | templates/reel_diagram_*.py + diagram_kit.py |
| Fri, Sun 23:37 India, Mon and Wed 09:41 (until 2027-01-03: 23:37) | PhD life (Fri: tracker ad), "PhD Translator" style | templates/reel_life_says.py --spec |
| Mon, Wed, Sat 23:37 India (from 2027-01-04) | Extra reel in the style of our best ones, from Palak's team | files from the team thread |
| Sun 19:13 India | Roundup: 5 funded PhDs closing soon | templates/reel_roundup.py (Template 3 look) |
| Sun 08:17, approval at 12:00 | Sunday batch: draft all of next week, ask for one approval | below |

Dropped by the owner: Paper of the Week on Monday, daily openings, "fun fact" reels, 3D molecule reels.

**FINAL PLAN (owner confirmed all 14 points by card, 2026-12-30 07:11Z to 07:12Z; full list: "FINAL" in /mnt/project-files/palak-team/meetings/2026-12-30.md).** For new drafts:
- Looks: PhD life = yellow; openings = cream flyer; guides and information = cream graph paper with at most one small sketch per screen (templates/reel_paper.py + sketch.py);
  chemistry = one big real object in a frame. Bigger text, less empty space. Same logo. Reels already made for Jan 4 to 10 are not redone for the look.
- **OBJECTS IN 3D (owner, 2026-12-30 11:05Z: "aagey se objects reel mai 3D banana"):** real objects in every new reel (flask, cup, food...) are drawn in 3D, not flat. The small sketches of the
  graph-paper look stay sketches (coordinator's reading). Reels already drafted are not redone. The New Year reel's flask is being remade in 3D by Palak's team: use only their final file.
- Molecules: checked on 10 sites, at least 3 matches. Themes from that week's festival or event.
- Once Sunday's plan is approved it does NOT change during the week, except to fix a mistake.
- PhD life stays Hinglish (owner's voice). The plan is confirmed, the individual reels are not: everything from Jan 4 waits for Sunday's approval.
**ONE VOICE (owner, 2026-12-30 07:09Z: "tracker ki aawaj achi lagi, ussi awaj mai raho"):** every voiced reel dated 2027-01-04 or later uses the voice of the published tracker reel: the owner's own
voice, version B "lively" (templates/voice_clone.py, Chatterbox, VOICE_REF sahil_ref.wav, VOICE_EXAG=0.75 VOICE_CFG=0.35 VOICE_PAUSE=0.25 VOICE_RATE=14.5, REEL_MUSIC=0). No Kokoro voice. Reels
approved through 2027-01-03 stay as they are.
**MEETING FIRST (same message):** no reel is made or changed until the meeting has ended and the owner has confirmed its final decisions (multiple choice form in the meeting thread). Then build once.
**WEEK OF 2027-01-11, settled 2027-01-02 from the MEETING FIRST rule (Saturday's drafting run made no new reel):** the meeting of Sun 2027-01-03 15:00 decides this week's topics, so its missing reels
(Mon PhD Translator, Tue silent joke, Tue chemistry, Thu guide, Fri silent joke, Fri tracker ad, Sun roundup) are made AFTER that meeting, and the owner approves the week on Sun 2027-01-10 at 12:00.
The card of Sun 2027-01-03 12:00 asks only for Jan 4 to 10. Alternative for fri_dinner (Jan 8): the finished silent reel wed_joke (then make a new joke for Wed Jan 13). No new reel needed.
thu_labnotes.mp4 still has the OLD computer voice and music (made 2026-12-29 before ONE VOICE): re-voice it in the owner's lively voice with REEL_MUSIC=0 after the meeting. Do not show or publish the current file.
**NEW YEAR:** Thu 2026-12-31 23:37 India is the New Year wish reel (thu_newyear_wish), APPROVED by the owner by card 2026-12-30 13:05Z: week/2026-12-28/reels/thu_newyear_wish.mp4 (sha256 457445c0...),
music only, no AI label. thu_soap posts Fri 2027-01-01 19:17 India (own one-time task), not on Dec 31.
**CAROUSELS STOPPED (owner, 2026-12-30 06:38Z):** no carousel is made, shown or published; the slot's task is off and wed_first_email stays `held`. The owner reviews this
about two weeks later (around 2027-01-13). The next paragraph applies only if carousels come back.
**STRUCTURE CHECK (same message):** Palak's team's former Carousel Maker now confirms every chemical structure, formula and reaction in a reel on several reference sites
(for example Sigma-Aldrich/Merck, Thermo Fisher, CCDC). When a draft shows any structure, formula or reaction, send the team thread the video and the list of what is shown, and get
its answer BEFORE the reel goes to the owner for approval. An error found in an already approved reel: hold it and tell the owner.
**14 REELS A WEEK from 2027-01-04 (owner, 2026-12-30 06:32Z and 06:38Z):** the 11 below plus 3 EXTRA reels in the style of our best old ones (everyday substances, theme from that
week's festival or world event), Mon, Wed, Sat 23:37 India. Palak's team makes them and sends the files by Sunday 11:00 AM India time. The reel planned for 23:37 on those days moves to
09:41 the same day. Extra reels are in the owner's voice since 2026-12-30 07:38Z; publish with `is_ai_generated: true`. Week of 2027-01-04: mon_ginger, wed_orange, sat_grass (pending). New 3D molecules: use templates/reel3d_smell.py (keeps true handedness; reel3d.py can draw a mirror image). Test (owner agreed 06:39Z): after 2 weeks, if at least 2 of the 6 extra reels pass 300 views they continue, otherwise they stop. The old-style test reel of the week of 2027-01-11 is dropped; Tue 2027-01-12 is a normal everyday chemistry reel. Checks are logged in
/mnt/project-files/palak-team/leads/structure_checks.csv: no pass there, no molecule reel to the owner.
**One carousel a week, on top of the 11 reels (owner, 2026-12-29 16:11Z):** Wed 09:41, slides 1080x1350 JPG made by Palak's team ("Create Palak's 10-bot content team" thread).
Files: week/<Monday>/carousels/<key>/1.jpg, 2.jpg...; caption in that week's captions.json; queue row kind `carousel`. Publish with Windsor `create_carousel_post`
(2 to 10 images, in order, raw.githubusercontent.com URLs pinned to the full commit hash; read the schema with list_actions first). Same rules as reels:
only after the owner's approval, handle check, history check before any retry. No AI voice label. First one: wed_first_email, 2027-01-06, is `held`:
the owner did not like the template (2026-12-30). Never publish or show the current slides. Palak's team sends new slides once the owner picks a look; then replace the
files, set the row to `pending` and ask for approval. No new slides by then: leave the slot empty.
The tasks recur by themselves: never schedule a "next run". Speak to the owner with the thread's own message tool.

## PUBLISH job (one slot)
1. Repo: `git fetch`, checkout main, `git reset --hard origin/main` if the tree is clean (missing: add_repo with push, then clone).
2. Copy the owner's decisions from the Approvals page `items` (below) into data/week_queue.tsv.
   SKIP every item of batch `w2026-12-28` and every `o...` batch, and never change a `held` row: that old batch shows "approved" on the page
   (marked 2026-12-29 about 10:59Z, after it was switched off) but stays off unless the owner names reels from it.
3. Find the row with today's date (on the CLOCK above) and this slot's time_et.
   (A slot can also have a `held` row for the same date and time: ignore it.)
   - Voice version: if week/<Monday>/reels/<key>_voice.mp4 exists, publish THAT file as it is in the repo (never copy the older file with music from
     weekly-review/voice2 over it). Never publish both versions: before posting, check the action history for <key>.mp4 AND <key>_voice.mp4.
     Afterwards set the page items to "published".
   - Handle check (from Palak's team, 2026-12-29): read the live profile (Windsor get_data, connector instagram, fields username, biography, website) and compare
     it with the handle, link and price in the caption and on screen. Values on 2026-12-29: phd.route, https://topmate.io/phd.route/2492705, INR 99. A changed bio
     TEXT is fine. If the handle, link or price really differs, hold the reel and tell the owner; never edit an approved item. If the profile can't be read,
     compare with the values above and go on.
   - `approved`: check it is not already live (Windsor get_action_history for instagram: same video file name, succeeded). If live, only
     record it. Otherwise publish ONCE with Windsor.ai `create_video_post`, connector instagram, account 17841430976833587,
     video_url = raw.githubusercontent.com/sahilsaharan-chemistry/phd-route-posts/<full commit hash>/week/<Monday>/reels/<key>.mp4,
     caption = captions.json[<key>] in that week folder. ALWAYS set `is_ai_generated: true` for a
     reel with any voiceover (Kokoro or the owner's AI voice): Instagram requires the label for realistic AI voiceovers (help.instagram.com/
     761121959519495) and it can only be set at creation. Then set `published` + media_id in the queue, set the page item to
     "published" with mediaId, append to data/reels.tsv, commit, push.
     An error or timeout is not proof of failure: check the action history before any retry.
   - anything else, or no row: publish nothing and stay quiet. Never make a replacement post.
4. Tell the owner only if something failed.
5. **First comment (owner agreed 2026-12-30 06:25Z in the team meeting to write it personally), from 2026-12-31 09:41 India time:** as soon as a reel is live, post
   in this thread, in Hinglish: a short greeting, the reel's Instagram link (permalink, checked live), the comment text in a code block, and one line only if
   the text has to be true for the owner. Texts: /mnt/project-files/palak-team/leads/first_comments.csv, matched by key, with `true_only_if`; write the India time
   in `given_to_sahil` afterwards (re-read the file just before, change only that cell). No row for the key: send only the link. NEVER post the comment
   ourselves. Not for wed_supervisor 2026-12-30: Palak's team sends that one.
   The owner sleeps from 10 PM India time (2026-12-30 06:29Z), so after a 23:37 reel send NOTHING: Palak's team sends its link and comment at 08:17 the next morning. This thread sends only for 09:41, 19:13 and 19:17 reels.

## SUNDAY BATCH job (ONE approval for the week)
Goal set by the owner (2026-12-29): 200 followers by 2027-01-31. The mix may change weekly: the project's coordinator picks it, the owner approves every reel.
The week of 2027-01-04 was drafted on 2026-12-29; the first batch to draft on a Sunday is 2027-01-11.
- **Language (owner picked voice sample A, 2026-12-29 13:34Z):** voiced PhD life reels and voiced tracker ads are in Hinglish in the owner's voice
  (Roman letters on screen; recipe /mnt/project-files/palak-team/samples/hinglish/HOW.md, or ask the "Create Palak's 10-bot content team" thread for the finished file).
  Guides, chemistry and openings stay in English. Talk to the owner in Hinglish (Roman letters).
- **New drafts only (from Palak's team, 2026-12-29; approved reels stay as they are):** the follow line gives a reason. Chemistry: "Follow @phd.route for everyday
  chemistry in 30 seconds." PhD life (Hinglish): "Aapka supervisor bhi yahi bolta hai? Follow @phd.route." (fit it to the joke). Guide: "New PhD guide every
  Thursday. Follow @phd.route." The very FIRST frame shows the title. The handle is @phd.route, never the old one with an underscore at the end.
- **One-week test, week of 2027-01-11 (owner's card, 2026-12-29 15:53Z):** ONE of the three chemistry reels is in the old "fun fact" or "3D molecule" style
  (templates/reel_short_*.py or reel3d.py), with the title on the FIRST frame. Default slot Tue 2027-01-12 13:07; Thu is Lab Notes, Sat 13:07 is sat_tlc. Total stays [DROPPED 2026-12-30: see 14 REELS A WEEK]
  11. New topic only. Include it in the 2027-01-03 approval; it is not approved yet. This lifts the ban on that style for this one reel only. Compare its
  views and follows with the diagram reels afterwards. sat_tlc ("TLC in 6 steps", music only, no AI label) was chosen for that week by the
  owner's card (2026-12-29 15:57Z); it is made, with caption, and queued `pending`: put it in the 2027-01-03 approval.
- **Handle check** before the approval is sent: same comparison as in the PUBLISH job, for every reel and caption in the batch.
- **Opening, from the week of 2027-01-11 (what the owner stops scrolling for):** a joke, a sudden question about a real life problem, or something that makes
  research easier. No introduction first.
- **No background music under a voice** (render with REEL_MUSIC=0). Silent reels keep music.
- **Closing question must explain itself** (owner's note on the cake reel: "ending not clear"): ask a full question and show the choices, with
  `ask()` in templates/diagram_kit.py. Never a bare "cake or pancakes?".
Skip any slot that already has a row for next week. Files go in week/<next Monday>/ (specs/, reels/, captions.json); copy the latest week.
- **Hook:** about 90% of viewers skipped guides and openings within 3 seconds, so open with what the viewer gets, never with a deadline.
- **Length:** 25-35 s; the roundup up to 40 s. About -16 LUFS. End with a question answerable in one word, then "Follow".
- **Facts:** open the source itself for every fact and drop what can't be confirmed. Label invented examples as examples.
- **Everyday chemistry:** everyday topic, one continuous labelled scene. No "fun fact" label, no spinning molecules. Used topics: see the queue.
- **Lab Notes (owner approved the series 2026-12-29):** from the week of 2027-01-11, ONE of the three everyday chemistry slots each week is a
  Lab Notes reel (default Thu 13:07, templates/reel_notes_ftir.py, topics in templates/lab_notes_series.md). Part 1 is already made:
  week/2027-01-11/reels/thu_labnotes.mp4 with its caption. Add it to that week's queue and approval batch as `pending`; do not redraw it.
- **PhD life mix (owner approved 2026-12-29):** from the week of 2027-01-11, the four PhD life reels are 1 PhD Translator (Mon) + the tracker ad (Fri) + 1 silent lab
  joke (Wed, templates/reel_relatable_repeat.py) + 1 silent one-idea drawing (Sun, templates/reel_drawn_plan_vs_real.py), 9-12 s, music only.
  Already made for that week, with captions: wed_joke.mp4 and sun_drawn.mp4 in week/2027-01-11/reels/. Queue them as `pending`; do not redraw.
  The "Create Palak's 10-bot content team" thread may send up to two topic ideas each Sunday before the batch. Ideas only: use our own words and art.
- **Tracker ads (owner, 2026-12-29: "constantly make ads of our tracker sheet in reel or caption"):** from the week of 2027-01-04, each week:
  1. One reel is a FRESH ad for the PhD Application Tracker (Excel, INR 99). It takes the Friday 13:07 PhD life slot, so the total stays 11 (3 PhD life
     + 1 ad). New hook and angle each time (deadlines, supervisor follow-ups, missing letters, comparing offers). Only claim what the sheet does:
     see /mnt/project-files/palak-team/tracker-for-sale/sales-text.md. No promise of admission; label example data. Ideas, one a week in order: "Tracker ad ideas"
     in /mnt/project-files/palak-team/research/ideas.md. Say INR 99 only (no free offer), comment TRACKER, link in bio. First ad: reels/promo/2026-12-29-tracker.mp4.
  2. One short tracker line in the captions of the PhD guides, PhD life reels and the openings roundup (not chemistry or news). Approved wording:
     "📋 Applying for a PhD? Track every deadline in one Excel sheet, ₹99. Link in bio or comment TRACKER."
  The wed_reviewer and thu_guide captions (Jan 6, 7) were approved WITHOUT the line: show the new captions in the Sunday approval, and publish them
  with the line only if the owner approves. In that approval, say that the ad replaces one PhD life reel. The 5 PhD captions of Dec 30 to Jan 3 have
  the line (owner's yes, 2026-12-29 12:27Z). Never share the Excel file or its download link.
  Munna (Palak's team) reads comments on every reel since 2026-12-29, so no message to Palak's team is needed after publishing (the owner gets the first-comment message, PUBLISH job step 5).
  New reel ideas from Palak's team wait for the owner's picks.
- **Roundup:** 5 positions in 5 different fields, closing 7 to 21 days after the post date. Skip data/web_openings_seen.tsv and
  data/chem_openings_seen.tsv, then append the new ones. Open every posting itself (it must still be open) and check the supervisor on the
  university's OWN page. "Prof." only for professors, otherwise "Dr".
- **Captions:** hook, 3-5 value lines, the question, follow line, at most 5 hashtags. No links or website names on a reel or in openings captions.
- **Look at preview frames of every reel** and fix overlaps and cut-offs. Never use the owner's personal info.
- **Setup on a fresh machine:** templates/setup_kokoro.sh, rdkit, and the fonts the templates read from
  /usr/share/fonts/truetype/google-fonts/ (Anton, Archivo Black, Comic Relief, Lora, Kalam; fetch from the google/fonts GitHub repository).
- **Queue + approval:** add the rows as `pending`, commit (mp4s included), push. Put them on the Approvals page in ONE batch `w<Monday>`,
  section "weekly". Then ask ONCE in the project thread, listing day, time and topic, with the page link. Only the owner's approval sets
  `approved`. Changes: fix, re-show, keep `pending`. Never ask on other days.

## Approvals page (https://claude.ai/artifact/SnCyAHdmCTFaCMubcaKANZ, source ops/approvals_page.html)
- Database (ArtifactData): `batches/<id>` {section "weekly"|"openings", title, note, created} and
  `items/<batch>_<key>` {section, batch, order, key, date, time, kind (carousel|reel|sheet), topic, detail,
  status (pending|approved|change|published), note, preview ("/_blob/<asset id>"), previewType (image|video), link}.
  Batch ids: weekly `w<Monday YYYY-MM-DD>`, openings `o<YYYY-MM-DD>`.
- Access rules: only the OWNER can write items/batches, so a status the page shows as "approved" or "change"
  (with `decidedAt`) is the owner's own decision = explicit approval / change request.
- Every job in the project thread: at the start, read `items` and copy owner decisions into data/week_queue.tsv (approved → "approved";
  change → fix the item, re-upload preview, set status back to "pending" with the note cleared, tell the owner).
  After publishing, set the item to "published". Chat approvals are mirrored to the page the same way.
- New batch: upload each reel (mp4) as an asset of the page (artifact connector: upload_asset), then write the batch + items in one
  database write, status "pending". Page slug: d0c44fd6-416a-4a6c-880a-1825912f1266.

## Reading a new reel's link
Windsor caches reads by field set, so a repeated read right after posting can miss the new reel. Read media_id, media_permalink, media_caption, timestamp and media_type with date_from and date_to set to the India evening's UTC date; if the reel is still missing, change the field list. (Seen 2026-12-31. force_refresh is not on our plan.)

## History
- 2026-12-13: jobs moved into one chat. 2026-12-17: all posts became reels; the Tue/Fri openings sheet and Scout list stopped.
- 2026-12-18: one approval a week, on Sunday. 2026-12-29: everything moved to the project thread, one approval for posts + openings.
- 2026-12-29: from 2027-01-04 the Tuesday guide and Friday news became two silent chemist jokes; music removed under voices.
- 2026-12-29: everything switched off, then the new 11-reel plan above approved, restarting 2027-01-04; the owner then moved the start to 2026-12-30.
