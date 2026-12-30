<!--toon-->
# Engine TOON: drawn people in a real 3D old town

<!--pc-->Used by the clone-short skill, steps 4 and 5. `"look": "stick"` in story.json = the stickman look: read STICK.md first, then "Build" and "Tools" here.<!--/pc-->
People with big round white heads, half closed eyes and a dark blue outline stand in a softly lit 3D town: one ordinary thing is illegal there, and a narrator tells it to the viewer as "you".

**Story**: crime (first 5 s, "you" do the ordinary thing, a cop shouts) - law in one short line with a strange exact number - 3 or 4 funny pictures of how shop, school and television live with it - you find a thing that proves a secret - why the law exists: pain, not evil - you do it on purpose in front of everybody - one joins, then ten, then the whole town - question to the viewer. Not umbrellas, not keeping a secret (already used).

**The look is built in**: everybody has a white round head, white hands and tired half closed eyes, the light is soft, the background is blurred by itself. Do not try to change that. You choose hair, clothes and colours: every person one strong clean colour (yellow, red, green, orange, purple, blue), hair in another colour, so that they are easy to tell apart. The calm face is the joke of this style: people stay calm while strange things happen, and open their eyes wide only for the big moments (shock, scared, wonder).
**In 9:16** (tall picture): `town.palette` "rose", `time: "dusk"` outside for the crime and the secret, day for the strange life; first picture: hero medium or full size; people 0.8 to 0.9 apart; use close, medium, full and `thing`; at least one place seen from the side or an alley. The hero is never bald in a blue hoodie.
<!--/toon-->

<!--pc-->
## Build
1. `python S/short.py setup`
2. write `story.json`: one entry per script line, same order as the voice.
3. `python S/short.py timing`, read the table. A line marked `<-- check` or with a strange length was matched to the wrong pause: set its true start in the voice file with `"line_start": {"7": 21.4}` and run it again.
4. write `scenes.js`. **Read all of `example/scenes.js` first** (it is 16:9, copy how it is written, not its story). For more than 25 lines write `scenes_1.js`, `scenes_2.js` ... (`cast` and `art` in the first one). Everything you need is listed below: do not read the engine files.
5. `python S/short.py stills`. **Open and look at every `work/sheet_*.jpg`**, read the list of problems, fix, repeat until the checklist passes (normally 2-4 rounds). `--shot 4,7` shows single shots in 8 pictures.
6. `python S/short.py render --budget 90` (seconds) and the same command again until it says ALL READY. It goes on where it stopped; a 1-minute film takes about 3 to 6 minutes without a graphics card, a longer one needs several rounds, just go on, do not ask the user. After a fix only the changed shots are drawn again.
7. `python S/short.py finish`, take 8 frames from the MP4 with ffmpeg, look at them, give the user the MP4.

```json
{"title": "In This Town, It's Illegal to Open an Umbrella", "out": "umbrella.mp4", "size": "16:9", "height": 720, "voice": "voice.mp3",
 "town": {"palette": "blue", "landmark": "fountain", "shops": ["BAKERY", "BOOKS", "SHOES", "CAFE"]},
 "sign": {"icon": "umbrella", "text": "NO|UMBRELLAS"},
 "music": {"1": "tense", "5": "funny", "9": "mystery", "11": "sad", "14": "rise", "17": "warm"},
 "pause": {"3": 0.3, "20": 0.7},
 "lines": ["nar: It starts to rain. So you open your umbrella.", "cop: Freeze! Drop the umbrella!"]}
```
- `lines`: `speaker: text`. The speaker is the name used in the scenes: then the lips move by themselves. `nar` = narrator.
- `voice`: one file, a list of files in order, or one per speaker: `{"nar": "narrator.mp3", "cop,mayor": "men.mp3"}`.
- `size` 16:9 or 9:16. `height` 720 (chat) or 1080 (own computer). The 720 film stays under 28 MB by itself.
- `town.palette` warm rose mint blue sand white. `town.landmark` clock fountain statue church; `"clock": [11, 59]` inside `town` sets the time on the tower clock. `sign` = the forbidden thing on the round signs: a thing from the list or your own `art`.
- `music` from this line on: tense funny mystery sad calm rise warm silence. `pause` = extra silence before a line. Silence in the voice file longer than 0.32 s between two lines is cut by itself (`"max_pause": 0.8` keeps more).
- Captions: only without a voice. With a voice write `"captions": true`. Other look: `"caption_style": {"size": 100, "y": 0.78, "color": "#fff", "letters": 14, "upper": true}` (y = height in the picture, 0 top to 1 bottom).
<!--/pc-->
<!--web
## film(...), in this guide also called story.json
```js
film({"title": "In This Town, It's Illegal to Open an Umbrella",
 "town": {"palette": "rose", "landmark": "fountain", "shops": ["BAKERY", "BOOKS", "SHOES", "CAFE"]},
 "sign": {"icon": "umbrella", "text": "NO|UMBRELLAS"},
 "music": {"1": "tense", "4": "funny", "7": "mystery", "9": "sad", "11": "rise", "13": "warm"}, "pause": {"3": 0.3},
 "lines": ["nar: It starts to rain. So you open your umbrella.", "cop: Freeze! Drop the umbrella!"]});
```
- `lines`: `speaker: text`. The speaker is the name used in the scenes: then the lips move by themselves. `nar` = narrator.
- `town.palette` warm rose mint blue sand white. `town.landmark` clock fountain statue church. `sign` = the forbidden thing on the round signs: a thing from the list or your own `art`. A story without a forbidden thing needs no `sign`.
- `music` from this line on: tense funny mystery sad calm rise warm silence. `pause` = extra silence before a line.
- Captions, voice and size: the kit does them by itself.
web-->

