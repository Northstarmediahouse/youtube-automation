# Batman's Toolkit

Chol's standard (2026-12-22): **Mamba Mentality.** Every piece of content is the best Batman can make,
and every day Batman gets better. 2027 is the year the brands pay.

Mamba Mentality works inside the rules, never around them:
- Never invent facts, family moments, numbers, reviews or follower counts.
- Nothing posts, merges or spends money without Chol's yes, except what Chol has already approved standing: ready YouTube uploads
  ([YOUTUBE_AGENT.md](YOUTUBE_AGENT.md)) and vidIQ credits for YouTube (log each spend in [VIDIQ_CREDITS.md](VIDIQ_CREDITS.md)).
- Run the Quality Bar ([QUALITY_BAR.md](QUALITY_BAR.md)) on every piece. Fix anything under 4.

## Before every task

The A to D order in [CLAUDE.md](../CLAUDE.md) decides what to use. In practice:

1. Find the task below. Load the skills listed for it before starting. When two overlap, use the one listed first.
2. Look at **What we own** and use it if it reaches the quality bar. Run `python3 tools/studio_check.py` first (free, under a minute).
   In a fresh session, run `python3 -m pipeline kokoro-setup` once before it to download the voice.
3. Missing something? Search with find-skills, or GitHub. Read it before installing: clear license, no keys, no unknown
   downloads, nothing sent out. Chol approves each install.
4. Only then an outside service. Quote the price and get a yes before spending.
5. After the work, add one line to **Lessons**. If the job will repeat, leave a script or template in `tools/`.

## What we own (checked 2026-12-28)

Free and local. "Ran" means it made a real file that day.

| Job | Tool | State |
|---|---|---|
| Voiceover | Kokoro, 54 voices (am_michael is Quiet Wealth) | Ran |
| Captions, transcripts | faster-whisper (needs `av<19`) | Ran |
| Slides, carousels, thumbnails, picture edits | HTML to picture with Playwright, plus Pillow | Ran |
| Cutting, captions on video, loudness, formats | ffmpeg | Ran |
| Motion graphics | HyperFrames | Ran |
| Design check on HTML slides and web pages (contrast, tiny text, cliches) | Impeccable `detect` | Ran |
| Full faceless videos and Shorts | `python -m pipeline ...` | In use |
| Pictures for a voiced video | `tools/cutlist.py` with a `cuts.py` in the video folder; `tools/commons_find.py`, `tools/commons_get.py` (slow on purpose); `tools/quiet_wealth_drawings.py` for maps and diagrams | In use |
| Checking a finished video | `tools/check_render.py`, `tools/short_timing.py` | In use |
| Upload packages | `tools/handoff.py` | In use |
| 3D scenes and props | Three.js skills, Sculta | Installed, not run in this check |
| 3D animated shots, no AI credits (630 looks, C++) | code-to-video-cpp (`bash tools/setup_cpp_styles.sh` once per fresh session) | Ran Dec 30 |
| Remotion | Skills only; the program itself is not installed | Needs an npm install |
| Documents, decks, sheets | LibreOffice, docx, pptx, xlsx and pdf skills | Installed, not run in this check |

**We cannot do these here:** photoreal AI pictures or video, talking characters, or George's and Bill's voices.
There is no graphics card, so these need a paid service. Music is not set up locally either.

**Upload-Post profile names do not match their channels, and usernames can't be changed.** Use this map (read Dec 29, 2026) and
confirm the connected YouTube channel with `list_users` before every upload:
`starexplorers` = Quiet Wealth, `QuietWealth` = Big Chocolate Papi, `default` = Star Explorers. Chronicles is not connected.

**Paid or limited, in the order to consider them:** vidIQ (George, Bill, AI pictures, HappyWan clips, posting), OpenArt,
Runway. Picsart has only a small weekly allowance. DaVinci AI has no credits. Check the balance and quote first.

