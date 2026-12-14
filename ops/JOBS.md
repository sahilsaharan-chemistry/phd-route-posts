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
| PhD openings Excel sheet + T3 post | trig_01KcZmoGvjYNhjTkanm8297L | Tue/Fri 17:13 | next of Tue/Fri |
| PhD openings (Scout list) every 3 days | trig_01SZpBZAUkn2uqvRXhq4grj5 | day-of-month 1,4,7,…,31 at 14:23 | next day-of-month ≡ 1 (mod 3) |
| Sunday weekly batch | trig_01NaQZMQbbXrMMuvn9uswEEg | Sun 15:23 | +7 days |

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