**`"picture": {"contrast": 1.3, "shadow": 1.4, "outline": 1.3, "colour": 1.1}`** in story.json, only if the user says how the picture must look. 1 = normal, 0.6 = soft, 1.6 = very strong. shadow = how dark it gets where no light falls. "High contrast, deep shadows, clear outline" = 1.4, 1.5, 1.4. It counts for the whole film.

## Tools
Metres. x = right, z = towards the camera, (0,0) = middle of the place. A grown-up is 1.73 high, a kid 1.3. People stand 0.9-1.3 apart.
```js
cast("sam", "boy", { topCol: "#f2b233", hairCol: "#6d3a24" });
shot(3, "umbrella", { place: "square", time: "dusk", people: [p("sam", 0, 3, "stand", "worried", { to: "cam" }), crowd(6)], cam: look("sam", "close"), fx: "rain", sfx: ["impact", 0, 0.6] });
shot(4, { people: (t, d) => [p("sam", move(t, 0, d, -3, 0), 3, t > at("jail") ? "gasp" : "stand", "shock")], cam: look("sam", "full") });
```
- **shot(line, "word", {...})** starts when this word is spoken and lasts until the next shot. Without a word = start of the line. Keep the order of the voice. The first shot is line 1. For a second shot in the same line take a later word.
  `place` and `time` stay the same until you write a new `place`. A new place starts in its usual time, so write `time` again for dusk or night.
- **cast(name, ready person, changes)**. Ready (also without cast): man woman boy girl cop mayor granny grandpa teacher doctor baker judge reporter worker robber punk artist dad. One name = one person: never use the same ready person for two roles.
  Changes: hairCol topCol trim pants sleeveCol shoes (colours), hair none short bob bun pony curly beanie tophat police long spiky, hat beret cap chef crown party hood + hatCol, top varsity coat uniform cardigan dress robe plain, stripes: "#..", extra glasses (+ `frame` colour, `glasses: "round"`) or mustache + extraCol, freckles: 1, ears: 1, beard: "#..", kid: 1.
- **p(who, x, z, pose, face, {...})**. In a shot with movement `people` is a function `(t, d) =>` (t = second in the shot, d = its length).
  Poses: stand hips hide pockets shock mouth mouth2 wave wave2 point pointup pointme pointdown cheer handsup think cross hold show one give carry read write type shush whisper listen salute phone mic megaphone drink umbrella clap pray cry facepalm shrug love gasp knock push hug grab sneak run dance shiver, sit sitthink sitwrite sitread sithold sitsad.
  Faces: calm happy laugh grin smug sad cry tear shock scared worried angry furious suspect sleepy sleep tired love proud serious wonder.
  Options: `to` = where they look: "cam" "left" "right" "away" (back to us) or a name. Without `to` they look at the nearest person. `hold: "gift"` thing in the hand, `ho: {col}` its options, `hs` its size (usual 0.4-0.9); best poses for it: hold one show give carry read phone mic megaphone drink. A balloon or kite in the hand flies on its string by itself, also `crowd(8, { o: { hold: "balloon" } })`. `rise: 3` = floats up 3 metres in this shot (with cam full or wide).
  `over: "umbrella"` + `oo: {col}` open above the head. `y` = height above the ground, `s` = size, `lie: 1` lying, `mute: 1` no lips. Walking, turning, blinking, breathing and lips happen by themselves: only change x and z.
