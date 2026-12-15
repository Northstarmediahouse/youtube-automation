# Backyard Orbiters: Character Bible (v2, aligned with the Master Game Plan, 2026-12-08)

**Rule for the whole series:** every character must match their sheet in `Current_References/`. That covers look, outfit, scale, expressions and voice.
- Every image or video prompt repeats the character's locked description below.
- Every generation also passes that character's sheet as a reference image.

**Which source wins when files disagree:**
1. The latest user-approved character sheet and the user's explicit decisions.
2. The revised Season 1 scripts.
3. The series bible.

Older logos printed on the sheets ("Star Explorers") do not change the series title.

| Character | Current sheet (`Current_References/`) | vidIQ imageId |
|---|---|---|
| Chol (Dad) | chol_dad.webp | c5ae09e2-eaa6-4bbc-a4cb-15a5bdc38d65 |
| Maria (Mom) | **maria_mom_v2_APPROVED.png** (face) + **maria_mom_v3_green_outfit_APPROVED.png** (outfit, locked 2026-12-08) | re-upload before use* |
| Kamau (Big brother, 10) | kamau_older_brother.webp | 412cdf99-1414-420c-8c98-9b9dcd73794a |
| Anyiel (Little sister, 4) | anyiel_little_sister.webp | 2f7ed4a3-aa73-41dc-a51e-8bc4d61a6b5b |
| Sebastian (Baby brother, 2) | sebastian_baby_brother.webp | 8e4979ad-9636-4188-9042-e104103fe90b |
| Ocean (male pup, navy collar) | ocean_blue_collar.webp | 0b89f737-4a41-4c58-be44-440f5cb4f165 |
| Tiko (female pup, pink collar) | tiko_pink_collar.webp | b5dc73c5-7294-44ec-a689-52ffb5fa0904 |

\*The old vidIQ Maria imageId (781b2647…) points to the **v1 face**, which is retired. Use the Runway link for Maria in `13_Pipeline/data/refmap.json`, or re-upload `maria_mom_v2_APPROVED.png`.

## ✅ Maria's outfit — LOCKED: green (user decision, 2026-12-08)

The user resolved the open decision by editing the approved thumbnails to show Maria in the Master Game Plan outfit. **Green is now locked** from Episode 3 onward:
- Forest-green short-sleeve crew-neck T-shirt, black ankle-length leggings, white sneakers, black watch, gold hoop earrings.
- Face: unchanged v2 face (`maria_mom_v2_APPROVED.png` stays the **face** reference).
- Outfit references: `maria_mom_v3_green_outfit_APPROVED.png` (standing, full body) and `maria_mom_v3_green_outfit_ep01_pose.png` (running). Both are cropped from the user's edited Episode 2 and Episode 1 thumbnails. Pass the v2 face sheet **and** a v3 outfit crop as references in every Maria shot.
- The lavender outfit is retired. It still appears in the Episode 1 and 2 final videos, and they stay that way: the user decided on 2026-12-15 not to remake those Maria shots. Green applies from Episode 3 onward.
- A full turnaround sheet (v2 face + green outfit) should be generated once Runway credits are topped up.

## Locked descriptions (paste into every prompt)

- **Chol (Dad):** tall, slim-fit Black dad in his 30s.
  - Look: deep brown skin, short tight black curls, neat trimmed beard.
  - Outfit: navy denim overshirt with sleeves rolled up, over an ivory T-shirt with a small gold star. Cuffed olive-khaki chinos, navy canvas sneakers with white soles, black watch.
  - Prop: a telescope.
  - Role: playful mission language and patient, practical help.
- **Maria (Mom):** petite, curvy Mexican mom from Mexico City, in her 30s, about 5 ft tall.
  - Look: warm tan skin, brown eyes, a round face with soft cheeks, long wavy dark-brown hair with caramel highlights, gold hoop earrings, a warm smile.
  - Outfit: forest-green short-sleeve crew-neck T-shirt, black ankle-length leggings, white sneakers, black watch. *(Locked 2026-12-08; lavender retired.)*
  - Role: bilingual, encouraging teacher energy.
