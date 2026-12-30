# Launch checklist

Launch: **Sunday, January 10, 2027.** Both channels put out two videos that day, then a video
every other day and a Short most days. This page covers everything from now until the end of
launch week, in order. Tick the boxes as you go. All times are UTC (Studio shows your local time).

Where the details live:
- `docs/CALENDAR.md`: every video's dates and deadlines
- each video's `upload/DESCRIPTION_DRAFT.md`: description, tags, Shorts captions, pinned comment
- each video's `upload/STUDIO.md`: step-by-step upload, written by the upload command
- `docs/COMMUNITY_POSTS.md`, `docs/SHORTS_LAUNCH_WEEK.md`, `docs/END_SCREENS.md`

---

## 1. Setup (aim to finish by Dec 20)

- [ ] **Verify both channels** (Studio → Settings → Channel → Feature eligibility). Phone verification unlocks custom thumbnails, which every launch video needs. While you're there, check whether Community posts are available yet.
- [ ] **Chronicles About text:** the channel Description was still empty in your last screenshot. Paste it in from `channel-1-african-history/brand/BRAND.md`.
- [ ] **Quiet Wealth page:** About text and keywords (in `channel-2-business-money-docs/brand/BRAND.md`), banner and profile picture.
- [ ] **Upload defaults on both channels** (Studio → Settings → Upload defaults): Not made for kids, category Education, language English. This saves clicks on 40 uploads.
- [ ] **API keys:** add them in the environment settings, never in chat. Claude's key goes in the `ANTHROPIC_API_KEY` environment variable; the others go in Network secrets. Run `python -m pipeline doctor` to see what's still missing.
  - ElevenLabs (voice) and Pexels (stock footage) are needed to make the videos.
  - OpenAI is needed for AI images and as the backup voice.
  - Claude is needed for the next batch of scripts, unless you ask me to write them.
- [ ] **Voice:** list voices with `python -m pipeline voices`, compare them with `python -m pipeline voice-samples <channel> <voice_id> ...`, then set `voice_id` in each `channel.yaml`.
  - Quiet Wealth: **done**. Free Kokoro voice `am_michael` (chosen 2026-12-20). On your computer, run `pip install kokoro-onnx` and `python -m pipeline kokoro-setup` once.
  - Chronicles of MotherLand: **done**. ElevenLabs George (confirmed 2026-12-27), to match the finished launch videos.
    Videos 006, 015 and 016 were voiced with George: voice them again (free), then run visuals and assemble again, so every video has the same narrator.
- [ ] **Music:** put licensed tracks (for example, from the YouTube Audio Library) in `channel-1-african-history/music/` and `channel-2-business-money-docs/music/`. Without them, videos have no music bed.
- [x] **YouTube uploads:** Google Cloud setup and both channel sign-ins are done (Dec 26). The unlisted test passed.

## 2. Review and approve the 10 scripts (by Dec 31)

For each video, read `script.md` and `factcheck.md`. Disputed claims are already hedged in the script ("by one account", "reportedly"); check you're happy with the wording, then approve:

- [x] The Richest King in History Went Home in Debt (6 disputed claims): `python -m pipeline approve african-history 1 "Your Name"`
- [x] The Stone City They Said Africans Couldn't Build (5 disputed claims): `python -m pipeline approve african-history 2 "Your Name"`
- [x] The Queen Who Outplayed Portugal for 40 Years (5 disputed claims): `python -m pipeline approve african-history 3 "Your Name"`
- [x] The Lost Empire Behind Jollof Rice (4 disputed claims): `python -m pipeline approve african-history 4 "Your Name"`
- [x] How a Spider Became Africa's Greatest Trickster (4 disputed claims): `python -m pipeline approve african-history 5 "Your Name"`
- [x] How Nokia Lost the Phone Market It Owned (1 disputed claim): `python -m pipeline approve business-money-docs 1 "Your Name"`
- [x] How LEGO Came Back From the Edge of Bankruptcy (2 disputed claims): `python -m pipeline approve business-money-docs 2 "Your Name"`
- [x] Blockbuster Could Have Bought Netflix for $50 Million (4 disputed claims): `python -m pipeline approve business-money-docs 3 "Your Name"`
- [x] Isaac Newton and the Bubble He Couldn't Calculate (4 disputed claims): `python -m pipeline approve business-money-docs 4 "Your Name"`
- [x] How a Text Message Became Kenya's Bank (1 disputed claim): `python -m pipeline approve business-money-docs 5 "Your Name"`

