# Engine BLOCK: 3D block people, very funny, very fast

Used by the clone-short skill, steps 3 to 5. Big square heads with drawn faces, a bright 3D block world, slapstick. Own people and an own world: never write a game's name or logo, never use a known character.

## The story (this decides if people stay)
Something a kid has every day leaves, breaks a rule or becomes alive, and there is a real feeling behind it. The kid tells it: "I", "my", short everyday words.
**Answer these four questions first (write them down in one line each, show them to nobody):**
- What goes away or changes? (one thing everybody has. Best: a thing that can live and cry, like the bed, the pillow, the phone, the backpack, the fridge, or your shadow)
- What can the kid NOT do any more without it? Three funny troubles you can SEE, each worse than the one before. This is the middle of the film.
- Why did it really leave? One honest reason that makes you a little sad. It is about how the kid treated it.
- What small kind thing does the kid do, that answers exactly this reason?
Then 12 or 13 lines, 95 to 120 words, at most 14 words a line, one picture per line. **Every line is the reason for the next one.** Example (copy the way it is built, never its idea, its lines or its ending):
```
nar: Last night, my shadow quit.                         1 the impossible thing. No hello
nar: He packed a tiny suitcase, and he walked right out the door.   2 how: something you see
leo: Fine! Who needs a shadow?                           3 the kid is too proud
nar: Well. It turns out, I do.                           4 the turn, very short
nar: The next morning, the school bus drove right past me.          5 trouble
nar: My teacher marked me absent. I was sitting right there!        6 worse
nar: Without a shadow, nobody could see me.              7 the worst: all of them
nar: So I followed his tiny footprints, all the way to our old playground.  8 the kid goes looking
nar: And there he was. On the seesaw. Alone.             9 found
shadow: Eight years, I followed you everywhere. You never followed me. Not even once.  10 the honest reason
nar: He was right. So I sat down on the other side.      11 the small kind thing
nar: Now every day at sunset, he leads, and I follow.    12 happy, and different than before
nar: We were so happy. Until last night, when my reflection packed a suitcase.  13 it starts again, with something else
```
Mix very short lines with longer ones. Nobody explains a feeling ("I was sad"): show it. Two or three people in the whole film, one or two of them speak. Read it once as a stranger: does the trouble come from the thing that is missing? Does the kind thing answer the reason? If not, change it.

## Scenes: this makes it look expensive
**One place = one scene of 2 to 5 shots.** 5 to 7 scenes in the whole film, 22 to 28 shots, 1.4 to 2 seconds each. A new shot starts on the word that shows something new.
1. **The next shot goes on where the last one stopped.** In the same place a person stands at the same x, z as before. After `go: [2, -1]` the next shot starts at 2, -1. Never let somebody jump to another spot.
2. **Camera: write only who and how big**, `cam: look("leo", "medium", { move: "in" })`. The engine finds the side where the light falls on the face, keeps the person at the same spot of the picture over the cut and pushes in slowly. `from` only with a reason: "low" = strong or angry, "high" = small or lonely.
3. **Change the size at every cut, one step at a time**: full -> medium -> close, then back to full. A new scene starts with full or wide. Close = the feeling.
4. **Closer without a cut**, for a sentence that gets sad or scary: `cam: [look("leo", "full"), "nobody", look("leo", "close", { time: 1.5 })]`. At the word "nobody" the camera glides in. Use it 3 or 4 times. The other way round (close -> wide) shows that somebody is alone.
5. **Light tells the feeling.** Night in a room = secret, strongest shadows. Morning = fresh. Day = school, busy. Sunset = the honest talk. Use night, day and sunset in every film.
6. Everybody does something: a pose that changes on a word, `["stand", "turns", "shock"]`, and a face that changes, `["smug", "turns", "scared"]`. The word must stand in THIS line, else the change comes at the wrong moment. At most three people in front. A crowd only once, 4 to 6 people, always behind: x [-2, 2], z [-2, -1].
7. One clear thing per shot. Things in the hand: `hold: "suitcase"`.

## story.json
```json
{"title": "My Echo Moved Out", "out": "echo.mp4", "size": "9:16", "look": "block", "voice": "voice.mp3",
 "music": {"1": "mystery", "5": "funny", "8": "sad", "11": "warm"}, "lines": ["nar: Last night, my echo moved out.", "leo: Fine! Who needs an echo?"]}
```
`lines` = `speaker: text`, the speaker is the name in the scenes, then the lips move by themselves. `nar` = the voice that tells it (if the hero tells it, still `nar`). `music` from this line on: happy chase funny mystery tense sad calm warm rise silence. Captions come by themselves, one or two words.
The kit makes the voice of the teller (`nar`) 1.33 times higher and 1.3 times faster by itself, like in these Shorts. Only if the user wants it different: `"voice_pitch": 1.2, "voice_speed": 1.1`; 1 and 1 = the natural voice.
**`"picture": {"contrast": 1.3, "shadow": 1.4, "outline": 1.3, "colour": 1}`** only if the user says how the picture must look. 1 = normal, 0.5 = soft, 1.6 = very strong. shadow = how dark the side without light is. "High contrast, deep shadows, clear outline" = 1.4, 1.5, 1.4. It counts for the whole film.

