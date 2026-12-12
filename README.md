# YouTube Automation: two faceless channels

| Folder | Channel | Format |
|---|---|---|
| `channel-1-african-history/` | African history & culture | Long-form documentaries, 8-15 min, plus 3 Shorts each |
| `channel-2-business-money-docs/` | Business & money documentaries | Long-form, 10-15 min, plus 3 Shorts each |
| `pipeline/` | Shared engine for both channels | Python 3.11+ |

## Other projects
These have their own folders but are not part of the video pipeline yet. Each folder's
README holds a short project brief to fill in.

| Folder | Project |
|---|---|
| `backyard-orbiters/` | Backyard Orbiters (Season One) |
| `mosaic-moments/` | Mosaic Moments |
| `big-chocolate-papi/` | @Big_Chocolate_Papi (social and content brand) |

Launch deadline: **Jan 10, 11:59 PM**. Plan: `docs/ROADMAP.md`.

## Quick start
```bash
pip install -r requirements.txt
cp .env.example .env          # local runs only; fill in your keys
python -m pipeline doctor     # shows what is ready
python -m pipeline new african-history "The Golden Empire of Mali"
python -m pipeline list
```

## How a video moves through the pipeline
`idea → scripted → approved (you review) → voiced → visuals → rendered → thumbnail → scheduled → published`

The `approved` step is required: the pipeline refuses to voice a script that no
person has reviewed (`python -m pipeline approve <channel> <NNN> <your-name>`).
See `docs/COMPLIANCE.md` for the reason.

## Stages (`pipeline/stages/`)
| Stage | Does | Keys |
|---|---|---|
| research | Topic mining, outliers, titles + hooks | ANTHROPIC, YOUTUBE |
| script | Retention-structured script + sources | ANTHROPIC |
| voice | Locked ElevenLabs voice per channel | ELEVENLABS (OPENAI backup) |
| visuals | Wikimedia Commons / Pexels / AI images / hand-made clips + licence log | PEXELS, OPENAI |
| assemble | FFmpeg: motion, music ducking, captions, -14 LUFS, Shorts | - |
| thumbnail | AI art + text overlay | OPENAI |
| upload | Metadata, chapters, schedule, AI-content disclosure | OAuth client |

## Hand-made AI clips (Google Flow and other free tools)
Free web tools such as Google Flow (about 5 Veo clips a day on the free plan) have no API, so
clips are made by hand. After the visuals stage, open `videos/NNN-*/clips/CLIPS_TODO.md`:
it lists the shots worth a clip, the exact file name to save each as, and a prompt. Save the
clip in that `clips/` folder, add its row to `clips/clips.csv` (tool, plan, date, prompt, and
`commercial_use = yes` once you have checked the tool's terms allow monetised use on your
plan), then run the visuals stage again. A clip without a complete row is not used. Clips are
logged in `licences.csv` and turn on the AI-content disclosure at upload. Scripts can also ask
for a clip with `> VISUAL: clip | prompt`; until you make it, that shot uses an AI image.

Heavy media (audio, assets, renders, clip files) is git-ignored; keep backups in cloud storage.
