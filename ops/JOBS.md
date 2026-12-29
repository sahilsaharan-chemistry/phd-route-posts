# @phd.route jobs: all run in ONE project thread (owner's request, 2026-12-29)

**HANDLE (owner approved 2026-12-29): the account is @phd.route, no underscore.** Templates and unposted captions are updated. Reel mp4s
rendered before 2026-12-29 still show @phd.route_ on screen: RE-RENDER any of them before publishing.

**PAUSED 2026-12-29 (owner: "Switch off everything from all schedule"). Every scheduled task is off. Publish and draft nothing,
including rows already marked approved, until the owner asks to start again. Then remove this note and turn the tasks back on.**

On 2026-12-29 the owner moved the weekly posts and the PhD openings into the "PhD Route" project, to approve
both together. ALL jobs run in that project's thread (session "PROJECT THREAD" below) from recurring scheduled tasks.
**The two old chats (session_01VvSix7HvLry5Y5oZFWd3vG and session_01VvSix6kAsqY6a424Twdrtr) no longer run any job.
If a reminder fires in one of them, do nothing: do not publish and do not schedule a next run (it would double post).**

| Job | When (America/New_York) | Queue |
| --- | --- | --- |
| Publish: Paper of the Week | Mon 08:17 | data/week_queue.tsv, time_et 08:17 |
| Publish: daily info reel | daily 09:41 | data/week_queue.tsv, time_et 09:41 |
| Publish: fun-fact reel | Mon/Wed/Fri/Sun 12:37 | data/week_queue.tsv, time_et 12:37 |
| Publish: 3D molecule reel | Tue/Thu/Sat 13:07 | data/week_queue.tsv, time_et 13:07 |
| Publish: PhD opening reel | daily 17:13 | data/openings_reels.tsv |
| Sunday batch: draft ALL of next week | Sun 15:23 | both |

The tasks recur by themselves: never schedule a "next run". Speak to the owner with the thread's own message tool.

## PUBLISH job (one slot)
1. Repo: `git fetch`, checkout main, `git reset --hard origin/main` if the tree is clean (missing: add_repo with push, then clone).
2. Copy the owner's decisions from the Approvals page `items` (below) into the queue files.
3. Find today's row (New York date) for this slot.
   - `approved`: check first that it is not already live (Windsor get_action_history for instagram: same video file name,
     succeeded). If it is live, only record it. Otherwise publish ONCE with Windsor.ai `create_video_post`, connector
     instagram, account 17841430976833587, video_url = raw.githubusercontent.com/sahilsaharan-chemistry/phd-route-posts/
     <full commit hash>/<path>, caption from the file:
     - weekly: week/<Monday>/reels/<key>.mp4, caption = captions.json[<key>] in that week folder
     - openings: reels/openings/<key>.mp4, caption = reels/openings/<key>.caption.txt
     Then set `published` + media_id in the queue, set the page item to "published" with mediaId, append weekly reels to
     data/reels.tsv (and daily info reels to data/daily_posts.tsv), drop a used topic from data/funfact_queue.tsv, commit, push.
     An error or timeout is not proof of failure: check the action history before any retry.
   - `pending`, `published` or no row: publish nothing and stay quiet. Never make a replacement post on a publish run.
4. Tell the owner only if something failed.

## SUNDAY BATCH job (weekly posts + PhD openings, ONE approval)
Skip whichever half already has rows for next Monday.
**A. 15 weekly reels** in week/<next Monday>/ (use the latest week folder as the model; no carousels):
- Mon 08:17 Paper of the Week: notable chemistry paper from the last ~10 days, major journal, checked against the publisher/university.
- 09:41 daily info reel (templates/reel_info.py, spec in specs/<key>.json): Mon USA, Tue Canada, Wed Europe, Thu Australia & NZ
  (a NEW angle each week), Fri AI-in-chemistry news, Sat AI skill for researchers, Sun application skills.