## scenes.js
Metres. x = right, z = towards the camera, (0,0) = the free middle of the place. A grown-up is 1.8 high, a kid 1.3. Two people stand 1.1 to 1.4 apart (x -0.6 and 0.6). Keep x between -1.5 and 1.5: the picture is narrow.
```js
cast("leo", "boy", { hair: "messy", hairCol: "#5a3420", top: "hoodie", topCol: "#c8452e", pants: "#2c3f6b" });
shot(3, "Fine", { place: "bedroom", time: "night", people: [p("leo", 0.2, 0.2, ["stand", "Who", "cross"], ["angry", "Who", "smug"], { to: "cam" })], cam: look("leo", "medium", { move: "in" }) });
```
**shot(line, "word", {...})** starts when this word of this line is spoken and lasts until the next shot. Without a word: start of the line. Leave the word out in the first shot of a line. The word must be in that line, spelled the same. Shots in the order of the voice. `place` and `time` stay the same until you write a new `place`.

**place**: playground street yard park city beach space roof living kitchen bedroom bathroom classroom hallway gym shop office court jail hospital stage museum lab. **time**: day morning sunset night. More things in a place: `place: ["living", { add: [["cake", 0.8, -0.6]] }]`. Own room: `["room", { wall: "#a8e0d0", floor: "wood:#c98f57", back: [["window", -2], ["door", 2]], add: [...] }]` (floor also check: tile: carpet: slab: + colour).

