import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]  # the Backyard_Orbiters folder
DATA=ROOT/'13_Pipeline/data'
D={
'chol':"@chol Chol (Dad): tall, slim-fit Black dad in his 30s. Deep brown skin, short tight black curls, neat trimmed beard. Navy denim overshirt with sleeves rolled up, over an ivory T-shirt with a small gold star. Cuffed olive-khaki chinos, navy canvas sneakers with white soles, black watch.",
'maria':"@maria Maria (Mom): petite, curvy Mexican mom in her 30s, about 5 ft tall. Warm tan skin, brown eyes, long wavy brown hair with caramel highlights, gold hoop earrings. Forest-green short-sleeve crew-neck T-shirt, black ankle-length leggings, white sneakers, black watch.",
'kamau':"@kamau Kamau (10): tall, slim boy. Warm brown skin, short tight dark-brown curls. Navy zip hoodie with cream hood lining and a small gold star on the chest. White T-shirt with a blue-and-orange ringed-planet graphic. Khaki cargo SHORTS (never long pants). White crew socks with blue stripes, navy-and-gold high-tops. No helmet.",
'anyiel':"@anyiel Anyiel (4): warm brown skin, two big puffs of dark-brown curls below her helmet. Pink vented bike helmet with yellow and lavender stars. Pink ruffle-sleeve bodice with a gold crown (no tiara). Layered pink, lavender and blue tutu with tiny gold stars. Pink sneakers.",
'sebastian':"@sebastian Sebastian (2): chubby toddler with warm brown skin, round cheeks and full, round curly dark-brown hair. Always barefoot. Royal-blue T-shirt with an orange-and-white rocket. Blue shorts with a planet-and-star print.",
'ocean':"@ocean Ocean: male. Stocky, fluffy gray schnauzer-like pup with a fuller silver-white beard and eyebrows and dark folded ears. Navy collar with a round gold paw-print tag. Clearly bigger than Tiko.",
'tiko':"@tiko Tiko: female. Smaller, leaner, lighter silver-gray pup with a shaggy muzzle and legs and dark folded ears. Pink collar with a round gold paw-print tag.",
}
STYLE="Stylized 3D animated feature-film look, soft rounded shapes, big expressive eyes, warm sunny lighting, vibrant saturated colors. Not photorealistic. No text, no lettering, no other people."
SET="Setting: the same sunny Houston backyard and obstacle course as @course, morning: brick ranch house with a covered patio, open green lawn, trampoline on the left, big live oak with a tire swing on the right, sunflower beds, wooden fence; exactly three bright orange cones in a staggered zigzag across the lawn and one solid blue hula hoop beyond them."
PARK=" Kamau's green BMX and Anyiel's pink three-wheeled scooter are parked by the fence in the background."
SW="a small round silver stopwatch hanging from a red wrist strap on her wrist"
ROCKET="a red-and-white toy rocket with a blue window and red fins"
BALL="a soft orange foam ball"
MAT="a small blue-and-yellow checkered picnic mat on the grass beside the course"
STAR="a large gold-paper star sticker"
LIP_PRE="Waist-up framing, the speaking character's face large, clear and well lit, turned three-quarters toward camera, mouth gently closed. "
SIZE=" Scale: Kamau is the tallest child, a lanky 10-year-old almost as tall as Maria; Anyiel is a small 4-year-old; Sebastian is the only toddler. Exactly one of each family member, nobody else."
# n: (dur, scene, camera, action, dialogue, music/sfx, tags, prompt, lip)
L=[
(4,1,'Wide, slow push-in','Chol sets the last of three orange cones; reveal the flat blue hoop beyond. Golden comet graphic traces the route. TEXT 0:02–0:06 "Comet Trail Obstacle Course"','—','Playful training theme starts; soft cone THUNK; comet WHOOSH',
 ['chol','course'],f"Wide shot of the lawn obstacle course: Chol bends to set the third bright orange cone into the staggered zigzag, the large blue hula hoop lying flat on the grass beyond the cones. {SET}{PARK}",0),
(4,1,'Wide group shot','The family gathers at the start of the course; Maria wears the stopwatch on its wrist strap; Sebastian holds his toy rocket; Ocean and Tiko wait beside the bench with the ball tray','—','Music builds; light footsteps',
 ['chol','maria','kamau','anyiel','sebastian','ocean','tiko','course'],f"Wide shot of the whole family gathered happily at the start of the obstacle course on the lawn, facing the cones: Chol, Maria with {SW}, Kamau, Anyiel in her pink star helmet, and Sebastian holding {ROCKET}. Ocean and Tiko wait beside the low wooden patio bench, where {BALL} rests in a shallow cardboard tray. {SET}{PARK}",0),
(3,1,'Medium close-up on Chol','Chol welcomes the crew, arms open (Happy, proud)','CHOL: Welcome to the Comet Trail, Orbiters!','Music ducks under dialogue',
 ['chol','course'],f"Medium shot of Chol standing at the start of the obstacle course with one arm open toward the orange cones behind him, warm proud grin. {SET}",1),
(4,1,'Medium close-up on Maria','Maria encourages the kids, stopwatch on her wrist (Happy, encouraging)','MARIA: Take turns, try your best, and cheer for your crew!','Warm ukulele strum',
 ['maria','course'],f"Medium shot of Maria on the lawn beside the obstacle course, warm encouraging smile, one hand raised in a friendly cheer, {SW}. {SET}",1),
(3,1,'Medium shot at the patio bench','Sebastian hands Maria his toy rocket; she sets it on the bench (Giggling)','—','Soft toy CLACK on wood',
 ['maria','sebastian','course'],f"Medium shot at the low wooden patio bench beside the lawn: Sebastian, giggling, holds up {ROCKET} to Maria; Maria, with {SW}, takes it to set it on the bench beside a shallow cardboard tray holding {BALL}, a smartphone in a navy case and a small stack of gold-paper star stickers. {SET}",0),
(4,1,'Medium shot on Chol by the cones','Chol points along the path around the cones (Playful)','CHOL: Zigzag around our pretend asteroids. Hop in, then step out!','Woodblock taps',
 ['chol','course'],f"Medium shot of Chol standing beside the first orange cone, pointing playfully along the zigzag path toward the flat blue hoop, face clearly visible. {SET}",1),
(3,1,'Medium-wide side angle','Chol demonstrates a small two-foot hop into the flat hoop and a step out; Kamau and Anyiel watch','—','Soft HOP thud; kids giggle',
 ['chol','kamau','anyiel','course'],f"Medium-wide side shot: Chol makes a small playful two-foot hop into the large blue hula hoop lying flat on the grass, both feet landing inside the hoop; Kamau and Anyiel watch from beside the course, grinning. {SET}",0),
(2,1,'Medium close-up on Maria','Maria calls the start, stopwatch raised (Excited)','MARIA: On your marks, cadets!','Rising synth beep',
 ['maria','course'],f"Medium shot of Maria at the start of the course holding up her wrist with {SW}, excited playful grin, looking at the kids off-screen. {SET}",1),
(2,1,'Medium two-shot of kids','Kamau and Anyiel pump fists (Determined → Laughing)','KAMAU & ANYIEL: Ready!','Mini brass STING',
 ['kamau','anyiel','course'],f"Medium two-shot of Kamau and Anyiel side by side at the start of the obstacle course pumping their fists in the air together, excited, both faces visible. {SET}",0),
(2,1,'Insert close-up','Maria starts the stopwatch at 0:28; Kamau steps to the first cone','—','Stopwatch START click; ticking pulse begins',
 ['maria'],f"Insert close-up of Maria's thumb pressing the button of {SW}, her forest-green short sleeve and black watch visible, sunny green lawn softly blurred behind.",0),
(4,2,'Low tracking shot','Kamau weaves around the three cones (Determined)','—','Training music kicks in (~115 BPM); quick footsteps; whoosh per cone',
 ['kamau','course'],f"Low tracking shot of Kamau weaving around the bright orange cones of the zigzag course, leaning into a turn, determined smile. {SET}",0),
(3,2,'Low medium shot','Kamau hops into the flat hoop, steps out; Chol cheers from the side','—','HOP thud; Chol whoops',
 ['kamau','chol','course'],f"Low medium shot: Kamau lands a small two-foot hop inside the large blue hula hoop lying flat on the grass; Chol cheers from the side of the course with both arms raised. {SET}",0),
(3,2,'Medium close-up on Kamau','Kamau steps clear of the landing area, proud (Happy)','KAMAU: Zig, zag... mission complete!','Success DING',
 ['kamau','course'],f"Medium shot of Kamau standing just past the blue hoop, proud relaxed grin, giving a small salute. {SET}",1),
(4,2,'Medium tracking shot','Anyiel follows the zigzag at her own pace (Focused, happy)','—','Lighter, bouncier music; small quick footsteps',
 ['anyiel','course'],f"Medium tracking shot of Anyiel carefully walking-running around an orange cone of the zigzag course at her own small pace, focused happy face. {SET}",0),
(2,2,'Medium shot','Anyiel pauses outside the hoop and looks toward her brother (Unsure)','—','Music softens; held note',
 ['anyiel','course'],f"Medium shot of Anyiel standing just outside the large blue hula hoop lying flat on the grass, pausing a little unsure, looking up toward her big brother off-screen. {SET}",0),
(3,2,'Medium close-up on Kamau','Kamau crouches a little and encourages her (Warm)','KAMAU: A little hop. I\'ll cheer!','Gentle clap',
 ['kamau','course'],f"Medium shot of Kamau beside the course, crouching slightly with his hands on his knees, warm encouraging smile toward his little sister off-screen. {SET}",1),
(3,2,'Low medium shot','Anyiel hops into the hoop and strikes her superhero pose (Proud)','—','HOP thud; sparkle TWINKLE',
 ['anyiel','course'],f"Low medium shot: Anyiel stands inside the large blue hula hoop lying flat on the grass in a proud superhero pose, fists on hips, chin up, beaming. {SET}",0),
(4,2,'Medium close-up, Maria to camera','Maria asks the viewer, then holds a 2-second response beat (Curious)','MARIA: Is Anyiel in or out? [2-sec beat]','Music thins to a soft pad for the response beat',
 ['maria','course'],f"Medium shot of Maria beside the course looking straight into the camera with a curious, encouraging smile, one hand gesturing toward the hoop. {SET}",1),
(2,2,'Medium shot on Anyiel in the hoop','Anyiel points down at her feet inside the hoop. TEXT "IN"','ANYIEL: In!','Bright chime DING',
 ['anyiel','course'],f"Medium shot of Anyiel standing inside the blue hula hoop lying flat on the grass, pointing down at her pink sneakers inside the hoop, delighted face toward camera. {SET}",1),
(3,2,'Medium shot','Anyiel steps over the rim and raises both arms. TEXT "OUT"','ANYIEL: And out! Crater conquered!','Second chime; mini fanfare',
 ['anyiel','course'],f"Medium shot of Anyiel just outside the blue hula hoop on the grass, both arms raised high in triumph, laughing toward camera. {SET}",1),
(4,2,'Medium-wide shot','Maria holds Sebastian\'s hand on a shorter path; his foot brushes one cone and tips it over','—','Toddler pitter-patter; soft plastic TOCK as the cone tips',
 ['maria','sebastian','course'],f"Medium-wide shot: Maria, with {SW}, holds barefoot Sebastian's hand as he toddles between the orange cones; his foot gently brushes one cone and it tips over onto the grass. {SET}",0),
(2,2,'Close-up on Sebastian','Sebastian pauses and giggles at the tipped cone','SEBASTIAN: Uh-oh!','Cartoon slide-whistle down, playful',
 ['sebastian','course'],f"Close-up of Sebastian standing barefoot on the grass beside a tipped-over orange cone, giggling with wide eyes, hands on his round cheeks. {SET}",1),
(3,2,'Medium close-up on Kamau','LESSON BEAT. Kamau crouches beside the cone and sets it back in its spot (Kind, calm)','KAMAU: We can try again.','Music drops to warm solo ukulele; cone set-down TOCK',
 ['kamau','course'],f"Medium shot of Kamau crouching on the grass beside an orange cone he has just set back upright, kind calm smile toward his little brother off-screen. {SET}",1),
(2,2,'Medium close-up on Maria','Maria kneels beside Sebastian, holding his hand (Reassuring)','MARIA: I\'m right here.','Soft pad',
 ['maria','sebastian','course'],f"Medium shot of Maria kneeling on the grass beside Sebastian, holding his little hand, reassuring warm smile, {SW}. {SET}",1),
(4,2,'Medium shot','PEAK EMOTION. With Maria\'s hand, Sebastian steps into and out of the hoop; Kamau and Anyiel cheer','—','Music swells back; siblings cheer; tiny step thuds',
 ['maria','sebastian','kamau','anyiel','course'],f"Medium shot: holding Maria's hand, barefoot Sebastian takes a proud little step into the large blue hula hoop lying flat on the grass, beaming; Kamau and Anyiel cheer with raised arms just outside the course. {SET}",0),
(2,2,'Close-up on Sebastian','Sebastian beams and bounces (Giggling)','SEBASTIAN: Go, go!','Giggle; sparkle',
 ['sebastian','course'],f"Close-up of Sebastian bouncing happily on the grass just outside the blue hoop, beaming, both fists up. {SET}",1),
(3,3,'Medium shot by the picnic mat','Maria settles Sebastian on the picnic mat and returns his rocket; Anyiel sits beside him','—','Music shifts to playful pizzicato; soft mat PAT',
 ['maria','sebastian','anyiel','course'],f"Medium shot: Maria settles Sebastian on {MAT} and hands him back {ROCKET}; Anyiel sits cross-legged beside him on the mat, smiling. {SET}",0),
(3,3,'Medium shot','Maria takes the ball from its tray and hands it to Kamau; stopwatch hangs from her wrist','—','Ball SQUISH; tags JINGLE as the pups perk up',
 ['maria','kamau','course'],f"Medium shot beside the patio bench: Maria hands {BALL} to Kamau, {SW}; the empty shallow cardboard tray sits on the bench behind them. {SET}",0),
(3,3,'Medium-wide shot','Chol lifts the blue hoop, turns it upright and kneels, holding it with its lower edge on the grass — the "comet gate"','—','Hoop WHOOSH; comet shimmer',
 ['chol','course'],f"Medium-wide shot: Chol kneels on the open lawn holding the large blue hula hoop upright with both hands, its lower edge touching the grass, making a gate; the three orange cones stand off to one side. {SET}",0),
(3,3,'Medium close-up on Kamau','Kamau holds up the ball for the pups (Excited)','KAMAU: Ready, space pups? Through the comet gate!','Drum fill; tags JINGLE',
 ['kamau','course'],f"Medium shot of Kamau standing on the lawn holding up {BALL}, excited grin, looking down toward the pups off-screen. {SET}",1),
(2,3,'Low shot at dog height','Tiko crouches eagerly; Ocean waits one pace behind','—','Tail THUMPS; eager whimper',
 ['ocean','tiko','course'],f"Low shot at dog height on the lawn: Tiko crouches eagerly, ready to spring, with Ocean waiting calmly one pace behind her, both looking toward the upright blue hoop. {SET}",0),
(3,3,'Medium-wide shot','PEAK ACTION. Kamau makes one gentle underhand toss through the center of the upright hoop','KAMAU: Go, Tiko! Go, Ocean!','Toss WHOOSH; foam BOING on landing; music hits',
 ['kamau','chol','course'],f"Medium-wide side shot: Kamau makes a gentle underhand toss and {BALL} flies through the center of the upright blue hula hoop that Chol holds kneeling, toward clear grass beyond. {SET}",0),
(2,3,'Low tracking shot','Tiko bounds through the low opening of the hoop first','—','Paw patters; WHOOSH',
 ['tiko','chol','course'],f"Low tracking shot: Tiko bounds through the upright blue hula hoop held by Chol, ears flying, mid-leap. {SET}",0),
(2,3,'Low tracking shot','Ocean follows through once Tiko is clear','—','Heavier paw patters; WHOOSH',
 ['ocean','chol','course'],f"Low tracking shot: Ocean trots through the upright blue hula hoop held by Chol, beard fluffing, Tiko already clear ahead. {SET}",0),
(3,3,'Low close-up','Tiko picks up the ball; Ocean trots alongside; Chol lowers the hoop flat behind them','—','Foam SQUISH; discovery DING',
 ['tiko','ocean','course'],f"Low close-up on the grass: Tiko picks up {BALL} in her mouth, proud; Ocean trots alongside her; in the background the blue hoop lies flat on the grass again. {SET}",0),
(2,3,'Medium close-up on Kamau','Kamau beckons the pups toward Maria (Happy)','KAMAU: This way, pups!','Woodblock accent',
 ['kamau','course'],f"Medium shot of Kamau on the lawn clapping his hands and beckoning toward the pups off-screen, happy grin. {SET}",1),
(3,3,'Low tracking shot','Tiko carries the ball back outside the cones with Ocean beside her, toward Maria at the picnic mat','—','Trotting patters; chase cue resolves',
 ['tiko','ocean','maria','course'],f"Low tracking shot: Tiko trots across the open grass outside the orange cones carrying {BALL} in her mouth, Ocean beside her; ahead, Maria stands beside {MAT}, beckoning. {SET}",0),
(3,4,'Low close-up','1:45 — Tiko sets the ball on the grass at Maria\'s white sneakers; Ocean sits beside her; tails wag','—','Soft foam BOOP; tail THUMPS',
 ['tiko','ocean','maria','course'],f"Low close-up on the grass: Tiko sets {BALL} down beside Maria's white sneakers; Ocean sits beside Tiko; both tails wag; the blue hoop lies flat in the background. {SET}",0),
(2,4,'Medium shot','1:48 — Maria raises the stopwatch slightly; Anyiel leans forward; Sebastian holds his rocket on the mat','—','Music thins; light tick-tock',
 ['maria','anyiel','sebastian','course'],f"Medium shot: Maria stands beside {MAT} lifting her wrist with {SW} slightly, smiling down; Anyiel leans forward with a big smile and Sebastian sits holding {ROCKET} on the mat. {SET}",0),
(2,4,'Low two-shot of pups','Both pups look up and tilt their heads together','—','Held note; anticipation',
 ['ocean','tiko','course'],f"Low two-shot of Ocean and Tiko sitting side by side on the grass, both looking up and tilting their heads together, the orange foam ball on the grass in front of them. {SET}",0),
(3,4,'Medium two-shot, slight push-in','1:52 — Ocean and Tiko bark once, perfectly together (Happy, proud)','OCEAN & TIKO: Woof!','MUSIC DIPS fully; one clear synchronized bark',
 ['ocean','tiko','course'],f"Medium two-shot of Ocean and Tiko barking together at the same moment, mouths open, happy and proud, the orange foam ball on the grass in front of them. {SET}",0),
(2,4,'Insert close-up','1:56 — Maria clicks the stopwatch','—','Soft stopwatch CLICK at 1:56; music returns',
 ['maria'],f"Insert close-up of Maria's thumb pressing the button of {SW} to stop it, her forest-green short sleeve visible, sunny lawn softly blurred behind.",0),
(2,4,'Medium-wide shot','The children cheer; Sebastian waves his toy rocket','—','Victory jingle; claps; giggles',
 ['kamau','anyiel','sebastian','course'],f"Medium-wide shot on the lawn by {MAT}: Kamau and Anyiel cheer with raised arms while Sebastian waves {ROCKET} in the air, laughing. {SET}",0),
(3,4,'Medium close-up on Maria','Maria beams with pride (Happy)','MARIA: Training complete. Great teamwork!','Warm theme returns',
 ['maria','course'],f"Medium shot of Maria beaming with pride, holding up {SW}. {SET}",1),
(3,5,'Medium shot at the patio edge','Maria returns the ball to its tray and sets the stopwatch on the bench; Chol picks up his phone','—','Ball plop; soft wood tap',
 ['maria','chol','course'],f"Medium shot at the low wooden patio bench: Maria places {BALL} back into its shallow cardboard tray and sets the silver stopwatch down beside it, picking up a small stack of gold-paper star stickers; Chol picks up his smartphone in a navy case from the bench. {SET}",0),
(4,5,'Medium shot','Maria presses big gold star stickers onto Kamau\'s hoodie, Anyiel\'s bodice and Sebastian\'s shirt','MARIA (V.O.): For trying, helping, and cheering each other on!','Sticker PAT ×3; sparkle twinkles',
 ['maria','kamau','anyiel','sebastian','course'],f"Medium shot on the lawn: Maria kneels and presses {STAR} onto Sebastian's blue T-shirt; Kamau and Anyiel stand beside him already wearing {STAR} each on the chest, grinning proudly. {SET}",0),
(2,5,'Low medium shot','Maria sets two folded gold-star award cards on the mat in front of Ocean and Tiko; collars and tags visible','—','Soft card taps; tags jingle',
 ['ocean','tiko','course'],f"Low medium shot: Ocean and Tiko sit proudly on {MAT}, each with a small folded gold-star award card standing on the mat in front of them; their navy and pink collars with round gold paw-print tags clearly visible. {SET}",0),
(2,5,'Medium close-up on Kamau','Kamau proud, star sticker on his hoodie','KAMAU: Our whole crew did it!','Brass accent',
 ['kamau','course'],f"Medium shot of Kamau proudly showing {STAR} on his navy hoodie, big happy grin. {SET}",1),
(2,5,'Close-up on Anyiel','Anyiel points to the pups (Laughing)','ANYIEL: Even our space pups!','Giggle; sparkle',
 ['anyiel','course'],f"Close-up of Anyiel with {STAR} on her pink bodice, laughing and pointing toward the pups off-screen. {SET}",1),
(4,5,'Medium close-up on Maria','Maria proclaims them all Junior Orbiters (Proud, joyful)','MARIA: Official Junior Orbiters, every single one of you!','Warm theme swells',
 ['maria','course'],f"Medium shot of Maria with arms spread wide in a proud, joyful announcement, warm smile. {SET}",1),
(3,5,'Medium shot on Chol','Chol holds up his phone to frame the family (Playful)','CHOL: Show me your star smiles!','Light shutter-ready beep',
 ['chol','course'],f"Medium shot of Chol holding up his smartphone in a navy case to take a photo, his face clearly visible beside the phone, playful grin. {SET}",1),
(2,5,'Wide group shot (photo)','Maria, the kids and both pups pose with star stickers and award cards','—','Soft camera CLICK; tiny flash shimmer',
 ['maria','kamau','anyiel','sebastian','ocean','tiko','course'],f"Wide group shot on the lawn: Maria, Kamau, Anyiel and Sebastian pose together smiling at the camera, the three children each wearing {STAR}, Sebastian holding {ROCKET}; Ocean and Tiko sit in front on {MAT} with small folded gold-star award cards. {SET}",0),
(2,5,'Close-up on Sebastian','Sebastian lifts his toy rocket high (Giggling)','SEBASTIAN: Zoom-zoom!','Rocket WHOOSH; giggle',
 ['sebastian','course'],f"Close-up of Sebastian lifting {ROCKET} high above his head, giggling, {STAR} on his blue T-shirt. {SET}",1),
(3,5,'Medium-wide group shot','Chol lowers his phone and joins; the family cheers the chant together','CHOL, MARIA, KAMAU & ANYIEL: Backyard Orbiters, blast off!','Big brass HIT on "blast off"',
 ['chol','maria','kamau','anyiel','sebastian','ocean','tiko','course'],f"Medium-wide group shot: Chol, phone lowered, steps in beside Maria and the children and they all throw their arms up in a joyful cheer; Ocean and Tiko bounce at their feet. {SET}",0),
(3,5,'Wide end frame, slow pull-back, fade out','The whole family and pups smiling with the comet trail course behind; logo added in edit','—','Theme resolves on a warm button. Official BACKYARD ORBITERS logo; fade out at 2:30',
 ['chol','maria','kamau','anyiel','sebastian','ocean','tiko','course'],f"Wide end frame on the lawn: the whole family and both pups smile and wave at the camera, the three children wearing {STAR}, Sebastian holding {ROCKET}; behind them the three orange cones and the flat blue hoop of the comet trail course. {SET}{PARK}",0),
]
refs=json.load(open(DATA/'refmap.json'))
COURSE=refs['course']
t=0; out={}; sl=[]
def tc(x): return '%d:%02d'%(x//60,x%60)
for _i in (2,14,27,45,46): L[_i-1]=(L[_i-1][0]-1,)+L[_i-1][1:]
assert sum(x[0] for x in L)==150, sum(x[0] for x in L)
for i,(d,sc,cam,act,dlg,sfx,tags,p,lip) in enumerate(L,1):
    if lip: p=LIP_PRE+p
    if sum(x in ('kamau','anyiel','sebastian') for x in tags)>=2: p+=SIZE
    chars=[x for x in tags if x in D]
    p=p+(" Characters (must match their sheets exactly): "+" ".join(D[c] for c in chars) if chars else "")+" "+STYLE
    R=[({'tag':x,'taskId':COURSE} if x=='course' else {'tag':x,'url':refs[x]}) for x in tags]
    out[i]={'size':'2K' if lip else '1K','prompt':p,'refs':R,'lip':lip}
    sl.append({'shot':i,'tc':f'{tc(t)}–{tc(t+d)}','scene':sc,'camera':cam,'action':act,'dialogue':dlg,'sfx':sfx,'lip':bool(lip)})
    t+=d
json.dump(out,open(DATA/'kf3_prompts.json','w'),indent=0)
json.dump(sl,open(ROOT/'06_Video_Production/Ep03_Comet_Trail_Obstacle_Course/shotlist.json','w'),indent=1)
print(len(L),'shots; lip',sum(x[8] for x in L),'; longest prompt',max(len(v['prompt']) for v in out.values()))
for s in sl: print(s['shot'],s['tc'],s['dialogue'][:50])