- Tue/Thu/Sat 13:07 3D molecule (templates/reel3d.py, ~18-20 s, molecule not used recently, see data/reels.tsv).
- Mon/Wed/Fri/Sun 12:37 fun fact (templates/reel_short_*.py + short_runner.py, 25-35 s); topics from data/funfact_queue.tsv first.
- captions.json: hook, 3-4 value lines, a question, follow line, 3-5 hashtags.
**B. 7 PhD opening reels**, one position each: Mon Chemistry, Tue Biology, Wed Astronomy, Thu Physics, Fri Computer Science & AI,
Sat Engineering, Sun Earth & Climate Science. Regions: USA, Canada, Europe, UK, Australia, New Zealand.
- Pick the verified opening with the SOONEST deadline that is at least 7 days after that reel's post date ("open until filled"
  only if posted that month and nothing dated exists). Skip data/web_openings_seen.tsv and data/chem_openings_seen.tsv.
- Open every posting itself, never rely on search snippets (EURAXESS, Nature Careers, jobs.ac.uk, FindAPhD, AcademicPositions,
  jobRxiv, EGU/AAS jobs, university portals). Verify the supervisor on the university's OWN profile page (exists, works there,
  works in that field); drop anything unverifiable. "Prof." only for professors, otherwise "Dr".
- templates/reel_openings.py (Template 3 retro flyer look, no other style). Write reels/openings/<YYYY-MM-DD>-<slug>.json (fields in the
  script's docstring; topic <=4 words, about <=14 words, next_subject = following day's subject).
- Caption (<key>.caption.txt): copy the structure of the latest one (days left, position, project, deadline, "Supervisor verified on
  the official university page.", question, weekly-subjects follow line, ~10 hashtags).
**Fonts first:** the templates read /usr/share/fonts/truetype/google-fonts/ (Anton, Poppins, Archivo Black, Lora, Comic Relief), which a fresh
machine may lack and setup_kokoro.sh does not install. Grep the templates for the exact file names/paths, fetch any missing ones from
the google/fonts GitHub repository, and check a preview frame shows the right fonts before rendering.
**Quality, both halves:** run templates/setup_kokoro.sh first; verify every fact on the web and drop what can't be confirmed; no links,
URLs or website names on a reel, and none in openings captions; look at preview frames of every reel and fix overlaps/cut-offs;
about -16 LUFS; strong first second; never the owner's personal info.
**Queue + approval:** add all 22 rows as `pending`, append the openings to data/web_openings_seen.tsv, commit (mp4s included), push. Put all 22 on the
Approvals page in ONE batch `w<Monday>` with section "weekly" (so its approve-all covers both), then ask ONCE in the project thread with a
day-by-day table and the page link. Only the owner's own approval (chat, decision card, or page) sets `approved`; changes: fix, re-show, keep `pending`.
Never ask on other days.

## ALL POSTS ARE REELS from 2026-12-21 (owner's request, 2026-12-17)
The owner asked for every post in reel format (Dec 2026 analytics: reels 56-1,332 views each, carousels 0-10).
- Rows at 08:17 (Paper of the Week) and 09:41 (daily post) now have kind "reel". Their publish jobs keep their
  times but publish like the reel jobs: video = week/<week-folder>/reels/<key>.mp4, caption = captions.json[<key>],
  raw.githubusercontent.com URL pinned to the full commit hash, Windsor.ai create_video_post (instagram,
  account 17841430976833587) as a normal reel. If a row's kind is "carousel" (older weeks), publish it as before.
- Weekly batch: make the 08:17 and 09:41 items as info reels with templates/reel_info.py (spec JSON in
  week/<Monday>/specs/<key>.json, see that script's docstring), plus the usual 3D and fun-fact reels. No carousels.
- Seasonal decor: export REEL_THEME=christmas before rendering adds twinkling string lights to every reel
  Owner (2026-12-19): keep it ON for the week of Dec 21 AND the New Year week (Dec 28 - Jan 3); New Year hooks welcome.
  Switch it off from the week of Jan 4, 2027 unless the owner asks to keep it.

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

## History
- 2026-12-13: jobs moved into one chat. 2026-12-17: all posts became reels; the Tue/Fri openings sheet and Scout list stopped.
- 2026-12-18: one approval a week, on Sunday. 2026-12-29: everything moved to the project thread, one approval for posts + openings.