**cast(name, ready person, {changes})**: ready man woman boy girl cop mayor granny grandpa teacher doctor baker judge reporter worker robber punk artist dad (also without cast). One name = one person. Changes: skin hairCol topCol trim pants shoes sleeveCol hatCol (colours). hair none short messy side bob long pony bun buns curly afro spiky mohawk braids granny. hat cap beanie police tophat crown chef party helmet hood catears wizard. top plain hoodie varsity coat uniform cardigan dress suit apron robe jersey overalls vest. extra glasses shades mustache eyepatch bow. kid: 1 (child) or 2 (baby), fat: 1, size: 1.2 (a big person, 1.25 is the most), cape: "#..", backpack: "#..", beard: "#..", freckles: 1, number: "7", logo: "HI". `shadow: 1` = the person is only a black shadow with white eyes.
**A thing that lives** (bed, pillow, phone ... with a face, arms and legs): call it like the thing, `cast("bed", "man", { size: 1.2, topCol: "#3f5fa8" })`, or `cast("max", "boy", { thing: "phone" })`. It walks, talks, cries and holds things like a person. bed, pillow and blanket take their colour from topCol. Things that can live: alarm apple backpack ball balloon banana bed blanket bomb book box bread broom burger button cake camera cereal chair clock cloud coin controller cookie cup cupcake donut door egg flashlight fridge gift glue heart icecream key lamp laptop letter locker lunchbox mailbox milk moneybag mug paper phone picture pillow pizza plant popcorn potion purse remote rock slice snowpile soda sofa stool stove suitcase table toilet tombstone toothbrush trashcan trophy tv umbrella vending, and every own thing from make(). **If the story is about a thing, always use this and never a person in clothes**: the viewer must see at once that the BED runs away.
Colours: deep and a little dirty (#c8452e, #3f7f78, #2c3f6b, #d9a441), never neon. Every person another colour; the hero wears red or orange.

**p(who, x, z, pose, face, {...})**
- pose: stand hips hide pockets shock mouth wave wave2 point pointup pointme pointdown pointside cheer handsup think cross hold show one give carry lift read write type shush whisper listen salute phone mic megaphone drink eat selfie clap pray cry facepalm shrug love gasp beg kneel knock push pull hug grab punch throw slam hammer sweep stir drive play sneak run walk jog limp zombie dance floss disco spin flex bow stomp laughs shiver jump leap hop fall trip slip faint fly float tumble launch swim crawl climb kick lie sleep rofl pushup frozen ride sit sitthink sitwrite sittype sitread sithold sitplay siteat sitsad sitcry sitwave sitcheer sitpoint sitraise sitsleep sitfloor
- face: calm happy laugh grin smug sad cry tear shock scared worried angry furious suspect sleepy sleep tired love proud serious wonder dead dizzy sick evil crazy silly plead cool embarrassed whistle
- `to`: where they look: "cam", a name, "left" "right" "up" "down" "away". Can change: `to: ["cam", "door", "max"]`.
- `go: [x, z]` moves there during the shot, `go: [x, z, "word"]` starts at a word, `go: [x, z, "word", "word2"]` also ends at one. With pose run, walk, sneak, zombie, slip. `y` height, `up: [3, "word"]` flies up 3 m from this word.
- `on: "seesaw", side: 1` (or -1) sits on the seesaw that stands in `things`. Pose `onfloor` = lies flat on the floor like a shadow, `noshadow: 1` = throws no shadow.
- `hold: "cake"` thing in the hand, `ho: { col: "#.." }` its options, `hs: 1.3` its size.

**people: [p(...), crowd(8, { x: [-3, 3], z: [-4, -2], pose: ["cheer", "jump"], face: "laugh", to: "leo" })]** the crowd stands INSIDE the people list: others in the background (`who: "kids"` for children).

**things: [["name", x, z, {...}]]** stand on the floor. Options: y, s size, turn degrees, `drop: "word"` falls from the sky, `pop: "word"` appears, `go` and `up` as for people, spin, text, col, rx rz tilt.
**thing: { name: "phone", text: "HI|MOM", by: "leo" }** instead of people: one thing very big in front (by = whose hands hold it).
Names: phone book openbook paper letter sign bigsign gift box chest pizza slice burger cookie donut cake cupcake apple banana bread egg icecream popcorn cereal milk soda cup mug potion plate pan spoon money bill coin moneybag gold gem trophy medal key remote button controller laptop camera mic megaphone bell clock alarm bulb flashlight bomb wand hammer broom shovel scissors magnet glue ball balloon balloons umbrella flower teddy robot backpack lunchbox suitcase puddle skateboard brick bone fish crown heart poop dog cat rabbit pig cow horse chicken duck pigeon dino table chair stool desk sofa armchair bed tv fridge stove counter shelf lamp plant rug door window poster board locker podium winners register toilet bathtub trampoline bars throne tree pine bush flowers rock cloud fence mailbox bench seesaw footprints schooldesk clipboard mirror nightstand toybox globe books trashcan cone hydrant stoplight car policecar bus rocket slide swing sandcastle statue vending atm fire campfire tombstone portal house tower purse smallcloud snowpile snowman tornado sun net sled
With text (short, | = new line): phone book paper sign bigsign poster board tv laptop trophy podium statue tombstone. `clock` and `alarm`: at: [7, 30]. `door`, `chest`, `purse`: open: 1. `seesaw`: tilt: 13 (left side down) or tilt: "rock". `footprints`: n: 8 (they lead away from the camera). `mirror`: a second person of the same look stands 0.8 m behind it. `smallcloud`: rain: 1 (without: snow).
Own thing: `make("jetpack", (b, o) => { b.box("#ff5a5f", 0, 0, 0, 0.4, 0.5, 0.2, { r: 0.05 }); b.cyl("#8c94a6 metal", 0.15, -0.1, 0, 0.07, 0.6); b.ball("#ffd23f glow", 0.15, -0.15, 0, 0.08); });` box(colour, x, y of the underside, z, width, height, depth), cyl(colour, x, y underside, z, radius, height), cone the same, ball(colour, x, y middle, z, radius). After the colour: metal, glow, glass. Then use its name like the others.

**boom: [["kind", "leo" or [x, y, z], "word", { n: 1, s: 1 }]]** blocks fly: puff snow dirt stars boom splash confetti coins money hearts zap crumbs slime.

**cam: look("leo" or ["leo", "max"], size, { move })** size: eyes close medium full wide huge. move: in (nearly always) out left right orbit still; shake and fast only for a shock. Extra: from: front left right low high behind top. zoom: 0.8 = further away, 1.2 = closer. `shakeAt: "word"`. A place instead of a person: `look([[x, z, height]], "full")`.
Zoom without a cut: `cam: [look("leo", "medium"), "word", look("leo", "wide", { time: 1.5 })]`.

**sfx**: steps, jumps, falls, bangs and pops are made by themselves. Extra: `sfx: ["bell", "word", 0.6]`, more: `[["bell", 0, 0.5], ["glass", "word", 0.6]]`: bell buzzer glass door creak beep heart clock crowd cheer applause whistle metal stamp flip paper cloth fire pour spark tea ding coins gasp slip.
**fx** over the picture: "flash" "lines" (speed) "snow" "rain" "red" "dark" "cold" "memory" "confetti" "police", `["title", "TEXT", "#fff", 0.1]`.

## Check the pictures (stills)
Look at every sheet and ask for each shot: Do I see a face with light on it? Is the head complete, with some air above it? Is the important word in the picture? Does it go on from the picture before (same person, same spot)? Two people cut at the edges: `zoom: 0.75`. A thing in front of a face: move the thing. A person `to: "cam"` is always safe.