At the same time, review each video's thumbnails (`thumbnails/preview.jpg`), `upload/DESCRIPTION_DRAFT.md` and pinned comment.

- [ ] **Get ahead on the next batch:** the scripts for videos 6 to 8 on each channel come due during launch week (see the deadlines in section 5). Write and approve them before Jan 9 so launch week stays calm.

## 3. Make the videos (Jan 1 to Jan 4)

**Dec 27 update: do not make or upload these again.** The 10 launch videos are already finished on the branch
`claude/daily-stills-progress`, made by the "My ultimate Claude Code Agent" session. Its records show Chronicles 1 to 6
on YouTube, private and scheduled. Making them again would put duplicates on the channels.

**Dec 29 update: Quiet Wealth 1 to 5 are now on YouTube too**, private and scheduled, with the right dates (read back from the channel).
5 of their 15 Shorts are up. The other 10 are queued to upload on Dec 30.
What is left:

- [x] Upload Quiet Wealth 1 to 5, private and scheduled
- [ ] Dec 30: check that the last 10 Quiet Wealth Shorts arrived
- [ ] Chol: then check in Studio that all 10 videos and their Shorts are there, private, with the right dates.
- [ ] Remake **Kush** (Chronicles 6) from the approved script, in George, and remove the old scheduled copy before the new one is scheduled.
- [ ] Fix the two **Newton** lines (Quiet Wealth 4): the investor deaths and "ten times higher".

The steps below are for later videos (Kodak onwards):

- [ ] `python -m pipeline voice <channel> <N>`, then listen to `audio/` for mispronounced names.
- [ ] `python -m pipeline visuals <channel> <N>`, then fix what `assets/REVIEW.md` lists. Then make the clip cues in `clips/CLIPS_TODO.md` with HappyWan in vidIQ (at most about 3 per video).
- [ ] `python -m pipeline assemble <channel> <N>`, then watch the whole of `render/final.mp4` and the three Shorts. Check `render/REPORT.md`.
- [ ] `python -m pipeline thumbnail <channel> <N>` to make the final thumbnails (same text and pictures as the drafts).
- [ ] **Deadline Jan 4:** all 10 rendered.

## 4. Upload and schedule (Jan 5 to Jan 8)

**For the 10 launch videos, only the Studio checks below still apply** (see the note in section 3). Don't upload them again.

The pipeline uploads the videos. Run it on the computer that has the channel sign-ins and the rendered videos.

