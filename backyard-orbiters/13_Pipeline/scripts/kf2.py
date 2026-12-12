import json
D={
'chol':"@chol Chol (Dad): tall, slim-fit Black dad in his 30s. Deep brown skin, short tight black curls, neat trimmed beard. Navy denim overshirt with sleeves rolled up, over an ivory T-shirt with a small gold star. Cuffed olive-khaki chinos, navy canvas sneakers with white soles, black watch.",
'maria':"@maria Maria (Mom): petite, curvy Mexican mom in her 30s, about 5 ft tall. Warm tan skin, brown eyes, long wavy brown hair with caramel highlights, gold hoop earrings. Open lavender shirt with rolled sleeves over a white top. Tan cargo joggers, brown belt, white sneakers, black watch.",
'kamau':"@kamau Kamau (10): tall, slim boy. Warm brown skin, short tight dark-brown curls. Navy zip hoodie with cream hood lining and a small gold star on the chest. White T-shirt with a blue-and-orange ringed-planet graphic. Khaki cargo SHORTS (never long pants). White crew socks with blue stripes, navy-and-gold high-tops. No helmet.",
'anyiel':"@anyiel Anyiel (4): warm brown skin, two big puffs of dark-brown curls below her helmet. Pink vented bike helmet with yellow and lavender stars. Pink ruffle-sleeve bodice with a gold crown (no tiara). Layered pink, lavender and blue tutu with tiny gold stars. Pink sneakers.",
'sebastian':"@sebastian Sebastian (2): chubby toddler with warm brown skin, round cheeks and full, round curly dark-brown hair. Always barefoot. Royal-blue T-shirt with an orange-and-white rocket. Blue shorts with a planet-and-star print.",
'ocean':"@ocean Ocean: male. Stocky, fluffy gray schnauzer-like pup with a fuller silver-white beard and eyebrows and dark folded ears. Navy collar with a round gold paw-print tag. Clearly bigger than Tiko.",
'tiko':"@tiko Tiko: female. Smaller, leaner, lighter silver-gray pup with a shaggy muzzle and legs and dark folded ears. Pink collar with a round gold paw-print tag.",
}
STYLE="Stylized 3D animated feature-film look, soft rounded shapes, big expressive eyes, warm sunny lighting, vibrant saturated colors. Not photorealistic. No text, no lettering, no other people."
SET="Setting: the same sunny Houston backyard as @setting, morning: brick ranch house with a covered patio, open green lawn, trampoline on the left, big live oak with a tire swing on the right, sunflower beds, wooden fence. The patio concrete is clean, no chalk drawings."
PARK=" Kamau's green BMX and Anyiel's pink three-wheeled scooter are parked by the fence in the background; Kamau's navy helmet with a gold star rests on the patio bench."
BOX="a large plain brown corrugated cardboard appliance box, about as tall as Kamau's shoulders, top flaps open, no cuts"
UC="the cardboard starship under construction exactly as in @uc: same tall brown box body about as tall as Kamau's shoulders on a flat square cardboard base on the grass, one round window in the upper front and a low hinged square door hatch in the front bottom already cut, rear wide open; NO nose panel yet"
FIN="the finished S.S. Star Explorer cardboard starship exactly as in @ship (front) and @shipback (rear): tall brown corrugated box body about as tall as Kamau's shoulders on a flat square cardboard base on the grass, flat triangular cardboard nose on top with big gold and silver star stickers, one round window in the upper front, low hinged square door hatch at the front bottom, two cardboard-tube boosters, one on each side, each held by two silver duct-tape bands, rear wide open with a paper-plate steering wheel on a small cardboard dashboard and a round blue seat cushion inside"
BP="a sheet of blue butcher paper with a simple crayon rocket drawing: a rectangle body, a triangle top and a circle window"
BENCH="a low wooden workbench holding two cardboard tubes, a flat triangular cardboard panel, a paper plate, silver tape strips and a round blue seat cushion, with a shallow cardboard tray underneath holding a soft orange foam ball"
ROCKET="a red-and-white toy rocket with a blue window and red fins"
S={
1:(['setting'],f"Close-up of {BOX} standing on the patio, sunlight on its flaps, filling most of the frame; no people visible. {SET}"),
2:(['chol','maria','kamau','anyiel','sebastian','setting'],f"Wide shot of the family gathered happily around the patio table under the covered patio. Maria spreads out {BP} on the table; Chol sets a roll of silver duct tape beside {BOX}, which stands on the patio floor beside the table (not on the table); Kamau stands in full view at the near end of the table beside Chol, tall and lanky in his navy hoodie, his head reaching Chol's shoulder, clearly much taller than Anyiel; Anyiel, wearing her pink star helmet, leans in curiously; Sebastian stands by Maria holding {ROCKET}. {SET}{PARK}"),
3:(['maria','setting'],f"Medium shot of Maria standing beside {BOX} on the patio, patting its side with one hand, curious and playful, looking toward the kids, face clearly visible, mouth relaxed. {SET}"),
4:(['chol','setting'],f"Medium shot of Chol on the patio giving a big thumbs-up toward the kids off-screen, happy smile, face clearly visible and toward camera. {SET}"),
5:(['maria','blueprint','setting'],f"Close-up: Maria stands behind the patio table facing the camera and proudly holds up the blue butcher-paper blueprint from @blueprint in front of her chest with both hands, the same crayon rocket drawing (rectangle body, triangle top, circle window) facing the camera; her proud smiling face above it, lavender rolled sleeves and black watch visible. {SET}"),
6:(['maria','kamau'],f"Overhead top-down shot of {BP} lying flat on a wooden patio table; Maria's hand (lavender rolled sleeve, black watch) traces the triangle with a finger and Kamau's hand (navy hoodie sleeve) follows the circle window with his finger. Only hands and sleeves visible."),
7:(['anyiel','setting'],f"Close-up of Anyiel, happy and sparkly-eyed, holding up a sheet of large gold and silver star stickers next to her face, facing the camera. {SET}"),
8:(['ocean','tiko','setting'],f"Medium shot along {BENCH}, set at the edge of the patio by the sunflowers; Ocean and Tiko sit beside the bench watching curiously. {SET}"),
9:(['chol','setting'],f"Medium close-up from the chest up of Chol on the lawn, determined and playful, hands together mid-clap, facing the camera, {BOX} beside him. {SET}"),
10:(['kamau','anyiel','setting'],f"Medium two-shot of Kamau and Anyiel side by side on the lawn pumping their fists in the air, excited, both faces visible. {SET}"),
11:(['maria','setting','ship'],f"Wide shot on the lawn: {UC}, with no boosters yet. Maria steadies the box with both hands, happy. {SET}{PARK}"),
12:(['kamau','uc','setting'],f"Medium shot: Kamau, determined, presses a cardboard tube booster against the right side of {UC} and wraps a strip of silver duct tape around it; a matching tube booster is already taped to the left side. {SET}"),
13:(['kamau','uc','setting'],f"Medium close-up: Kamau looks up toward his dad off-screen, a little worried, face clearly visible; beside him the top of a cardboard tube booster droops away from the side of {UC} where a tape strip has loosened. {SET}"),
14:(['chol','kamau','uc','setting'],f"Medium two-shot: Chol kneels beside Kamau next to {UC}, calm and reassuring, looking at Kamau and talking; Kamau holds a drooping cardboard tube booster against the box. Chol's face clearly visible. {SET}"),
15:(['chol','kamau','uc'],f"Close-up on hands at the side of the upright cardboard starship box from @uc, which stands upright on its base on the grass: a cardboard tube booster stands vertically against the box's side wall; Kamau's hands (navy hoodie sleeves) hold the tube in place while Chol's hands (rolled navy denim sleeves, black watch) press a fresh strip of silver duct tape over it."),
16:(['chol','kamau','uc','setting'],f"Medium two-shot: Kamau and Chol give a cardboard tube booster a gentle wiggle check on {UC} with two boosters taped on; it holds firm; Kamau grins proudly, facing camera. {SET}"),
17:(['anyiel','setting'],f"Medium shot at {BENCH} by the sunflowers: Anyiel, happy and focused, presses big gold and silver star stickers onto the flat triangular cardboard nose panel lying on the bench. {SET}"),
18:(['chol','ship','setting'],f"Medium shot from a slightly low angle: Chol lifts the triangular cardboard nose panel, covered in big gold and silver star stickers, and fits it onto the top of the cardboard starship box, which has a round window, a front hatch and two tube boosters with silver tape bands, as in @ship. Happy. {SET}"),
19:(['maria','ship','shipback','setting'],f"Medium shot of Maria standing beside {FIN}, the ship seen from the FRONT so its closed front face with the round window and the hinged hatch door faces the camera, as in @ship; Maria is pointing toward the round window, curious and encouraging, looking at the camera, face clearly visible. {SET}"),
20:(['anyiel','ship','setting'],f"Close-up of Anyiel beside the front of {FIN}, happy and proud, pointing at its round window, face clearly visible. {SET}"),
21:(['maria','anyiel','ship','shipback','setting'],f"Medium shot at the open rear of {FIN}: Maria helps Anyiel step in through the open rear, holding her hand. {SET}"),
22:(['maria','sebastian','ship','shipback','setting'],f"Medium shot at the front hatch of {FIN}: Maria guides Sebastian onto the round blue seat cushion just inside the open hatch; he sets {ROCKET} beside the cushion. {SET}"),
23:(['anyiel','ship'],f"Close-up from outside the cardboard starship: Anyiel's laughing, delighted face peeks out through the round circle window cut in the brown corrugated cardboard, her pink star helmet visible; the window rim fills the frame edges."),
24:(['sebastian','shipback'],f"Close-up of Sebastian sitting on a round blue seat cushion just inside the open front hatch of the cardboard starship, giggling, gripping a paper-plate steering wheel on a small cardboard dashboard with both hands, facing camera; {ROCKET} lies beside the cushion."),
25:(['chol','ocean','tiko','setting'],f"Medium shot on the lawn: Chol picks up a soft orange foam ball from a shallow cardboard tray, smiling and talking, face clearly visible; Ocean and Tiko perk up beside him, ears up, alert. {SET}"),
26:(['chol','ocean','tiko','ship','setting'],f"Wide shot of the open lawn: Chol makes a gentle underhand toss of a soft orange foam ball across the lawn, away from {FIN}, which stands to one side; Ocean and Tiko crouch ready beside him. {SET}"),
27:(['ocean','tiko','setting'],f"Low tracking shot at dog height: Ocean and Tiko run happily across the green lawn side by side in separate lanes, chasing a soft orange foam ball rolling ahead. {SET}"),
28:(['tiko','setting'],f"Low close-up at ball level on the grass: Tiko reaches a soft orange foam ball first and stops it gently with one front paw. {SET}"),
29:(['ocean','setting'],f"Close-up of Ocean on the grass gently picking up a soft orange foam ball in his mouth, calm and proud. {SET}"),
30:(['anyiel','ship'],f"Close-up from outside the cardboard starship: Anyiel calls out happily through the round circle window cut in the brown corrugated cardboard, mouth open mid-word, her pink star helmet visible, looking toward the lawn."),
31:(['ocean','tiko','setting'],f"Low tracking shot: Ocean trots back across the lawn carrying a soft orange foam ball in his mouth, Tiko trotting alongside. {SET}"),
32:(['kamau','ship','setting'],f"Medium shot: Kamau stands beside the front hatch of {FIN}, happy, pointing at the ground just outside the hatch, face clearly visible. {SET}"),
33:(['ocean','tiko','maria','ship','setting'],f"Medium-wide shot: Ocean slows as he reaches {FIN}, an orange foam ball in his mouth, Tiko keeping pace; Maria waits near the ship smiling. {SET}"),
34:(['ocean','tiko','ship'],f"Low close-up on the grass just outside the open front hatch of the cardboard starship from @ship: Ocean sets a soft orange foam ball down and nudges it with his nose; Tiko sits proudly beside him, tails wagging."),
35:(['anyiel','sebastian','ship'],f"Close-up on the front of the cardboard starship from @ship: Anyiel looks out of the round window above and Sebastian peeks out of the open hatch below, both watching the pups with curious anticipation."),
36:(['ocean','tiko','setting'],f"Low two-shot of Ocean and Tiko on the grass looking up toward the kids, tails wagging, a soft orange foam ball on the grass in front of them. {SET}"),
37:(['ocean','tiko','setting'],f"Medium two-shot: Ocean and Tiko side by side on the grass, both mid-bark with mouths open, happy and proud. {SET}"),
38:(['sebastian','shipback'],f"Close-up of Sebastian on the round blue seat cushion inside the cardboard starship, lifting both hands off the paper-plate steering wheel in happy surprise, facing camera."),
39:(['anyiel','sebastian','maria','chol','ship','shipback','setting'],f"Medium-wide shot of {FIN}: Anyiel cheers through the round window, Sebastian claps at the open hatch, Maria smiles at the open rear, Chol steps toward a soft orange foam ball on the grass. {SET}"),
40:(['chol','maria','kamau','anyiel','sebastian','ship','setting'],f"Medium shot: Chol sets a soft orange foam ball into a shallow cardboard tray beside {FIN}; the family takes their places around the ship, happy. {SET}"),
41:(['maria','ship','shipback','setting'],f"Medium shot of Maria standing at the open rear of {FIN}, happy and proud, looking over the ship and toward the crew, face clearly visible. {SET}"),
42:(['kamau','ship','setting'],f"Medium shot of Kamau standing beside a cardboard-tube booster with silver tape bands on {FIN}, determined, patting the booster, face clearly visible to camera. {SET}"),
43:(['anyiel','ship'],f"Close-up from outside the cardboard starship: Anyiel, laughing, gives a thumbs-up through the round circle window cut in the brown corrugated cardboard, her pink star helmet visible."),
44:(['chol','ship','setting'],f"Medium close-up of Chol beside {FIN}, happy, looking straight into the camera, inviting the viewer, face clearly visible. {SET}"),
45:(['chol','maria','kamau','anyiel','sebastian','ship','shipback','setting'],f"Wide group shot around {FIN}: Chol, Maria and Kamau stand beside the ship, Anyiel looks out of the round window and Sebastian sits at the open hatch; Chol, Maria, Kamau and Anyiel each hold up three fingers to count down, energetic. {SET}{PARK}"),
46:(['chol','maria','kamau','anyiel','sebastian','ship','setting'],f"Wide shot: the family sways together around {FIN} as if engines are starting, laughing; Chol makes a rocket-rumble face; the box stays firmly planted on its base. {SET}"),
47:(['sebastian','shipback'],f"Close-up of Sebastian giggling and bouncing on the round blue seat cushion inside the cardboard starship, hands up, paper-plate steering wheel in front of him, facing camera."),
48:(['chol','maria','kamau','anyiel','sebastian','ship','setting'],f"Medium-wide group shot beside the boosters of {FIN}: Kamau high-fives Chol while Maria, Anyiel and Sebastian cheer, all laughing. {SET}"),
49:(['chol','maria','kamau','anyiel','sebastian','ocean','tiko','ship','setting'],f"Wide end frame: the whole family and both pups smiling around {FIN} on the lawn, warm late-morning light. {SET}{PARK}"),
}
refs=json.load(open('remake/refs.json'))
REF={'uc':'uc','blueprint':'blueprint','chol':'chol','maria':'maria','kamau':'kamau','anyiel':'anyiel','sebastian':'sebastian','ocean':'ocean','tiko':'tiko','setting':'setting','ship':'starship_front','shipback':'starship_rear'}
LIP={3,4,7,9,12,13,14,16,19,20,23,24,25,30,32,41,42,43,44,47}
SIZE=" Scale: Kamau is the tallest child, a lanky 10-year-old almost as tall as Maria; Anyiel is a small 4-year-old; Sebastian is the only toddler. Exactly one of each family member, nobody else."
out={}
for n,(tags,act) in S.items():
    if n in LIP: act="Waist-up framing, the speaking character's face large, clear and well lit, turned three-quarters toward camera, mouth gently closed. "+act
    if sum(t in ('kamau','anyiel','sebastian') for t in tags)>=2: act=act+SIZE
    chars=[t for t in tags if t in D]
    p=act+" Characters (must match their sheets exactly): "+" ".join(D[c] for c in chars)+" "+STYLE if chars else act+" "+STYLE
    pass
    out[n]={'size':'2K' if n in LIP else '1K','prompt':p,'refs':[{'tag':t,'url':refs[REF[t]]} for t in tags]}
json.dump(out,open('kf2_prompts.json','w'),indent=0)
print(max(len(v['prompt']) for v in out.values()), len(out))