- **A change on a word, without code**: `pose: ["stand", "door", "gasp"]` = at the spoken word "door" the pose changes from stand to gasp. The same for the face `["calm", "door", "shock"]` and for `to: ["cam", "door", "max"]`. The word in the middle must be spoken in THIS shot. `go: [1.2, 2]` = walks there during the shot, `go: [1.2, 2, "leaves"]` starts at a word, `go: [1.2, 2, "leaves", "home"]` also arrives at one. With pose "run" the person runs. The next shot starts where the person has arrived.
- **crowd(n, {x: [-3.4, 3.4], z: [-3.4, -1], pose, face, to, who: [...], seed})** other people behind; pose and face may be lists; `who: "kids"` = only children. Put the heroes at z 2 to 3.
- **cam: look(who, size, {...})** who = name, list of names or a point `[[x, z]]`. Size eyes close medium full wide huge. Options: move in out left right up down still fast (quick zoom) shake, `amount` 2 = stronger, `side` -0.9..0.9 = from the side, `up` higher, `over: "max"` = over the shoulder of max.
  **Zoom without a cut**: `cam: [look("sam", "medium"), "nobody", look("sam", "close", { time: 1.5 })]` = at the word "nobody" the camera glides closer. The other way round (close -> wide) shows that somebody is alone.
  Free camera: `cam: { pos: [0, 5.5, 13], at: [0, 1.4, 0], fov: 46 }`.
- **thing: { name: "letter", by: "sam", o: { text: "DEAR|ROSE" }, hands: 2 }** = big close-up of a thing in the hands of sam (hands 2, 1, "point", 0). Without `by` no hands. The law sign of the town: `thing: { name: "sign", s: 1.2 }`. The best way to show an object.
- **things: [["chest", 1.5, 0.2, { h: 0.8, y: 0 }]]** = things standing in the place, h = height in metres, y = above the ground. `string: "sam"` (a person of this shot) draws a string from the raised hand of sam to the thing, for a kite or balloon: pose cheer, wave or one, thing h 0.8 to 1.2 at y 1.9 to 2.6, a little to the side; the camera then makes room for it by itself.
- **Things**: gift letter envelope photo phone book notebook cup glass bottle mic megaphone key coin cash flower bouquet heart clock calendar newspaper card cake candle balloon umbrella bell lock chest box suitcase bread croissant icecream apple trophy ball teddy note bulb camera mirror glasses mask socks shoe gavel paper ticket sign bubble zzz lips eye smile drop hand tv exclaim question cross tick arrow badge text.
  Options `col`, `text` ("|" = new line) on letter envelope phone card box bottle calendar (+ num: "24") newspaper ticket sign bubble tv coin text; gift tag: "LEA"; heart broken: 1; photo people: [LK.rose, LK.man], old: 1, face: "laugh", with: "kite" (a thing next to them); paper stamp: "DENIED"; candle and bulb out: 1; smile sad: 1; clock at: [3, 15]. `sign` without text = the town sign of story.json (the forbidden thing in a red ring + its words).
  **Your own**: `art("name", (c, o) => { shape(c, "#colour", (q) => q.roundRect(-100, -60, 200, 120, 12)); line(c, [[-40, 0], [40, 0]], 10, "#240C78"); txt(c, "HI", 0, 20, 60, "#fff"); })` in a box of 300 x 300, 0,0 = middle, y down. Draw the forbidden thing yourself if it is not in the list, big and simple. The same name then also works as `sign` icon in story.json.
