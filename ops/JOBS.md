# @phd.route_ jobs — all run in ONE chat (owner's request, 2026-12-13)

The owner asked that every job runs in the same chat instead of opening a new chat each time.
The original scheduled tasks are PAUSED (not deleted); their stored prompts are the job instructions.
Each job is now a one-shot reminder (send_later) delivered into the owner's main chat, and each run
re-schedules its own next run. Turn the paused tasks back on only if the owner asks.

| Job | Paused task (instructions) | When (America/New_York) | Next-run rule |
| --- | --- | --- | --- |
| Paper of the Week publish | trig_01G4KovmP9LnXC86by8uSK9i | Mon 08:17 | +7 days |
| Daily carousel publish | trig_01VNY8SR15r1gN23J4G5WF5V | daily 09:41 | +1 day |
| Fun-fact reel publish | trig_01U6Nun3RGMdRP9kVdckTww8 | Mon/Wed/Fri/Sun 12:37 | next of Mon/Wed/Fri/Sun |
| 3D reel publish | trig_01351hcYyNniWpLSGLsr3i4T | Tue/Thu/Sat 13:07 | next of Tue/Thu/Sat |
| Daily subject PhD-opening reel (Template 3 look, 1 position) | trig_01Tu2896MPF3Vt5gxvrqp236 | daily 17:13 | +1 day |
| Sunday weekly batch | trig_01NaQZMQbbXrMMuvn9uswEEg | Sun 15:23 | +7 days |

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

## How to run a job in this chat
1. Read the paused task's stored prompt (mcp__claude-code-remote__list_triggers, enabled=false) and follow it,
   with these overrides:
   - The repo is already at /home/claude/phd-route-posts: `git fetch && git checkout main && git reset --hard origin/main`
     (only if the working tree is clean; otherwise commit/stash first). Re-run add_repo/clone only if the folder is missing.
   - "This session" / "this chat" = this main chat. Approvals given here count; earlier approvals in this chat
     apply only to the items they named.
   - Anything that needs the owner (approval request, failure) → SendUserMessage here AND update the
     Approvals page (ops/approvals_page.html, published artifact) so it shows what is waiting.
   - PushNotification only when the owner must act or something failed.
2. FIRST schedule the next run of this same job with mcp__claude-code-remote__send_later (rule above, at the
   [America/New_York] local time), so the chain never breaks even if the job fails. Copy the reminder text,
   changing only the date.
3. Never publish anything without the owner's explicit approval.

## Approvals page (https://claude.ai/artifact/SnCyAHdmCTFaCMubcaKANZ, source ops/approvals_page.html)
- Database (ArtifactData): `batches/<id>` {section "weekly"|"openings", title, note, created} and
  `items/<batch>_<key>` {section, batch, order, key, date, time, kind (carousel|reel|sheet), topic, detail,
  status (pending|approved|change|published), note, preview ("/_blob/<asset id>"), previewType (image|video), link}.
  Batch ids: weekly `w<Monday YYYY-MM-DD>`, openings `o<YYYY-MM-DD>`.
- Access rules: only the OWNER can write items/batches, so a status the page shows as "approved" or "change"
  (with `decidedAt`) is the owner's own decision = explicit approval / change request.
- Every job: at the start, read `items` and copy owner decisions into data/week_queue.tsv (approved → "approved";
  change → fix the item, re-upload preview, set status back to "pending" with the note cleared, tell the owner).
  After publishing, set the item to "published". Chat approvals are mirrored to the page the same way.
- New weekly batch / openings sheet: upload previews (contact sheet per carousel, reels as mp4; openings: one item
  per sheet row with `link` = posting URL, kind "sheet") with Artifact asset upload (files must be inside the repo),
  then write batch + items with one ArtifactData batch, status "pending".

## Changes 2026-12-17 (owner's request)
- Old openings jobs STOPPED (reminders disabled): Tue/Fri Excel sheet + T3 post, and Scout list every 3 days.
  The Scout Google Sheet is stale (all rows from Dec 2025-Feb 2026).
- New: one PhD-opening reel per day, a different subject each day (Mon Chemistry, Tue Biology, Wed Astronomy,
  Thu Physics, Fri CS & AI, Sat Engineering, Sun Earth & Climate). One position per reel = soonest deadline.
  Template: templates/reel_openings.py (Template 3 slides on a 1080x1920 page + voice + subtitles).
  Queue: data/openings_reels.tsv. Each run publishes today's approved reel, then drafts tomorrow's.
  Its reminder chain lives in session_01VvSix6kAsqY6a424Twdrtr (the chat where the owner set it up).

## Weekly approval (owner, 2026-12-18/19)
- The owner approves the whole week ONCE, on Sunday. Daily openings-reel runs (17:13, chain in session_01VvSix6kAsqY6a424Twdrtr)
  only publish rows marked "approved" and never ask. Week of Dec 21-27: all 7 openings reels made and approved on 2026-12-19.
- TODO (must be done from the main chat, owner to ask there): add the 7 weekly openings reels (PART 2 of
  trig_01Tu2896MPF3Vt5gxvrqp236) to the Sunday weekly batch reminder so they join the single Sunday approval.
