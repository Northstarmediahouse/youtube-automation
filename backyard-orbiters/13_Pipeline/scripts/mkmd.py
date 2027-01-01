import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]  # the Backyard_Orbiters folder
E3=ROOT/'06_Video_Production/Ep03_Comet_Trail_Obstacle_Course'
P=json.load(open(ROOT/'13_Pipeline/data/kf3_prompts.json')); S=json.load(open(E3/'shotlist.json'))
fix={23:"Waist-up framing, the speaking character's face large, clear and well lit, turned three-quarters toward camera, mouth gently closed. Medium shot of Kamau crouching alone on the grass beside an orange cone he has just set back upright, kind calm smile looking off-screen toward his little brother. Kamau is the only person in the frame.",
28:"Medium shot on the grass beside the low wooden patio bench: Maria and Kamau both stand on the grass facing each other; Maria hands a soft orange foam ball to Kamau, a small round silver stopwatch hanging from a red wrist strap on her wrist; the empty shallow cardboard tray sits on the bench behind them. Kamau's head is level with Maria's eyes. Nobody stands on the bench.",
30:"Waist-up framing, the speaking character's face large, clear and well lit, turned three-quarters toward camera, mouth gently closed. Medium shot of Kamau standing on the lawn holding up a soft orange foam ball, excited grin, looking down toward the pups off-screen. Camera faces the brick house exactly as in @course. No animals in frame.",
47:"Low medium shot: Ocean and Tiko sit proudly on a small blue-and-yellow checkered picnic mat on the grass beside the course, each with a small folded gold-star award card standing on the mat in front of them; navy and pink collars with round gold paw-print tags clearly visible. Camera faces the brick house exactly as in @course.",
54:"Medium-wide group shot: Chol, his phone tucked away in his shirt pocket and both hands empty, stands beside Maria and the children and they all throw both arms up in a joyful cheer; Ocean and Tiko bounce at their feet."}
def action(n):
    if n in fix: return fix[n]
    return P[str(n)]['prompt'].split(' Setting:')[0].split(' Characters (must')[0]
L=["# Backyard Orbiters — Episode 3: “Comet Trail Obstacle Course”","## Shot list (storyboard v1, for approval)","",
"Runtime 2:30 · 55 shots · 5 scenes · 16:9. Locked script beats: title card 0:02–0:06 with comet route graphic · IN/OUT labels 0:55–1:00 · ball delivery 1:45 · shared “Woof!” 1:52 · stopwatch click 1:56 · logo 2:27–2:30.","",
"**Every visual prompt below is sent with the same locked blocks** (not repeated in each row): the @course backyard setting (brick ranch house, covered patio, trampoline left, live oak + tire swing right, sunflower beds, wooden fence, exactly three orange cones in a zigzag + one blue hoop), the scale line (Kamau tallest child, Anyiel 4, Sebastian the only toddler), each character’s full locked wardrobe/hair/colour text and sheet reference, and the style line (stylized 3D animated feature look, warm sunny light, no text, no extra people). Shots marked 🎙 are lip-sync frames (2K, waist-up).","",
"Voices: Chol = Charon · Maria = Kore · Kamau = Fenrir · Anyiel = Zephyr · Sebastian = Puck · Ocean & Tiko = Episode 1 barks.",""]
cur=None
for s in S:
    if s['scene']!=cur:
        cur=s['scene']; L+=["",f"### Scene {cur}","","| Scene # | Shot · TC | Visual prompt | Camera angle | Dialogue | Audio / SFX |","|---|---|---|---|---|---|"]
    n=s['shot']; lip=' 🎙' if s['lip'] else ''
    c=lambda t:t.replace('|','/').replace('\n',' ')
    L.append(f"| {s['scene']} | **{n:02d}**{lip} · {s['tc']} | {c(action(n))} | {c(s['camera'])} | {c(s['dialogue'])} | {c(s['sfx'])} |")
open(E3/'Ep03_shotlist.md','w').write('\n'.join(L)+'\n')
print(len(L))