- **Places** outside (time day dusk night): square, alley, stage, market, party, park, door (front door; options sign: 1, open: 1, name: "ROSE").
  Rooms (usually day; "night" also works): kitchen bedroom living classroom office shop cafe cell court hall hospital museum attic backroom bathroom stairs. Options: `place: ["classroom", { text: "RULE 1|NO TALKING" }]` (also stage and party: text on the banner), `addBack: [["poster", 2, { icon: "heart", text: "LOVE" }]]`, `add: [["cake", 1, 0]]`.
  In rooms the back wall is at z -3.5, furniture mostly behind z -1: people at z 0 to 1.6. Behind the counter of the shop: x 1.6, z -0.9 is in front of it. Judge: x 0, z -2.8, y 0.95. Classroom: the pupils' desks are at x -2.6, 0, 2.6 and z 1.2; pupils sit at z 1.8, a standing person stands at z 2.2 or at x 1.3 or -1.3. On the stage: z -1, y 0.9.
  Any other room: `place: ["room", { wall: "#9fd0b8", floor: ["wood", "#b57a4a", 2], back: [["window", -2], ["banner", 0, { text: "BANK" }]], things: [["counter", 0, -1.6], ["plant", 4, -2.6]] }]`. back: window door poster rule (the law) board banner clock picture shelf curtain fireplace cellwindow marks. things: table round desk schooldesk chair stool sofa armchair bed counter kitchenrow stove fridge cupboard shelf plant lamp tv barrel crate bench podium judge pillar rug hospitalbed prisonbed cake balloons flags arcade, glasscase (`{ icon: "balloon" }` = this thing behind the glass; behind the people, z -1.6).
- **fx** ("rain" or a list `[["rain"], ["title", "NO WAY"]]`): police (red-blue light + siren) memory (the past) cold red dark confetti dust rain snow hearts lines (action) rewind ("3 DAYS EARLIER") tv ("BREAKING NEWS") title ("TEXT|TWO", colour, height 0.15 = above the head, 0.62 = on the chest) bars (prison) flash fadein fadeout icon ("heart", x 0..1, y 0..1, size).
- **sfx**: `["door", 0.3, 0.6]` or a list of them = name, second or "word", loudness 0..1: impact steps door creak cloth splash marker bell glass pour paper flip stamp metal beep spark heart cheer clap applause whistle rain. Places, close-ups of things, cheering crowds and kites sound by themselves; add your own at every action you see (steps when somebody walks in, door, gasp of the crowd, clap), about one every second shot. Other place sound: `amb: [["kids", 0.4]]` (crowd kids traffic lobby clock wind fire hum birds crickets).
- **Time**: `at("word")` = its second in this shot, `move(t, from, to, a, b)` = soft movement from a to b between two seconds.

## Look rules (this is what makes the style)
1. <!--toon-->Second 0 is the crime. Second 3: somebody shouts, everybody stares, police light.<!--/toon--><!--stick The first picture shows the strange thing itself, big, with somebody who looks at it. stick-->
2. A new shot every 1.3 to 2 s: two shots in most lines, three in long ones. Longer only for the one saddest moment.
3. Never the same person in the same size twice in a row. About 1/3 close or eyes, 1/3 medium, 1/6 full or wide, 1/6 `thing` close-ups.
4. Show the word, not a talking head: when the voice says "letter", a letter fills the screen.
5. Faces and poses change ON the word. Somebody always does something: points, hides, gives, runs, gasps.
6. Light tells the feeling: day = daily life, dusk and night = secrets and problems, the past = `memory`<!--toon-->, the last picture = night or dusk with lit windows<!--/toon-->. Use at least three different places or times in one film.
7. With a voice there are no words on the picture except on real things: sign, letter, newspaper, television.
8. Silence is a tool: `pause` before the law and before the truth, music `silence` or `sad` there.
9. In 9:16 keep people close together (0.8 apart), use close, medium, full and `thing`.

## Checklist (<!--pc-->for the stills, <!--/pc-->fix every "no")
- Is every speaking face visible, not behind a hand, a thing or another head? Are heads and hats inside the picture?
- Can the story be followed from the pictures alone? Does each picture show what its line says at that second?
- Is the first picture alone interesting enough to stop scrolling?
- Does every person keep the same look in all shots? Do hands really hold the thing? Do feet stand on the ground?
- Do neighbouring shots differ in place, size or angle? Do time of day and rain fit from shot to shot?
- Can you see the eyes in night pictures on a phone?

<!--pc-->
## When giving the result
Give the MP4, then in one short message: a title (curious, no lie), one line for the thumbnail, one idea for the next town.
Say plainly what you could not check (you cannot hear the sound). Suggest "Cartoon, fictional story" in the description. Promise no views and no income.
<!--/pc-->
