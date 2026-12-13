# Backyard Orbiters (Season One)

> **Project brief.** Facts below come from the "Adiang Animation studio" Claude Code session
> (summary dated 2026-12-12), where the show is being produced. That session's files are the
> source of truth; update this brief when they change.

## The brief

| Question | Answer |
|---|---|
| What is it, in one sentence? | A kids' animated space series by Adiang Film Studio / NorthStar Media House (renamed from *Star Explorers* on 2026-12-06) |
| Format (videos, Shorts/Reels, series, posts, images...) | Season 1: 10 episodes of 2:30 each, plus 3 Shorts cut from each episode |
| Platforms (YouTube, Instagram, TikTok...) | YouTube |
| Handle(s) | @StarExplorersNSMH (kept after the rename) |
| Who is it for? | Kids aged 4-8 |
| Main characters | Chol, Maria (mom), Kamau, Anyiel, Sebastian, and the space pups Tiko and Ocean. Full details in the character bible |
| How often do you publish? | TBD |
| Monthly budget for tools | TBD |
| Current status | Episodes 1-2 final, with thumbnails and 6 Shorts. Episode 3 "Comet Trail Obstacle Course": storyboard done (55 keyframes) |

## Production facts (from the Adiang session)

- **Goal:** grow to the scale of the biggest preschool channels on YouTube.
- **Locked voices (Runway):** Chol = Charon, Maria = Kore, Kamau = Fenrir, Anyiel = Zephyr,
  Sebastian = Puck. The pups use the barks from Episode 1. Never change a locked voice.
- **Maria's outfit is locked (2026-12-08):** forest-green short-sleeve crew-neck T-shirt, black
  ankle-length leggings, white sneakers, black watch.
- **Video model:** Kling 4 Flash on Runway. Prompts repeat each character's full wardrobe text
  and never name studios, artists or creators.
- **Where files live:** the master folder is in the Adiang session's workspace
  (`/home/user/Backyard_Orbiters/`). Backups are downloadable zips and the OpenArt
  "Personal Project". Cloud session workspaces are temporary, so keep the zips somewhere safe.
- **Open items (as of 2026-12-12):** Runway credits are 0. A top-up is needed to remake the
  22 Episode 3 keyframes that still show Maria's old lavender outfit, and her green character
  sheet. The Episode 3 thumbnail file still needs saving into the project.

## Made for Kids rules (YouTube)

Videos aimed at children must be marked **Made for Kids** when uploading. YouTube then turns
off comments, personalised ads and some features such as notifications and the mini-player,
so earnings per view are usually lower. Plan the budget with that in mind. Mass-produced or
low-effort AI videos for kids are also more likely to be demonetised, so each episode needs a
real story and consistent characters.

## Folders

This folder uses the same numbered layout as the master production folder in the Adiang
workspace and the Master Game Plan, so a file has the same place in both.
**Start with [`00_START_HERE/README.md`](00_START_HERE/README.md).**

| Folder | What goes here | In git now |
|---|---|---|
| `00_START_HERE/` | Start-here guide, Master Game Plan v2, corrections log | ✅ |
| `01_Series_Bible/` | Series bible | empty |
| `02_Season_1_Scripts/` | Episode scripts (save as `.md` so they can live in git) | empty |
| `03_Characters/` | `character_bible.md`; `Current_References/` for the approved character sheets | ✅ bible |
| `04_Branding/` | Logo, key art, colours, fonts | empty |
| `05_Houston_Landmarks/` | Landmark facts and reference images for Episodes 4-10 | empty |
| `06_Video_Production/EpNN_*/` | One folder per episode: shot list, beat map, shot sheet | ✅ Ep01, Ep03 |
| `07_Season_2_and_Early_Ideas/` | Story bank and new ideas, one file per idea | empty |
| `08_Production_and_Launch/` | Production checklist; YouTube titles, descriptions and tags | ✅ |
| `09_Development_History/` | Timeline and old versions | empty |
| `10_Related_Star_Explorers_Channel_Work/` | Notes on the Star Explorers songs | empty |
| `11_Voices_and_Audio/` | Locked voice notes, pup barks, music and sound-effect lists | empty |
| `12_Sets_and_Props/` | Set and prop references | empty |
| `13_Pipeline/` | Build scripts (`scripts/`) and their prompt and edit data (`data/`) | ✅ |

**Big files are not saved to git.** Videos, audio, zips, Word files, PDFs and each
episode's `keyframes/` and `clips/` folders are ignored automatically. The full copies live
in the Adiang workspace and its backup zips, so keep those zips somewhere safe (for example
Google Drive). Small images such as character sheets and logos can go in git.

## Next step

Episode 3 is next: top up Runway credits, remake the 22 keyframes that still show Maria's
lavender outfit, then animate. The step-by-step list with a credit estimate (about 2,600
Runway credits) is in
[`06_Video_Production/Ep03_Comet_Trail_Obstacle_Course/Ep03_TODO.md`](06_Video_Production/Ep03_Comet_Trail_Obstacle_Course/Ep03_TODO.md).
See `00_START_HERE/README.md` for the full pipeline and rules.
