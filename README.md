# YouTube Automation: two faceless channels

| Folder | Channel | Format |
|---|---|---|
| `channel-1-african-history/` | African history & culture | Long-form documentaries, 8-15 min, plus 3 Shorts each |
| `channel-2-business-money-docs/` | Business & money documentaries | Long-form, 10-15 min, plus 3 Shorts each |
| `pipeline/` | Shared engine for both channels | Python 3.11+ |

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
| visuals | Wikimedia Commons / Pexels / AI images + licence log | PEXELS, OPENAI |
| assemble | FFmpeg: motion, music ducking, captions, -14 LUFS, Shorts | - |
| thumbnail | AI art + text overlay | OPENAI |
| upload | Metadata, chapters, schedule, AI-content disclosure | OAuth client |

Heavy media (audio, assets, renders) is git-ignored; keep backups in cloud storage.