- [ ] **Jan 4, before the first upload:** run `python -m pipeline youtube-test business-money-docs` once more. If it says PASS, carry on. If it says LOCKED, upload by hand with each video's `upload/STUDIO.md`.
- [ ] Upload **one video first** and check it in Studio: `python -m pipeline upload business-money-docs 1`. This sends the long video, thumbnail A, subtitles and its 3 Shorts, all private and scheduled for the dates in `docs/CALENDAR.md`.
- [ ] Then the other 9, about 3 a day (YouTube can limit daily uploads on new channels). If a limit stops one, run the same command the next day and it carries on.
- [ ] By hand in Studio, for each video (YouTube doesn't let the pipeline do these): thumbnail Test & compare with B and C, and each Short's "Related video" link.
- [ ] Watch each scheduled video in Studio before its date. Nothing goes public until its scheduled time.
- [ ] Schedule the 16 Community posts from `docs/COMMUNITY_POSTS.md`, if posts are available.
- [ ] Studio → Content: check that 10 videos and 30 Shorts are scheduled, at the times in `docs/CALENDAR.md`.
- [ ] Open one scheduled video on your phone to check how the title and thumbnail look.
- [ ] **Deadline Jan 8:** everything scheduled.

## 5. Launch week, day by day

Generated from the calendar, the Shorts schedule, the Community posts and the end screen plan.
End screens and cards are added on the day their target video is public; find the times in
`docs/END_SCREENS.md` and each video's `upload/STUDIO.md`.

### Sat Jan 9

Community posts are scheduled ahead; check they went out:
- [ ] 15:00 Quiet Wealth Community post (image): Launch tomorrow
- [ ] 17:00 Chronicles Community post (image): Launch tomorrow

### Sun Jan 10

Goes out on its own (already scheduled):

- 15:00 Quiet Wealth video goes live: **How LEGO Came Back From the Edge of Bankruptcy**
- 15:00 Quiet Wealth video goes live: **How Nokia Lost the Phone Market It Owned**
- 17:00 Chronicles video goes live: **The Richest King in History Went Home in Debt**
- 17:00 Chronicles video goes live: **The Stone City They Said Africans Couldn't Build**

Community posts are scheduled ahead; check they went out:
- [ ] 17:00 Quiet Wealth Community post (text + video): Both launch videos are live
- [ ] 19:00 Chronicles Community post (text + video): Both launch videos are live

By hand:

- [ ] First hour after 15:00: reply to comments on **How LEGO Came Back From the Edge of Bankruptcy**
- [ ] First hour after 15:00: reply to comments on **How Nokia Lost the Phone Market It Owned**
- [ ] First hour after 17:00: reply to comments on **The Richest King in History Went Home in Debt**
- [ ] First hour after 17:00: reply to comments on **The Stone City They Said Africans Couldn't Build**
- [ ] Right after 15:00: post and pin the comment on **How LEGO Came Back From the Edge of Bankruptcy** (`upload/STUDIO.md`, step 11)
- [ ] Right after 15:00: post and pin the comment on **How Nokia Lost the Phone Market It Owned** (`upload/STUDIO.md`, step 11)
- [ ] Right after 17:00: post and pin the comment on **The Richest King in History Went Home in Debt** (`upload/STUDIO.md`, step 11)
- [ ] Right after 17:00: post and pin the comment on **The Stone City They Said Africans Couldn't Build** (`upload/STUDIO.md`, step 11)
- [ ] **How LEGO Came Back From the Edge of Bankruptcy**: add the end screen, video element **How Nokia Lost the Phone Market It Owned**
- [ ] **How LEGO Came Back From the Edge of Bankruptcy**: card at about 9:24 → **How Nokia Lost the Phone Market It Owned**, teaser "A Nordic giant that didn't"
- [ ] **How Nokia Lost the Phone Market It Owned**: add the end screen, video element **How LEGO Came Back From the Edge of Bankruptcy**
- [ ] **The Richest King in History Went Home in Debt**: add the end screen, video element **The Stone City They Said Africans Couldn't Build**
- [ ] **The Stone City They Said Africans Couldn't Build**: add the end screen, video element **The Richest King in History Went Home in Debt**
- [ ] **The Stone City They Said Africans Couldn't Build**: card at about 2:05 → **The Richest King in History Went Home in Debt**, teaser "Another African gold empire"

### Mon Jan 11

Goes out on its own (already scheduled):

- 15:00 Quiet Wealth Short: *Nokia used to make rubber boots*
- 17:00 Chronicles Short: *The king who made gold cheap*
- 20:00 Quiet Wealth Short: *LEGO almost ran out of money*
- 22:00 Chronicles Short: *The cedar beam myth of Great Zimbabwe*

Community posts are scheduled ahead; check they went out:
- [ ] 15:00 Quiet Wealth Community post (poll): Your first phone
- [ ] 17:00 Chronicles Community post (quiz): Great Zimbabwe

### Tue Jan 12

Goes out on its own (already scheduled):

- 15:00 Quiet Wealth video goes live: **Blockbuster Could Have Bought Netflix for $50 Million**
- 17:00 Chronicles Short: *Mansa Musa refused to bow*
- 20:00 Quiet Wealth Short: *Why every LEGO brick still fits*
- 22:00 Chronicles Short: *A stone city with no mortar*

Community posts are scheduled ahead; check they went out:
- [ ] 17:00 Chronicles Community post (poll): The jollof question
- [ ] 17:00 Quiet Wealth Community post (quiz + video): Blockbuster is live

Deadlines for the next videos:

- [x] Quiet Wealth: **Kodak Invented the Digital Camera. Then It Killed Them.** (live Jan 19) must be script approved today

By hand:

- [ ] First hour after 15:00: reply to comments on **Blockbuster Could Have Bought Netflix for $50 Million**
- [ ] Right after 15:00: post and pin the comment on **Blockbuster Could Have Bought Netflix for $50 Million** (`upload/STUDIO.md`, step 11)
- [ ] **How Nokia Lost the Phone Market It Owned**: card at about 8:10 → **Blockbuster Could Have Bought Netflix for $50 Million**, teaser "Blockbuster's version of this"
- [ ] **Blockbuster Could Have Bought Netflix for $50 Million**: add the end screen, video element **How Nokia Lost the Phone Market It Owned**
- [ ] **Blockbuster Could Have Bought Netflix for $50 Million**: card at about 8:19 → **How Nokia Lost the Phone Market It Owned**, teaser "Nokia fell the same way"

### Wed Jan 13

Goes out on its own (already scheduled):

- 15:00 Quiet Wealth Short: *The burning platform memo*
- 17:00 Chronicles video goes live: **The Queen Who Outplayed Portugal for 40 Years**
- 20:00 Quiet Wealth Short: *The LEGO piece budget*

Community posts are scheduled ahead; check they went out:
- [ ] 15:00 Quiet Wealth Community post (text): The fee you'd drop
- [ ] 19:00 Chronicles Community post (image + video): Queen Nzinga is live

Deadlines for the next videos:

- [x] Chronicles: **When Kush Ruled Egypt** (live Jan 20) must be script approved today

By hand:

- [ ] First hour after 17:00: reply to comments on **The Queen Who Outplayed Portugal for 40 Years**
- [ ] Right after 17:00: post and pin the comment on **The Queen Who Outplayed Portugal for 40 Years** (`upload/STUDIO.md`, step 11)
- [ ] **The Queen Who Outplayed Portugal for 40 Years**: add the end screen, video element **The Stone City They Said Africans Couldn't Build**
- [ ] **The Stone City They Said Africans Couldn't Build**: card at about 8:07 → **The Queen Who Outplayed Portugal for 40 Years**, teaser "Watch: the queen vs Portugal"
- [ ] **The Stone City They Said Africans Couldn't Build**: change the end screen video to **The Queen Who Outplayed Portugal for 40 Years**

### Thu Jan 14

Goes out on its own (already scheduled):

- 15:00 Quiet Wealth video goes live: **Isaac Newton and the Bubble He Couldn't Calculate**
- 17:00 Chronicles Short: *The African king on a medieval map*
- 20:00 Quiet Wealth Short: *Blockbuster could have bought Netflix*
- 22:00 Chronicles Short: *The human chair*

Community posts are scheduled ahead; check they went out:
- [ ] 17:00 Chronicles Community post (poll): What you want more of
- [ ] 17:00 Quiet Wealth Community post (poll + video): Newton is live

Deadlines for the next videos:

- [x] Quiet Wealth: **How Aliko Dangote Built Africa's Biggest Fortune** (live Jan 21) must be script approved today

By hand:

- [ ] First hour after 15:00: reply to comments on **Isaac Newton and the Bubble He Couldn't Calculate**
- [ ] Right after 15:00: post and pin the comment on **Isaac Newton and the Bubble He Couldn't Calculate** (`upload/STUDIO.md`, step 11)
- [ ] **Isaac Newton and the Bubble He Couldn't Calculate**: add the end screen, video element **Blockbuster Could Have Bought Netflix for $50 Million**
- [ ] **Isaac Newton and the Bubble He Couldn't Calculate**: card at about 9:21 → **Blockbuster Could Have Bought Netflix for $50 Million**, teaser "Netflix in the dot-com crash"
- [ ] **Blockbuster Could Have Bought Netflix for $50 Million**: card at about 3:20 → **Isaac Newton and the Bubble He Couldn't Calculate**, teaser "How bubbles burst"

### Fri Jan 15

Goes out on its own (already scheduled):

- 15:00 Quiet Wealth Short: *Nokia saw the future first*
- 17:00 Chronicles video goes live: **The Lost Empire Behind Jollof Rice**
- 20:00 Quiet Wealth Short: *Isaac Newton lost a fortune on stocks*

Community posts are scheduled ahead; check they went out:
- [ ] 15:00 Quiet Wealth Community post (quiz): M-Pesa teaser

Deadlines for the next videos:

- [x] Chronicles: **The Drum That Could Talk** (live Jan 22) must be script approved today
- [ ] **Before making The Drum That Could Talk:** have a real talking drum recording we may use on a money-making channel (lead and license notes in its `factcheck.md`)
- [ ] **Before recording, ask Claude to recheck the facts that change:** Dangote's net worth, share price and petrol share; Kodak's newest results; news on Sudan's museums and pyramids (Kush); the Enron parody brand; the Asante gold loan (Golden Stool); Marvel film totals and the Avengers: Doomsday record (Marvel); how many manuscripts are back in Timbuktu, and the security news (Timbuktu); how many Toys R Us stores stayed open after Christmas, and the $457 million interest figure in its annual report (Toys R Us); the fighting around Lalibela and the condition of the churches (Lalibela), the latest returns, Cambridge's 116 pieces and the Benin City museum (Benin Bronzes)
- [ ] Quiet Wealth: **Kodak Invented the Digital Camera. Then It Killed Them.** (live Jan 19) must be rendered today

By hand:

- [ ] First hour after 17:00: reply to comments on **The Lost Empire Behind Jollof Rice**
- [ ] Right after 17:00: post and pin the comment on **The Lost Empire Behind Jollof Rice** (`upload/STUDIO.md`, step 11)
- [ ] **The Lost Empire Behind Jollof Rice**: add the end screen, video element **The Queen Who Outplayed Portugal for 40 Years**
- [ ] **The Lost Empire Behind Jollof Rice**: card at about 2:34 → **The Richest King in History Went Home in Debt**, teaser "Mali's richest king"
- [ ] **The Queen Who Outplayed Portugal for 40 Years**: change the end screen video to **The Lost Empire Behind Jollof Rice**

### Sat Jan 16

Goes out on its own (already scheduled):

- 15:00 Quiet Wealth video goes live: **How a Text Message Became Kenya's Bank**
- 17:00 Chronicles Short: *The bird on Zimbabwe's flag*
- 20:00 Quiet Wealth Short: *The quote Newton probably never said*
- 22:00 Chronicles Short: *Jollof is named after an empire*

Community posts are scheduled ahead; check they went out:
- [ ] 17:00 Chronicles Community post (quiz): Anansi teaser

Deadlines for the next videos:

- [ ] Chronicles: **When Kush Ruled Egypt** (live Jan 20) must be rendered today
- [x] Quiet Wealth: **How Enron Hid Billions in Plain Sight** (live Jan 23) must be script approved today

By hand:

- [ ] First hour after 15:00: reply to comments on **How a Text Message Became Kenya's Bank**
- [ ] Right after 15:00: post and pin the comment on **How a Text Message Became Kenya's Bank** (`upload/STUDIO.md`, step 11)
- [ ] **How a Text Message Became Kenya's Bank**: add the end screen, video element **How Nokia Lost the Phone Market It Owned**
- [ ] **How a Text Message Became Kenya's Bank**: card at about 8:22 → **How Nokia Lost the Phone Market It Owned**, teaser "The phone giant that fell"

### Sun Jan 17

Goes out on its own (already scheduled):

- 15:00 Quiet Wealth Short: *The late fee trap*
- 17:00 Chronicles Short: *She hired the enemy's army*
- 20:00 Quiet Wealth Short: *Kenya's bank is a text message*
- 22:00 Chronicles Short: *The tomato twist in jollof's story*

Community posts are scheduled ahead; check they went out:
- [ ] 15:00 Quiet Wealth Community post (poll): Next week's stories
- [ ] 17:00 Chronicles Community post (text): Week one thank-you

Deadlines for the next videos:

- [ ] Quiet Wealth: **Kodak Invented the Digital Camera. Then It Killed Them.** (live Jan 19) must be scheduled today
- [ ] Quiet Wealth: **How Aliko Dangote Built Africa's Biggest Fortune** (live Jan 21) must be rendered today

## 6. Week-one review (Sun Jan 17, evening)

- [ ] Studio → Analytics for each video: click-through rate, average percentage viewed, and where the retention graph drops. Write a note of what you see.
- [ ] Test & compare: which thumbnail is winning on each video. Keep the winners' style for the next thumbnails.
- [ ] Shorts: which ones sent the most viewers on to the long video (open each Short's analytics and look at clicks on its related-video link).
- [ ] Comments: the questions people asked are ideas for future videos. Add the good ones to the research list.
- [ ] Check the next week: Kodak (Jan 19), Kush (Jan 20), Dangote (Jan 21) and the drum (Jan 22) should already be scheduled.
