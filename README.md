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
| visuals | Wikimedia Commons / Pexels / AI images / HappyWan clips + licence log | PEXELS, OPENAI |
| assemble | FFmpeg: motion, music ducking, captions, -14 LUFS, Shorts | - |
| thumbnail | AI art + text overlay | OPENAI |
| upload | Metadata, chapters, schedule, AI-content disclosure | OAuth client |

## AI clips (HappyWan in vidIQ)
AI video clips for both channels are made with HappyWan in vidIQ (set in each channel's
`style.ai_clip`). vidIQ has no API the pipeline can call, so clips are made outside it: Claude can
make them through vidIQ, or you can make them in vidIQ yourself. After the visuals stage, open
`videos/NNN-*/clips/CLIPS_TODO.md`: it lists the shots worth a clip, the exact file name, the
length and shape (16:9, or 9:16 for Shorts), a prompt, and a rough credit cost. Save the clip in
that `clips/` folder, add its row to `clips/clips.csv` (tool, plan, date, prompt, and
`commercial_use = yes` once you have checked vidIQ's terms allow monetised use on your plan),
then run the visuals stage again. A clip without a complete row is not used. The clip's own sound
is removed at assembly. Clips are logged in `licences.csv` and turn on the AI-content disclosure
at upload. Scripts ask for a clip with `> VISUAL: clip | prompt` (at most about 3 per video);
until it is made, that shot uses an AI image.

Heavy media (audio, assets, renders, clip files) is git-ignored; keep backups in cloud storage.