- **Kamau (10):** tall, slim boy. The patient, curious older sibling, often planning, drawing, or helping the crew take the first step.
  - Look: warm brown skin, short tight dark-brown curls.
  - Outfit: navy zip hoodie with cream hood lining and a small gold star on the chest. White T-shirt with a blue-and-orange ringed-planet graphic (the planet belongs on the T-shirt, not the hoodie). Khaki cargo SHORTS, never long pants. White crew socks with blue stripes, navy-and-gold high-tops.
  - Fixed props: a bright green BMX, a navy helmet with a gold star (worn while riding), and a spiral notebook. The notebook is the **Houston discovery log** for Episodes 4–10.
- **Anyiel (4):** imaginative, energetic, eager to make everything an adventure. Her enthusiasm can create a small problem, but she contributes ideas and learns to share turns.
  - Look: warm brown skin, brown eyes, two big full puffs of dark-brown curls (never braids).
  - Outfit: pink vented bike helmet with yellow and lavender stars. Pink ruffle-sleeve bodice with a gold crown (no tiara). Layered pink, lavender and blue tutu with tiny gold stars. Pink sneakers.
  - Vehicle: a pink three-wheeled scooter.
- **Sebastian (2):** a curious toddler.
  - Look: chubby, with warm brown skin, round cheeks and full, round, springy dark-brown curls (never straight hair). Always barefoot.
  - Outfit: royal-blue T-shirt with an orange-and-white rocket. Blue shorts with a planet-and-star print.
  - Prop: a red-and-white toy rocket with a blue window.
  - Behaviour: speaks in simple words and joyful sounds, and moves like a real toddler.
- **Ocean:** male. A stocky, fluffy schnauzer-like pup.
  - Look: gray with a fuller silver-white beard and eyebrows, and dark folded ears. Clearly bigger than Tiko.
  - Collar: navy, with a round gold paw-print tag.
  - Role: calm and watchful, usually close to Kamau.
- **Tiko:** female. A smaller, leaner pup.
  - Look: **light silver-gray** (not white), with a shaggy muzzle and legs and dark folded ears.
  - Collar: pink, with a round gold paw-print tag.
  - Role: lively and playful, usually close to Anyiel.

### Pup rules

- Never swap the collars.
- Never merge the two pups into one.
- Never show both carrying one ball. One pup carries the ball and the other runs alongside, as each script specifies.

### Ages

The cartoon ages are 10, 4 and 2. They are character ages, not a record of any real children. Use the approved designs for appearance and proportion rather than generic features based on heritage.

## Voices (locked)

The voices were locked in Episode 1. They are generated in Runway (gemini-3.8-flash-tts) with the same voice and style every episode. The masters are in `11_Voices_and_Audio/Locked_Voices/`.

| Character | Runway voice | Style |
|---|---|---|
| Chol | Charon | Warm, friendly dad, medium-low |
| Maria | Kore | Bright, warm mom, medium; a bilingual Latina, like an encouraging teacher |
| Kamau | Fenrir | Cool, composed 10-year-old boy, slightly low and raspy; calm and articulate with dry confidence; understated but warm and proud |
| Anyiel | Zephyr | Sparkly, giggly 4-year-old |
| Sebastian | Puck | Tiny, giggly 2-year-old |
| Ocean | Bark (`11_Voices_and_Audio/Pup_Barks/ocean_bark.mp3`) | Deeper, rounder |
| Tiko | Bark (`11_Voices_and_Audio/Pup_Barks/tiko_bark.mp3`) | Brighter, higher |

**Recurring sound beat:** Ocean and Tiko bark together **once, at 1:52**, in every episode.

## Historical note: Episode 1 sheet check (2026-12-05)

Eleven off-model shots were found: 5, 9, 10, 18, 25, 30, 33, 34, 35, 39 and 40. All of them were remade before Episode 1 was approved as final on 2026-12-06. The Maria shots were later rebuilt with the v2 face.
