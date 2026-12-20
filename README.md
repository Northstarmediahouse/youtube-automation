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
| voice | Locked voice per channel: ElevenLabs, or free Kokoro on your computer | ELEVENLABS (OPENAI backup; Kokoro: none) |
| visuals | Wikimedia Commons / Pexels / AI images / HappyWan clips + licence log | PEXELS, OPENAI |
| assemble | FFmpeg: motion, music ducking, captions, -14 LUFS, Shorts | - |
| thumbnail | AI art + text overlay | OPENAI (text: ANTHROPIC or FreeLLMAPI) |
| upload | Metadata, chapters, schedule, AI-content disclosure | OAuth client (text: ANTHROPIC or FreeLLMAPI) |

## Free voice (Kokoro)
Kokoro is an open-source voice (model Apache 2.0, engine MIT; allowed for monetised videos) that
runs on your own computer: no key, no GPU, nothing billed. It speaks at about real time on an
ordinary computer, so a 10-minute video takes roughly 10 minutes to voice.

1. Install the engine: `pip install kokoro-onnx`
2. Download the voice model once (about 120 MB): `python -m pipeline kokoro-setup`
3. List the voices: `python -m pipeline voices --provider kokoro`
4. Compare by ear: `python -m pipeline voice-samples business-money-docs am_michael am_adam bm_george --provider kokoro`
   (files land in the channel's `brand/voice_samples/`)
5. Voice one video with it: `python -m pipeline voice business-money-docs 001 --provider kokoro`

Each channel's starting Kokoro voice is under `voice.kokoro` in its `channel.yaml`. To make Kokoro
the channel's normal voice, set `voice.provider: kokoro`. One voice per video: providers are never
mixed. Once a channel has launched, keep its voice: listeners know it.

## AI clips (HappyWan in vidIQ)
AI video clips for both channels are made with HappyWan in vidIQ (set in each channel's
`style.ai_clip`). vidIQ has no API the pipeline can call, so clips are made outside it: Claude can
make them through vidIQ, or you can make them in vidIQ yourself. After the visuals stage, open
`videos/NNN-*/clips/CLIPS_TODO.md`: it lists the shots worth a clip, the exact file name, the
length and shape (16:9, or 9:16 for Shorts), a prompt, and a rough credit cost. Save the clip in
that `clips/` folder, add its row to `clips/clips.csv` (tool, plan, date, prompt, and
`commercial_use = yes` once you have watched the clip and it shows no real person, logo or
someone else's work; vidIQ's Terms of Service, section 14, allow commercial use on any plan),
then run the visuals stage again. A clip without a complete row is not used. The clip's own sound
is removed at assembly. Clips are logged in `licences.csv` and turn on the AI-content disclosure
at upload. Scripts ask for a clip with `> VISUAL: clip | prompt` (at most about 3 per video);
until it is made, that shot uses an AI image.

## Optional: free models with FreeLLMAPI
[FreeLLMAPI](https://github.com/tashfeenahmed/freellmapi) is a free app that runs on your own
computer and sends requests to free AI models. The pipeline can use it for two low-stakes
writing tasks, to save Claude costs:

| Task name | What it writes |
|---|---|
| `metadata` | Upload stage: YouTube description, chapter names, tags, hashtags, Short descriptions |
| `thumbnail` | Thumbnail stage: the 3 thumbnail text options |

Research, fact-checks and scripts always use Claude: free models can't search the web and get
facts wrong more often. To turn it on, install and open the app, then set these in `.env`:

```
FREELLMAPI_KEY=freellmapi-...          # the unified key from the app's Keys page
FREELLMAPI_TASKS=metadata,thumbnail     # either or both
FREELLMAPI_URL=http://127.0.0.1:31415/v1   # desktop app (Docker installs: http://localhost:3001/v1)
```

Run `python -m pipeline doctor` to check it shows `ON`. The app must be running while the
pipeline runs. If FreeLLMAPI fails or gives a broken answer, the pipeline uses Claude instead
(when `ANTHROPIC_API_KEY` is set) and prints that it did. Every free answer prints which model
wrote it. **Check the description and thumbnail text before publishing**, as you would anyway:
free models make more mistakes. Free tiers also have their own terms; some use your prompts for
training, so don't send anything private.

Heavy media (audio, assets, renders, clip files) is git-ignored; keep backups in cloud storage.
