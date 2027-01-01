# Episode 3 "Comet Trail Obstacle Course": to-do list and credit estimate

Made 2026-12-13 from the shot list, the production checklist and the Runway prices in
`00_START_HERE/README.md`. Runway credits are **0** right now, so nothing below can start until
you top up.

## Credit estimate (Runway, Max plan)

| # | Job | How it's counted | Credits |
|---|---|---|---|
| 1 | Maria turnaround sheet (v2 face + green outfit) | 1 image × 20 | 20 |
| 2 | Remake the 22 keyframes that show Maria | 22 images × 20 | 440 |
| 3 | Extra keyframe fixes (shots 3, 6, 7, 30) *(recommended)* | 4 images × 20 | 80 |
| 4 | Video for all 55 shots, Kling 4 Flash 720p | 173 billed seconds × 9.4 (see note) | 1,626 |
| 5 | Lip-sync the 21 🎙 shots | 21 × 2 | 42 |
| 6 | Voice lines, locked voices | about 29 lines × 1 | 29 |
| | **Subtotal** | | **2,237** |
| 7 | Safety margin for redoing shots that drift (15%) | | 335 |
| | **Top up: about 2,600 credits** | | **≈ 2,572** |

Notes:
- **Video is about 70% of the cost.** The episode is 150 seconds long, but Kling clips are at
  least 3 seconds. The 23 shots that are only 2 seconds long are each charged as 3, which adds
  23 seconds (about 216 credits). Most of that can't be avoided; see the small saving below.
- The older "~1,700 credits" figure in the Start Here guide covered the video only. This
  estimate also includes the keyframes, sheet, lip-sync, voices and a safety margin.
- If a shot needs 1080p, the fallback is Kling 4, which costs more per second. Only use it where
  720p clearly isn't good enough.
- Episode 3's voice lines and lip-sync may not have been started in the Adiang session. If some
  already exist, skip those rows.
- *Checked 2026-12-13 in the master folder:* no Episode 3 voice lines or lip-sync exist yet, so
  rows 5 and 6 stand. The prices match `00_START_HERE/README.md` (Kling 4 Flash ≈ 9.4 credits/s,
  clips 3–20 s). Three Kling 4 Flash test clips already exist in `kling_flash_test/` (shots 13,
  25, 33); they predate the green outfit and keyframe remakes, so the estimate still counts
  those shots.

## Small saving: about 20–75 credits

Two short shots side by side can be made as one 4-second clip and cut in two during the edit,
instead of two 3-second clips. That saves 2 seconds (about 19 credits) per pair. It only works
when both shots use the same camera angle. The best fit is **shots 33 + 34** (Tiko, then Ocean,
through the hoop on the same low tracking shot). Other 2-second neighbours (9 + 10, 39 + 40,
42 + 43) change angle, so merging them would probably look wrong. Don't merge shots that hold a
locked moment (bark at 1:52, stopwatch click at 1:56).

The bigger saving is getting keyframes right before making video: a drifted clip costs 20–40
credits to remake, a drifted keyframe only 20.

## To-do list

### Step 1: Before you spend anything
- [ ] Top up Runway with about **2,600 credits** (workspace "NorthStar").
- [ ] Save the Episode 3 thumbnail you made (Maria in green, "COMET TRAIL!") into
      `06_Video_Production/Ep03_Comet_Trail_Obstacle_Course/final/` in the Adiang workspace.

### Step 2: Fix the look (about 540 credits)
- [ ] Make Maria's green turnaround sheet. Save it to `03_Characters/Current_References/`. *(20)*
- [ ] Right before the remake, re-upload the character sheets to Runway and put the new links in
      `13_Pipeline/data/refmap.json`, then run `13_Pipeline/scripts/kf3.py`. The links only last
      about a day and a half, and this repo's copy of `refmap.json` has its tokens removed, so do
      this in the Backyard_Orbiters folder. Point Maria's link at the green sheet from the step
      above. *(free)*
- [ ] Remake the 22 Maria keyframes. The prompts are already updated in
      `13_Pipeline/data/kf3_prompts.json`. Shots: 2, 4, 5, 8, 10, 18, 21, 24, 25, 27, 28, 37, 38,
      39, 42, 44, 45, 46, 50, 52, 54, 55. *(440)*
  - **Note:** `13_Pipeline/scripts/kf3.py` is safe to rerun. Since 2026-12-22 it reads
    `13_Pipeline/data/refmap.json` and writes `13_Pipeline/data/kf3_prompts.json` and this
    folder's `shotlist.json`, from any folder. It has Maria's green outfit (checked 2026-12-22:
    it rebuilds the same 55 prompts, only the links differ). Before rerunning any older copy,
    search it for "lavender": the only matches should be Anyiel's helmet stars and tutu.
- [ ] While remaking those, fold in the fixes that land on the same shots:
  - [ ] Shot 4: waist-up framing for lip-sync.
  - [ ] Shot 5: show the toy rocket being handed to Maria clearly.
  - [ ] Shots 25, 28, 54: make Kamau visibly the tallest child.