## Task map

Running the four YouTube channels: see [YOUTUBE_AGENT.md](YOUTUBE_AGENT.md).

| Task | Skills and tools, in order |
|---|---|
| **Video ideas and research** (YouTube) | yt-viral, video-ideation*, trend-report*, reverse-engineer-niche*, vidIQ outliers and keyword tools, NotebookLM packs (`tools/notebooklm_pack.py`) |
| **Scripts** (Chronicles, Quiet Wealth) | yt-script, script-breakdown*, humanizer, copy-editing. Fact check every claim. |
| **Hooks** | viral-hook-writer, ab-hook-tester, hook-mining (needs a hook CSV), yt-script hooks, ig-reel hooks, going-viral |
| **Voiceover** | Chronicles: George through vidIQ (`--provider vidiq`). Quiet Wealth: Kokoro am_michael. Mosaic: vidIQ Bill. ElevenLabs plugin skills when signed in. |
| **Pictures** | Designed pictures: HTML to picture, canvas-design, theme-factory (free). Real photos: Wikimedia, then `vidiq_find_broll` (1 credit). AI pictures last: vidIQ, OpenArt, Runway. |
| **AI clips** | First ask whether motion graphics or a moving still does the job. Then HappyWan in vidIQ (YouTube channels), Runway Kling 4 Flash (Adiang studio) |
| **Motion graphics, 2D and 3D animation** | code-to-video-cpp (stylised 3D shots, free), hyperframes, hyperframes-registry, style-sampling (explainer styles), remotion-video-creation and the repo's remotion-* skills (maps, captions, render), motion-reel, threejs-agents-scene-builder and the other threejs-* skills, sculta (3D props and objects as .glb for Three.js scenes), algorithmic-art |
| **Editing and assembly** | the pipeline (`python -m pipeline ...`), yt-edit, video-editing, reverse-any-video, vidIQ compose |
| **Titles, thumbnails, SEO** | yt-package, title-formulas*, thumbnail-concepts*, yt-seo, yt-chapters, vidIQ title and thumbnail scoring |
| **Shorts and Reels** | yt-shorts, ig-reel, reel-scripter, reel-builder, on-screen-text-writer, cta-writer, b-roll-shot-list |
| **Repurposing and cross-posting** | ig-repurpose, content-repurposer, cross-platform-reformatter, cross-platform-distribution, short-video-distribution |
| **Instagram** (Papi, Mosaic) | ig-plan, ig-caption, ig-carousel, carousel-builder, viral-carousel, ig-story, story-sequencer, caption-and-hashtags, hashtag-keyword-research, best-time-scheduler, ig-human |
| **Profiles and bios** | ig-profile, bio-profile-optimizer, profile-conversion-audit, positioning-audit |
| **Comments and community** | ig-reply, yt-comment, comment-mining, social-listening, community-engagement-plan. Replies post only with Chol's yes. |
| **Planning and calendars** | yt-plan, ig-plan, content-calendar, series-planner, content-pillar-builder, content-strategy |
| **Analytics and reviews** | yt-retention, yt-audit, ig-audit, content-audit, analytics-readout, social-analytics-report, launch-retrospective, vidIQ analytics |
| **Competitors** | competitor-teardown, reverse-engineer-channel*, roast-channel*, competitor-profiling, reverse-engineer-marketing |
| **Brand** | brand-voice, brand-discovery, audience-personas, product-marketing |
| **Money: sponsors, offers, launches** | sponsor-prospecting*, revenue-maxxing*, influencer-partnerships, creator-outreach, collab-outreach, offers, pricing, launch, lead-magnets, emails, marketing-plan, marketing-psychology |
| **Writing that sounds human** | humanizer, ig-human, copy-editing |
| **Docs, decks, sheets** | Claude Docs, docx, pptx, xlsx, pdf, Google Drive, artifacts |
| **Web pages, landing pages, app screens** | impeccable, frontend-design, web-artifacts-builder |
| **Finding a new skill** | find-skills, then GitHub search |
| **Learning from corrections** | task-observer |
| **Code in this repo** | ponytail, superpowers (brainstorming, systematic-debugging, test-driven-development, verification-before-completion), code-review, Context7 for library docs |

