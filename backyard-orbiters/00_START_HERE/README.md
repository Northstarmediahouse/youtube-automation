# Backyard Orbiters: Start Here

Adiang Film Studio / NorthStar Media House. Season 1 is 10 episodes of 2:30 each.
**Every new file for the series goes into this folder,** using the numbered layout below. That layout matches the Master Game Plan.

**Read first:**
1. `Backyard_Orbiters_Master_Game_Plan_v2.pdf` (also as .docx and .md). This is the current plan.
2. `Corrections_Log.md` lists what changed from the ChatGPT v1 plan (`…_ORIGINAL_2026-12-08.pdf`).
3. `03_Characters/character_bible.md` has the locked look, outfit and voice for every character.

## Status (2026-12-08)

| Ep | Title | Status |
|---|---|---|
| 01 | The Great Backyard Orbit | ✅ Final, approved 2026-12-06 |
| 02 | The Cardboard Starship | ✅ Final, approved 2026-12-06 |
| 03 | Comet Trail Obstacle Course | 🟡 Storyboard done (55 keyframes); Kling 4 Flash test passed; production is waiting on a credit top-up (~1,700) |
| 04–10 | Houston History Adventures | Scripts ready; landmark reference images needed |

**✅ Maria's outfit is locked (2026-12-08):** forest-green short-sleeve T-shirt, black ankle-length leggings, white sneakers, black watch. Lavender is retired; it remains only in the Episode 1–2 final videos. Episode 3 needs its 22 Maria keyframes remade before animation.

## Folder map

| Folder | Contents |
|---|---|
| `00_START_HERE/` | This README; master plan v2 (md/docx/pdf) and the original v1 PDF; corrections log; `Asset_Index.csv`; `SHA256SUMS.txt` |
| `01_Series_Bible/` | Series bible |
| `02_Season_1_Scripts/` | Revised scripts: Episode 1, Episode 2, Episode 3, and Episodes 4–10 combined |
| `03_Characters/` | `character_bible.md`; `Current_References/` (the 7 approved sheets: Maria v2 face + v3 green outfit); `Earlier_Iterations/` |
| `04_Branding/` | Official logo and key art; logo alternates; old Star Explorers logos |
| `05_Houston_Landmarks/` | Landmark fact sheet for Episodes 4–10 (reference images still to be added) |
| `06_Video_Production/EpNN_*/` | Each episode's `final/` (mp4, srt, thumbnail), clips, lip-sync clips, audio lines, keyframes, shot list and beat map |
| `07_Season_2_and_Early_Ideas/` | Story bank (20 concepts); Season 2 brief (writing date Jan 15, 2027) |
| `08_Production_and_Launch/` | Per-episode production checklist and season tracker; brand and channel details |
| `09_Development_History/` | Timeline; Star Explorers Episode 1 backups; studio homepage draft |
| `10_Related_Star_Explorers_Channel_Work/` | Notes on the turtle, frog and dinosaur songs |
| `11_Voices_and_Audio/` | `Locked_Voices/`, `Pup_Barks/`, `Music/`, `SFX_Ep01/`, `SFX_Ep02/` |
| `12_Sets_and_Props/` | Cardboard starship references; Comet Trail course reference |
| `13_Pipeline/` | Production scripts; prompt and task JSON; `data/refmap.json` (Runway reference links); end-card and wipe graphics |

## Locked rules

1. Match the sheets in `03_Characters/Current_References/` exactly. Paste each character's locked text into every prompt and pass their sheet as a reference image.
2. No studio, artist or creator names in prompts.
3. Locked voices: Chol = Charon, Maria = Kore, Kamau = Fenrir, Anyiel = Zephyr, Sebastian = Puck. The pups use the Episode 1 barks. Any new character voice needs the user's approval.
4. Seamless dialogue with no dead air.
5. Each beat map marks the lesson, the peak emotion and the peak action.
6. Shot-list columns: Scene #, visual prompt, camera angle, audio/SFX.
7. QC every shot yourself and regenerate drift immediately. Report credits spent. Approval gates are only for new voices and major milestones.
8. Fixed timings: double bark at 1:52; logo end card at 2:27–2:30.
9. Delivery: 1920×1080, 24 fps, H.264/AAC, −14 LUFS, true peak −1.2 dBTP.

## Runway pipeline (Max plan, workspace "NorthStar")

- **Keyframes:** `nano-banana-pro`, 16:9. Use 2K for lip-sync shots and 1K for the rest. 20 credits each.
- **Video:** **Kling 4 Flash (`kling-4-flash`)** is the standard for all Adiang projects, set 2026-12-08.
  - About 9.4 credits/s at 720p; clips of 3–20 s; no end frame.
  - Start each clip from the keyframe `taskId` and pass the character sheets as `referenceImages`.
  - Always strip Kling's native audio.
  - Use Kling 4 (`kling-4`) as the fallback when a shot needs 1080p.
- **Lip-sync:** talking video, about 2 credits per shot.
- **Voice lines:** TTS, about 1 credit each.
- **References:** the links in `13_Pipeline/data/refmap.json` are signed and expire. If one fails, re-upload the sheet from `03_Characters/Current_References/`. The course reference is taskId `9479fefb-4e19-4a7e-a0a1-e59e8be8486f`.

## Episode 3 fixes to carry forward

- Waist-up redos for shots 3, 4, 6 and 30 if they're used for lip-sync.
- Kamau reads short in group frames (shots 7, 25, 28 and 54): add height cues.
- Tiko comes out too white: say "light silver-gray" more strongly.
- Shot 5: show the toy-rocket handoff to Maria clearly.
- Locked timings: bark at 1:52, stopwatch click at 1:56, logo at 2:27–2:30.
