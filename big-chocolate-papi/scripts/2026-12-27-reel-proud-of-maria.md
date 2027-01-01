# Reel, Sun 27 Dec 2026, 7:30pm: "Watching your wife chase a Master's"

Dad to Moms · PROOF · from `calendar/plan-2026-12-21.md`. Written with `/ig-reel` on 2026-12-22.
**On hold.** Chol skipped the 27 December slot, and there's no new date. Before it can run:
1. **Maria's OK.** It's her story. Show her the script and let her change anything.
2. **Real moments from Chol** for lines 3–6. Nothing about Maria's journey is invented.

Nothing is posted.

**Angle:** celebrating Maria's hard work on her Master's in Public Health while raising three
kids, and what it took from both of you. The pride is the point, not the dad.

## Hooks (scored with `hookscore.py`)

| Score | Hook |
|---|---|
| **78.6 STRONG** ← chosen | "Nobody tells you how proud you'll be watching your wife chase a Master's." |
| 58.6 OK | "Nobody tells you how proud you'll be watching your wife chase a degree while raising three kids." (the plan's first idea: too long) |
| 54.8 OK | "My wife raised three kids and earned a Master's. Watch." |
| 52.2 OK | "Nobody tells you how proud you'll be of your wife." |

The spoken hook takes about 4.7 s, so the first on-screen card does the fast work from frame 1:
**3 KIDS + A MASTER'S DEGREE**. "Chase" works whether she has finished or is still going.

## Script (warm, slow, proud)

```
Nobody tells you how proud you'll be watching your wife chase a Master's.
Maria went after her Master's in Public Health with three kids at home.
{{moment 1: where and when she studied, one real scene}}
{{moment 2: one hard moment she pushed through}}
{{moment 3: what you really did to help, honestly and briefly}}
{{status: "And she finished." / "And she's almost there." / the date she graduates}}
Moms, the work you do while everyone's asleep counts.
Tag a mom you're proud of.
```

"Proud" comes back in the last line, so a replay loops onto the hook.

**Filling the gaps:** one short line each (under about 12 words), only what really happened.
The kinds of moments that land: where she studied (the kitchen table, the car at practice), the
hardest week, an exam or a final paper, a night you remember. Keep moment 3 small: the Reel is
about her, not about you helping. If she has graduated, say when; a date or a number is the most
convincing detail in the whole Reel.

## Beat sheet (`beats.py`, 165 words per minute, estimated with typical-length lines)

| Time | Line | On screen (6 words max) | Shot idea |
|---|---|---|---|
| 0:00 | Nobody tells you how proud you'll be… | **3 KIDS + A MASTER'S DEGREE** (up on frame 1) | Maria's hands on a laptop, or a photo of her in a cap and gown if she graduated, with motion in the first frame |
| 0:05 | Maria went after her Master's in Public Health… | **MASTER'S IN PUBLIC HEALTH** | Textbooks or notes, then the kids' toys on the same table (cut halfway) |
| 0:09 | {{moment 1}} | {{3–4 words}} | The real place she studied |
| 0:13 | {{moment 2}} | {{3–4 words}} | Photo or re-created detail of that moment |
| 0:17 | {{moment 3}} | {{3–4 words}} | A small shot: your hands, the kids at bedtime (no faces if you prefer) |
| 0:20 | {{status}} | **SHE DID IT** / {{her date}} | The proud moment: diploma, gown, her smiling (only with her OK) |
| 0:23 | Moms, the work you do… | **MOMS: IT COUNTS** | Late-night lamp, a mug, a quiet room |
| 0:27 | Tag a mom you're proud of. | **TAG A MOM YOU'RE PROUD OF 🤎** | Maria and you, or just Maria, smiling |

**Length:** about 30 seconds.

**On-screen text rules:** keep cards inside the safe area (nothing in the top 230 px or the bottom
480 px of a 1080×1920 frame, right 230 px clear); hook card up from frame 1; burn in captions.
Voiceover over photos or animation, as the plan says. No need for faces unless Maria wants them.

## Checks (so far)

- **Hook:** 78.6 STRONG (weakest signal: stakes, 70). Spoken length 4.7 s, covered by the frame-1 card.
- **Timing:** about 30 s; loop ✓ ("proud").
- **Humanizer:** not run yet. It runs once the real moments are in.
- **Voice file:** affectionate, never humiliating Maria; one ask (tag a mom). ✓
- **Consent:** Maria approves before filming. ⬜

## Quality Bar (`docs/QUALITY_BAR.md`), scored again once the moments are in

| Question | Score now | Why |
|---|---|---|
| The best content I could make? | 3/5 | Strong hook and shape; the real moments are the heart, and they're missing. |
| Will Chol be happy with it? | 4/5 | It celebrates Maria the way the voice file says. Needs Chol's and Maria's OK. |
| Will the audience enjoy it? | 4/5 | "Dad to Moms" pride posts get tagged and shared; moms tag moms. |
| Sponsorship-worthy? | 4/5 | Family-safe, positive, celebrates education. |

## Caption (written with `/ig-caption`, 2026-12-23)

**Don't paste it yet:** Maria reads it and says yes, and both `{{gaps}}` get filled with real details.

```
Tag a mom you're proud of. 🤎

This is about my wife, Maria. She went after her Master's in Public Health while raising three kids with me.

{{one real moment, in a line or two}}

{{status line}}

Maria, I saw how hard you worked for this. I'm proud of you. Our kids have a mom who went for it.

And to every mom studying after bedtime: it counts. Keep going.

#momlife #mastersdegree #publichealth #proudhusband
```

- **Moment:** use one the Reel doesn't already tell in full, or add a detail to it.
- **Status line, pick the true one:** "She finished in {{month}}." / "She graduates in {{month}}." /
  "She's still going, and she's almost there." If she's still studying, also change "worked" to "work".
- **Job A:** the Reel carries the hook, so line 1 is the ask (same as the Reel's last line).
- **Ask:** one (tag a mom). The linter says "no call to action" only because its list doesn't include
  "tag"; everything else passes.
- **Search terms:** "Master's in Public Health", "raising three kids", "mom studying".
- **Tagging:** tag Maria's account only if she wants that. No school name or work details without her OK.
- **Human score:** 77.5 PASS, with stand-in details. Run it again with the real ones.