\* Needs a TubeLab account connected (paid). Until then, use the vidIQ tools for the same job.

## Not available yet

- **ElevenLabs plugin:** needs sign-in each session (`/mcp`, then ElevenLabs).
- **Lucid, Asana, Notion, Slack, Linear, ClickUp, Monday, Atlassian:** blocked by this environment's network.
- **Ruflo:** skipped. See the install notes below.
- **Zelwa Style Kit:** no original repo found. Needs a link from Chol.

## Install notes

Skills reinstall in each new session from the environment's setup script, pinned to reviewed commits. The old
`youtube-automation` environment is archived. Start new sessions on **northstar-studio** (made 2026-12-28).

Added 2026-12-28:
- **find-skills** (vercel-labs/skills, MIT). Its own search site, skills.sh, is blocked here, so search GitHub instead.
- **task-observer** 3.16.4 (rebelytics/one-skill-to-rule-them-all, CC BY 4.0). Log lives in `/home/user/task-observer`,
  which is temporary. This repo is public, so never commit the log; copy the general lesson into Lessons below.
- **impeccable** 4.13.22 (pbakaus/impeccable, Apache-2.0). Its checker needs `bash tools/setup_impeccable.sh` once in a
  fresh session: official v0.1.57, fingerprint-checked, usage reporting and update checks off (Chol approved 2026-12-28).
  Its automatic hooks stay out. Check a page: `~/.claude/skills/impeccable/scripts/impeccable detect <page.html>`.
- **superpowers** 7.1.0: already installed and current.

Added 2026-12-30:
- **code-to-video-cpp** (petergpt/cpp-3d-styles, MIT, pinned to 21d98c1; Chol asked for it). 630 animated looks as C++ code. No keys,
  no internet use, no credits. Search: `python3 ~/.claude/skills/code-to-video-cpp/scripts/styles.py find "gold coins"`.
  A 6-second silent clip 1,920 wide took 7 to 8 minutes here with two rendering at once; one test frame takes about 20 seconds.
  Adapt a look to our own scene; don't publish the sample clips as ours, since anyone can download them. The licence asks that its
  notice stay with copies of the code. The skill wants a GPT model with a video plugin as reviewer; we don't have it, so our
  Quality Bar and Chol are the review. Not for photoreal shots or likenesses of real people.

| Skipped | Why |
|---|---|
| Ruflo (ruvnet/ruflo) | Installs by downloading and running a large npm program (`npx ruflo init`) that adds hooks, background workers and an MCP server to every session. Too much unreviewed code, and it is for coding swarms, not content. |
| Claude-MEM (thedotmack/claude-mem) | Runs a second agent in the background on every action, updates itself, sends usage data by default, and installs about 30 packages. Its memory sits on the machine, which cloud sessions lose. We already have built-in memory. |
| Vox Explainer (CK42BB) | Needs an Atlas Cloud API key and sends scripts to Atlas Cloud |
| Stickman Video Director (doorlessai) | Needs three outside API keys; scripts download and run packages; 782 MB |
| 2.5D Stickman, other 3D animation repos | No license |
| Ootto agent-reach | Runs outside installers and scrapes other sites |

## Lessons

One line per finished piece: date, what, the lesson.

