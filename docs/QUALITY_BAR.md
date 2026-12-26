# The Quality Bar

Nothing goes out (no video, Reel, carousel, Short, b-roll pack or caption) until it passes this
page. Part of the 2027 plan: [`2027_AWAKEN_YEAR.md`](2027_AWAKEN_YEAR.md).

## The four questions (Chol's rule, 2026-12-19)

Claude answers each one **honestly** at the end of every piece, with a score from 1 to 5 and one
line of why. Anything under 4 gets fixed before it's shown as finished, or the gap is named plainly.

1. **Did I make the very best content I could make?**
   Did it get a second draft? Is every line, shot and frame there for a reason?
2. **Is my partner Chol going to be happy with this content?**
   Does it sound like Chol, match the voice file and respect the off-limits list?
   Would Chol be proud to put their name on it?
3. **Is the audience going to enjoy it?**
   Does the hook stop the scroll in under 3 seconds? Is there a payoff? Would someone save it or share it?
4. **Is this sponsorship-worthy?**
   Would a family, finance or education brand be happy to appear next to it?

> "Perfect" means *the best we can make it this week*, and better next week.
> Shipping good work every week beats waiting months for perfect work.

## The checks behind the questions

| Check | How | Applies to |
|---|---|---|
| Hook scores 75+ | `hookscore.py` (instagram-agent plugin) | Reels, Shorts, video openings |
| Sounds human, not AI | `detect.py`: no AI phrases, real specifics, varied rhythm | All scripts and captions |
| No made-up facts, numbers or stories | Real moments come from Chol; facts have 3+ sources | Everything |
| Fits the voice file | `big-chocolate-papi/brand/voice.md` | Papi |
| Passes YouTube's monetisation checklist | `docs/COMPLIANCE.md` | Quiet Wealth, Chronicles |
| Clean audio, no clipping, captions burned in | Listen through once with headphones | All video |
| Text inside the safe zone, readable on a phone | Check on a real phone screen | All video and carousels |
| Brand-safe: no humiliating family members, no shock bait, swearing mild and rare | Voice file off-limits list | Everything |
| Disclosures in place | "Paid partnership" / #ad, affiliate note, AI disclosure where needed | Any sponsored, affiliate or AI-made content |
| Stock footage is what it claims | Landmarks confirm any named city or country (a Pexels "Helsinki" clip was Tallinn); no blank phone or laptop screens; gadgets match the year being discussed; no stranger, and no other real person, on screen while someone is being named | Any stock photo or clip |
| No picture overstays | No single picture or clip, with the cards laid over it, holds longer than about 25 seconds (M-Pesa had four at 35 to 45); the thing being named is visible while it is named | Any long video |
| Rights cleared | Music licensed, images credited, kids' faces only with Chol's OK | Everything |

## Watch-through before Chol sees it (Chol's rule, 2026-12-24)

Every video, Reel and Short, on the **finished file**, not the parts:

1. **Plays whole:** picture and sound are the same length; no black, frozen or missing shots.
2. **Picture fits the words:** lay frames with timestamps next to the captions. Each picture shows what the voice is saying at that moment.
3. **Animation:** hands, faces, outfits and props stay the same from shot to shot and match the character sheets.
4. **Voices:** transcribe the final audio and compare it with the script. Right speaker, right names, lips match.
5. **Flow:** no dead air, rushed lines or dragging parts; music sits under the voice; cuts land on the beat of the story.
6. **Words on screen:** spelling, safe zone, captions not covering anything. No flags, real likenesses or stray writing.

Say which of these were checked and which need Chol's eyes or ears. "The file plays" is not a check of 2 to 5.

**When Chol gives feedback:** fix it, then add one line to Lessons in [`BATMAN_TOOLKIT.md`](BATMAN_TOOLKIT.md)
and, where it can be automated, a check or test in the pipeline, so it can't happen twice.

## Getting better every week

Every Sunday, Claude names:
- **One thing that worked**, and how to do more of it.
- **One thing to improve**, and the change we'll make next week.
- **One new tool, format or trend** worth testing (checked for real cost and commercial-use terms).
