# Running the four YouTube channels with the YouTube agent

Chol, 2026-12-31: use the YouTube agent to run these four channels. It is the `yt-*` skill pack
(Jakeschincariol/youtube-agent-skill, MIT). There is no `/YouTube-agent` command: call the `/yt-*` ones.
The pack writes and scores. It cannot post. Posting goes through the tools below, under the standing approval in step 4.

| | Quiet Wealth | Chronicles of MotherLand | Big Chocolate Papi | Star Explorers |
|---|---|---|---|---|
| Handle | @QuietWealthNSMH | @ChroniclesofMotherLand | @bigchocolatepapi | @StarExplorersNSMH |
| Makes | Money documentaries, Shorts | African history, Shorts | Cartoon family reels as Shorts | Backyard Orbiters, kids songs and cartoons |
| Speaking to | Adults 22-45 building wealth | Diaspora and history fans 18-44 | Dads and husbands 28-45 | Children 2-8 and their parents |
| Voice rules | `channel-2-business-money-docs/prompts/script_style.md` | `channel-1-african-history/prompts/script_style.md` | `big-chocolate-papi/brand/voice.md` | `backyard-orbiters/` series files |
| Narrator | Kokoro am_michael (free) | George through vidIQ (credits) | Family cast voices | Family cast voices |
| Posts through | Upload-Post Basic, profile `starexplorers` | vidIQ | Upload-Post Basic, profile `QuietWealth` | Upload-Post Basic, profile `default` |
| Audience setting | Not for kids | Not for kids | Not for kids | Made for kids |

The profile names are crossed. Check the handle with `list_users` before every upload.
The pack reads `~/.claude/youtube/voice.md`, which is Chronicles only. For the other three, use the voice rules above.

## Each week

1. Sunday review: `/yt-audit` with one fix per channel, then `/yt-plan` for the week.
2. Ideas `/yt-viral`; script `/yt-script`; Chol approves the script before any voice is made.
3. Video built, then `docs/QUALITY_BAR.md`. `/yt-package`, `/yt-seo`, `/yt-chapters`, `/yt-shorts`.
4. Standing approval (Chol, Dec 31, 2026): a finished video that meets every requirement may be uploaded without asking. Upload private with a publish date, read it back, and send Chol the video and link. It is ready only if ALL of these are true; if one is not, hold it and say which:
   - Chol approved the script, and any name or voice sample sent for Chol's ear has an answer.
   - The finished file passed the docs/QUALITY_BAR.md watch-through, with all four questions at 4 or higher.
   - Every word matches the approved script; on-screen names, dates and money figures match it too.
   - Every picture, clip and sound is free to use, credited, and not a made-up picture of a real person.
   - Title, thumbnail, description, captions, AI label and kids setting are right, on the right channel (list_users), on a free calendar date.
   - Star Explorers only: Chol has signed the episode's rights checklist before it goes public.
   - After upload: no copyright claim, or it comes off the schedule.
     Star Explorers, checked by Chol in YouTube Studio on 2026-12-31 (Pacific): Episodes 2 and 3 and all six
     Shorts show no claim. Episode 4 is checked after its upload, before 2027-01-19.
   vidIQ credits need no yes: spend, then log in docs/VIDIQ_CREDITS.md (Chol, 2027-01-01). Other paid services, new
   scripts, and anything Chol said to hold still need one.
5. After it is live: `/yt-comment` drafts replies (Star Explorers has no comments, it is made for kids).
   `/yt-retention` once a video has enough views and Chol exports the file from YouTube Studio.

`hookscore.py` scores one line of up to 24 words. Do not feed it a paragraph.

## Audit, Dec 31, 2026

- **Biggest fix:** full videos stop after Jan 16 (Quiet Wealth) and Jan 20 (Chronicles, until Feb 10), while both
  channel descriptions promise three a week. Scripts are drafted for Quiet Wealth 006-011 and Chronicles 007-011.
- Star Explorers: 2 subscribers, 49 views. Episode 1 read 0 views, its first Short 23. Episode titles run 78 to 97
  characters and put the search phrase after the cut.
- The other three channels have no public videos yet.