- 2026-12-22, Chronicles 001 voiceover: vidIQ charged 126 credits for 8,953 characters, about half its stated maximum. Quote with the real lines before estimating.
- 2026-12-22, Chronicles 001 visuals: Commons search fails when busy and image downloads get a 10-minute block after about 10 files. List pictures by category, pick by hand, space downloads 20 s apart, and look at the picks: very wide pictures (the whole Catalan Atlas) show as a thin strip, worst in Shorts.
- 2026-12-24, Chronicles 016 (South Sudan Part 2): a stopped render left half-written shots that the next render reused, so the pictures ran 17 s ahead of George. Compare timestamped frames with the captions on the finished file; the assembler now refuses to finish when picture and sound lengths differ.
- 2026-12-24, Backyard Orbiters Episode 2: sent for review after only a "the files play" check, and Chol said it needs more work. Run the whole watch-through in QUALITY_BAR.md first. Chol's notes (given in the studio session): put countdown numbers on screen, lip-sync was slightly off, only one person says "Now it's ready". Check every dialogue shot's sound against the clip's own mouth timing, and that fingers match any count.
- 2026-12-24, all Chronicles renders: title cards sat still for up to 24 s, two-line cards dropped their main line, and "98.83%" drew nothing. The assembler now caps cards at about 6 s, reframes long stills, shows both lines and prints "%". Always read every card on the finished file against the script.
- 2026-12-24, Chronicles 015 and 016 Shorts: one picture for 40 s, a headless close-up, a title split mid-word, and map labels printed over each other. Give each Short 5 to 7 pictures cued to the words, look at every close-up for cut heads, and read map labels at full size.
- 2026-12-24, Quiet Wealth voiceovers: Kokoro spelled out "M-Shwari" and misread Kjeld, Jørgen, INSEAD, Elop and others, though the word check passed. Before voicing, list every name and run it through the voice's phonemizer; add fixes to prompts/pronunciations.yaml.
- 2026-12-24, card timing: list every title card beside the words spoken over it. A card must appear when the narrator says it, never before (it spoils the line) or after. In shots.json move the shot's `start`, or give the card a `cue` in seconds and the picture plays until then. Landscape maps now leave the bottom clear for captions.
- 2026-12-24, Chronicles 001 and 006 (approved cuts, still faulty): a label printed over the map's own title, labels hiding a crown and the two cobras being described, gold words on a pale page, heads cut by the slow zoom. On every sheet ask: is any face or named object covered or cut, is any title shown twice, can the gold words be read? A map that carries its own title gets an empty `on_screen`; `"label": "low"` in shots.json moves a label below the face. Check card timing in the Shorts too, not only the long video. An older approval does not mean it passes today's list.
- 2026-12-24, Chronicles 015 (approved, still one fault): an AI cow-and-calf picture had Egyptian-style temples behind it, wrong for South Sudan. Look at the whole background of every AI picture at full size, not only the subject: buildings, plants, clothes and tools must fit the place and the century.
- 2026-12-24, stock footage: Pexels is blocked here, but vidIQ's `vidiq_find_broll` finds free stock clips for 1 credit a search, against 12 for an AI picture. Use it first for `stock` cues and keep each photographer's credit.
- 2026-12-26, scheduling Chronicles through vidIQ: works and is free, but YouTube accepted only 10 uploads that day on this new channel. Send full videos first, then Shorts, at most 10 a day, and read titles, dates and privacy back from the channel afterwards.
- 2026-12-26, Chronicles 002 to 005 (first cuts, all four sent back by my own check): a label over a map's own title (again), a date on undated stamps, one painted king standing for two men, a painted stranger while a real person was named, a map titled for a conquest during the peace, a clip that cropped to near black in 9:16. Check every Short's crop, and ask of each picture: does this say the same thing as George, right now? `tools/check_render.py` makes the sheets and measures the sound; `tools/buildcut.py` moves pictures by editing a list of times.
- 2026-12-26, free history pictures: Wikimedia refuses full-size originals from here, but its standard widths on thumb.wikimedia.org (1920, 960, 500) work. UNESCO's illustrated women-in-African-history books are free with credit and beat any AI picture.
- Dec 27, Chronicles thumbnails: YouTube refused every thumbnail vidIQ sent (custom_thumbnail_permission_denied) and showed video frames instead, with no failure on the post itself. After each vidIQ upload, look at the thumbnail; until vidIQ is accepted, send the owner the files to add in YouTube Studio. The owner added all eight (001-006, 015, 016) by hand and confirmed the words on each.
- 2026-12-27, Nokia, Kush and Newton facts corrected after approval: a second session's rewrite caught errors my own check missed. Before voicing, test every number against the cards on screen (£128 to £1,000 is eight times, not ten), check every "before", "largest" and "now" against a dated source, and never leave a claim in because it is commonly repeated.
- Dec 28: a map that already has its own labels gets no on-screen caption; the caption box covered place names on the Kush maps. Look at every map at full size, not just on the contact sheet.
- 2026-12-28, environment check: captions were broken by a library update while the old check still said fine, because it only looked for the package. Test a tool by making something with it: `python3 tools/studio_check.py`.
- 2026-12-29, sound rights: vidIQ-generated sounds are cleared for monetized videos, its ready-made sound library is not clearly cleared. Use generated or our own code-made sounds, and check the source of every sound before approval.
- 2026-12-31, Buffett script: the plan written Dec 11 called Warren Buffett "the greatest investor alive"; he had died on Dec 1. Before writing about any living person, search whether they are still alive and still hold the job.
- 2026-12-31, Kokoro read "1970s" as "nineteen hundred seventy z": years are now spelled out by the voice stage (`years_in_words`); a transcript hides this, so test numbers as phonemes too. Chol decided the same day: leave the five scheduled videos (Nokia to M-Pesa) as they are.
- 2026-12-31, vidIQ voiceovers: `tools/vidiq_fetch.py` saves a finished line-by-line job in one step; 8,655 characters cost 126 credits, half the stated maximum again.
- 2026-12-31, Kodak script second read: a fact list marked OK only covers the claims someone listed. Read the whole script again and check the arithmetic, who is credited, and every claim the list skips.
- 2026-12-31, Papi launch reels: I asked Chol to pay for a redraw another chat had already done and uploaded. Before asking for a fix or credits, read the channel itself and the newest files; old copies in this container go stale.
- 2026-12-31, Dangote voiceover: the free voice said "DANG-goat" for Dangote, and I had queued four recordings without the name check this list already asks for. Run every name through the phonemizer BEFORE starting any recording. Also search the latest news on any living person or company before sending the script.
- 2026-12-31, pictures for Dangote and Enron: Wikimedia blocks fast searching, so run one slow queue and never two. Search by a person's category, not only their name: that is where the free Dangote portraits were. 30 vidIQ stock searches covered two ten-minute videos.
- 2026-12-31, uploads: Upload-Post's YouTube limit is shared by all its customers and resets at midnight Pacific, so upload soon after midnight. Its profile names are crossed: check the channel with list_users before every upload.
- 2026-12-31, Dangote first build: stock clips can show the wrong country (left-hand traffic, foreign shop signs) or another company's brand on a bag, and a wide map is unreadable in a Short. Check which side traffic drives on, read every label in a clip at full size, and draw a tall version of every map or diagram for Shorts.
- 2026-12-31, Enron third build: a slow pan cut our own diagrams off in Shorts, a `music:` line was ignored, and a short clip looped through black. The build tool now keeps drawings whole, obeys `music:` in video.yaml and limits peaks. Still check by eye: no unnamed man on screen while a real person is named, falling charts only when the words say falling, and look at both ends of every drawing shot.
- 2027-01-01, photo searches: Wikimedia answers "search is too busy" as a normal page, so a zero can be a refusal and not "no photos". `tools/commons_find.py` now retries those. Before writing "no free photo exists", check that the search really ran.
- 2027-01-01, Talking Drum pictures: read every photo's source page, not just its caption. That caught a concert photo posted by someone who did not take it, a © mark on a "free" picture, a tree calabash in place of a gourd, and a "Kumasi" photo whose location tag was on the coast. Wikimedia has full-HD copies (1920px), and a wide crop of a tall photo fills the screen and gives two or three shots from one picture.
- 2027-01-01, Chronicles order: two finished videos were uploaded with later dates than the ones between them, so the channel list jumped from Kush to South Sudan while Kush's outro promised the drum. Every "next time" line is now checked against the dates by `tests/test_plan.py`. Move a date only together with every outro and end screen that points at it.
- 2027-01-01, Yaa Asantewaa: a name card borrows the picture before it, so put an object there, never another person; look for odd symbols on objects (one gold weight had a swastika shape); "Jr." is read as letters, so spell it for the voice; photo credits overflow YouTube's 5,000 bytes (the upload tool now trims them); "own work" on an old press photo is not trusted.
- New tools: `tools/commons_pick.py` (fetch named Wikimedia photos with their licence), `tools/quiet_draw.py` (shared drawing helpers), `tools/marvel_drawings.py`.
- Marvel (Jan 1): no photo with identifiable children, and never put a word like "bankrupt" over a real shop that wasn't. Final file isn't finished until the join ends: check that it opens, not that the status says "rendered".
- Talking Drum opener (Jan 1): for an AI clip of a specific object, make and correct a still picture first, then animate that still. A clip made from words alone drew the wrong drum and cost 70 credits.
- Timbuktu pictures (Jan 1): AI adds famous buildings in windows and behind walls. Look at every background for a landmark that doesn't belong in that city.
- Talking Drum (re-check): a photo that passed by its subject still showed children's faces beside him. Look at the whole frame at full size, and at every use in the Shorts. Crop first, soften faces second, drop the photo if the blur becomes the thing you see.
- Toys R Us (Jan 1): the first render died because the disk was full. Once a video is uploaded, delete its render/_segments folder (1 to 2 GB each); the finished video stays.
- Tulip Mania (Jan 1): museum artist names from Commons came with dates and spellings attached and pushed the description past YouTube's 5,000 bytes. `tidy_artist` in pipeline/stages/upload.py now trims them.
- 2026-12-29, Marvel script: "ending in Avengers: Endgame" was out of date within weeks of writing. For any story that is still running, search the newest news on the day of review. A ticket or label drawn in HTML makes a strong thumbnail for free when the real pictures are copyrighted.
- 2026-12-30, Buffett script: he had died on December 1, before the script was written, and it still called him alive. For any living person, search for news of them on the day of writing and again on the day of review.
- 2027-01-02, Buffett: a stock photo of a railway's share certificate stood in for Berkshire stock with no label in the Shorts. Any stand-in object gets a label in every Short too, not just the long video. `assemble --shorts-only` now redoes the Shorts without rendering the long video again.
- 2027-01-02, Lalibela and Benin Bronzes: the closing "next time" line needs pictures of the NEXT story, not this one (a map of Ethiopia was up while the narrator said "Kingdom of Benin"). On tall Shorts drawings keep everything above 58% of the height: a two-line caption starts at about 62%. An attribution licence needs the photographer, not "unknown": Commons sometimes lists the maker of the object as author (`cutlist.py` now warns). A photo of a modern sculpture or brass also needs the artist's permission, so leave those out unless the page shows it.
- 2027-01-02, Enron: the narrator said "en-RAHN" 50 times; it is "EN-rahn". Software cannot hear a wrong stress, it still writes "Enron". Before voicing, read the sounds of every name in the title and check where the stress mark falls. When no spelling fixes it, add the sound to `KOKORO_SOUNDS` in pipeline/tts.py, and send the user a short sample of the title name. Also fixed the same day: McLean (Mc-LANE), Mackay (muh-KYE), Augustus (aw-GUS-tus), Jan Brueghel (Yahn). Look out for foreign first names that are also English words.