- [ ] Remake the other shots with fixes *(80)*:
  - [ ] Shots 3, 6, 30: waist-up framing for lip-sync.
  - [ ] Shot 7: make Kamau visibly the tallest child.
- [ ] Tiko comes out too white: say "light silver-gray" more strongly in every pup shot, and
      remake any keyframe where she looks white.
- [ ] Check every keyframe against the character sheets (outfits, heights, pups' colours).
- [ ] **Your approval:** look over the 55 keyframes and say yes before any video is made.

### Step 3: Make it move (about 1,700 credits)
- [ ] Record the voice lines with the locked voices: Chol = Charon, Maria = Kore,
      Kamau = Fenrir, Anyiel = Zephyr, Sebastian = Puck. The pups use the Episode 1 barks. *(29)*
- [ ] Make a video clip of every shot with Kling 4 Flash, starting from its keyframe, with the
      character sheets as references. Remove Kling's own audio. *(1,626)*
- [ ] Check every clip for drift (faces, outfits, heights) and remake any that slip.
- [ ] Lip-sync the 21 🎙 shots: 3, 4, 6, 8, 13, 16, 18, 19, 20, 22, 23, 24, 26, 30, 36, 44,
      48, 49, 50, 51, 53. *(42)*
- [ ] Note the credits actually spent next to this estimate.

### Step 4: Edit and finish (no Runway credits)
- [ ] Edit to exactly 2:30 with no dead air.
- [ ] Locked moments: title card 0:02–0:06, IN/OUT labels 0:55–1:00, ball delivered at 1:45,
      double bark at 1:52, stopwatch click at 1:56, logo end card at 2:27–2:30.
- [ ] Add the music and sound effects from the shot list.
- [ ] Mix to −14 LUFS with a true peak of −1.2 dBTP.
- [ ] Export 1920×1080, 24 fps, H.264/AAC, with English captions (SRT).
- [ ] Cut 3 Shorts, like Episodes 1 and 2.
- [ ] **Your approval:** watch the final cut and say yes.

### Step 5: Before publishing (your steps)
- [ ] Rights review (nine items in `Ep03_Rights_Review_Checklist.md`, on Drive).
      Confirmed by the user 2026-12-29: 3 artwork, scripts and logo art owned or permitted;
      4 no real person's likeness used without permission; 6 "S.S. Star Explorer" stays;
      7 use "Backyard Orbiters" now, trademark search before merchandise or ads;
      8 answer "Yes" to YouTube's AI question. Item 5 (sneakers) was approved 2026-12-28.
      1 vidIQ terms (effective 2026-10-19, pasted by the user 2026-12-29), section 14: content you
      generate may be used "for personal or commercial purposes, including in monetized and
      promotional content", no credit or active plan needed. Covers the 3 tracks and 29 generated
      sounds. No warranty against third-party claims. The library slide whistle (about 1:04) is
      not clearly covered: section 4 limits vidIQ's own audio to non-commercial use.
      The whistle was replaced 2026-12-29 with our own (`13_Pipeline/scripts/slide_whistle.py`) in the
      episode and Short 2; new versions approved 2026-12-29. Episode 2 (paper rustle, whistle,
      drum roll) and its Short 3 (drum roll) also used library sounds: old uploads cancelled, new
      versions approved 2026-12-29 and uploaded 2026-12-30 (public 2027-01-04 and -10). Episode 1 has none. Rule from now on: generated or our own sounds only.
      All final files, including Short 3, received and checked against their sha256 on 2026-12-29.
      2 Runway usage rights (help page pasted by the user 2026-12-29 Pacific): "yours to use without any
      non-commercial restrictions", including "monetized or non-monetized YouTube uploads"; no credit
      needed. Covers "content you upload and generate", so audio is not named but not excluded; both
      pup barks are Runway generations of 2026-12-03. Doesn't cover claims by others.
      All four uploaded 2026-12-30 and read back from YouTube: private, right dates, made for kids; the
      episode has its thumbnail and English captions. IDs: episode LQntFIubGYw, Shorts w_kQ8HgXd4Y,
      dn6HDdP-oDg, maepSNF9B0g.
      9 YouTube's copyright check: done 2026-12-31 (Pacific). Chol checked YouTube Studio: "Episode 3 and
      its three Shorts show no copyright claim". Every checklist item now has an answer.
      Episode approved for 2027-01-05, Shorts for 2027-01-12, -14 and -16, all 9 AM Pacific.
- [ ] AI disclosure on YouTube.
- [ ] Mark the video **Made for Kids**.
- [ ] Title, description, tags and schedule. Use `08_Production_and_Launch/YouTube_Metadata/`
      as the pattern.

### Still to decide
- [x] Do you also remake the Maria shots in the finished Episode 1 and 2 videos? They still
      show her old lavender outfit. **Decided 2026-12-15: no.** Episodes 1 and 2 stay as they are,
      so the estimate above is unchanged.

Title changed on YouTube Dec 31, 2026 (Chol approved): In or Out? Obstacle Course for Kids ☄️ Backyard Orbiters
