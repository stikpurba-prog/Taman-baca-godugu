// EXAMPLE FILM, about 70 seconds. Read all of it before you write your own scenes.js. No import lines are needed.
// ---------------------------------------------------------------- the people of this film. Everybody else (cop, granny, mayor, baker, teacher ...) is ready
cast("sam", "boy", { topCol: "#f2b233", sleeveCol: "#fff4dc", hairCol: "#6d3a24" });
cast("rose", "girl", { kid: 0, topCol: "#d9263c", hair: "long", hairCol: "#7a3a2a" });
cast("littlemayor", "boy", { top: "cardigan", topCol: "#4b3a6e", hairCol: "#8a7a9a" });
const RED = { col: "#d9263c" }, BLUE = { col: "#3f78c8" };
// ---- an own thing: art(name, function). The box is 300 x 300 with 0,0 in the middle. shape(c, colour, path) draws with the dark outline
art("goggles", (c) => {
  line(c, [[-140, 0], [140, 0]], 22, "#240C78");
  for (const x of [-62, 62]) { shape(c, "#ff9d4d", (q) => q.ellipse(x, 0, 62, 48, 0, 0, 7)); shape(c, "#bfe9ff", (q) => q.ellipse(x, 0, 42, 30, 0, 0, 7), 6); }
});
// ---------------------------------------------------------------- 1. the crime (first 5 seconds: no hello, no title)
shot(1, { place: "square", time: "dusk", people: [p("sam", 0, 3, "stand", "worried", { to: "cam", f: { look: [0, -0.9] } })], cam: look("sam", "close"), fx: "rain" });
shot(1, "open", { people: (t) => [p("sam", 0, 3, "stand", "happy", t > at("umbrella") ? { over: "umbrella", oo: BLUE, to: "cam" } : { to: "cam" }), crowd(6)], cam: look("sam", "full"), fx: "rain" });
shot(2, { people: [p("cop", 1.2, 3, "point", "furious", { to: "sam" }), p("sam", -0.4, 3, "stand", "shock", { over: "umbrella", oo: BLUE, to: "cop" })], cam: look("cop", "medium", { move: "fast" }), fx: [["rain"], ["police"]], sfx: ["impact", 0, 0.7] });
shot(2, "drop", { people: [p("sam", 0, 3, "handsup", "scared", { to: "cam" }), crowd(9, { face: "shock", pose: ["mouth", "gasp", "point"], to: "sam" })], things: [["umbrella", -0.85, 3.1, { h: 0.7, ...BLUE }]], cam: look("sam", "medium", { move: "shake" }), fx: [["rain"], ["police"]] });
// ---------------------------------------------------------------- 2. the law
shot(3, { place: "alley", time: "dusk", people: [p("sam", 0, 1.5, "hide", "worried", { to: "away" })], cam: look("sam", "wide", { move: "up" }), fx: "rain" });
shot(3, "opening", { place: ["door", { sign: 1 }], time: "dusk", people: [p("cop", 0, 2, "cross", "serious", { to: "cam" })], cam: look("cop", "medium"), fx: "rain" });
shot(4, { place: "court", people: [p("judge", 0, -2.8, "point", "angry", { y: 0.95, to: "cam" })], cam: look("judge", "medium"), sfx: ["impact", "one", 0.6] });
shot(4, "hundred", { place: "cell", people: [p("man", 0, 0.4, "sitsad", "sad", { to: "cam" })], cam: look("man", "medium"), fx: "bars", sfx: ["door", 0, 0.6] });
// ---------------------------------------------------------------- 3. strange life: one funny picture for each sentence
shot(5, { place: "park", people: [p("woman", -0.7, 2, "love", "proud", { to: "cam" }), p("dad", 0.7, 2, "hips", "happy", { to: "cam" })], cam: look(["woman", "dad"], "medium"), fx: "rain" });
shot(5, "pretends", { people: [p("grandpa", 0, 2, "drink", "smug", { hold: "icecream", to: "cam" })], cam: look("grandpa", "close"), fx: "rain" });
shot(6, { place: "shop", people: [p("baker", 1.6, -0.9, "one", "sad", { hold: "bread", to: "cam" })], cam: look("baker", "medium"), fx: "rain", sfx: ["splash", "wet", 0.5] });
shot(6, "teacher", { place: ["classroom", { text: "RULE 1|STAY DRY" }], people: [p("teacher", 0, -1.6, "point", "serious", { to: "cam", front: (c) => paint(c, "goggles", 0, -872, 0.95) }), p("boy", -1.6, 1.8, "sit", "calm", { to: "away" }), p("girl", 1.6, 1.8, "sit", "calm", { to: "away" })], cam: look("teacher", "medium"), fx: "rain" });
shot(7, { place: "living", people: [p("dad", -0.6, 0.6, "sit", "tired", { to: "away" }), p("granny", 0.6, 0.6, "sit", "calm", { to: "away" })], thing: { name: "tv", o: { text: "SUNNY" }, s: 1.2 } });
shot(8, { place: "square", time: "dusk", people: [p("reporter", 0, 3, "mic", "laugh", { hold: "mic", to: "cam" })], cam: look("reporter", "medium"), fx: [["rain"], ["tv", "SUNNY AGAIN!"]] });
// ---------------------------------------------------------------- 4. the secret
shot(9, { place: "attic", people: (t) => [p("sam", move(t, 0, 1.4, -1.1, 0.4), 0.4, "sneak", "wonder", { to: "right" })], things: [["chest", 1.5, 0.2, { h: 0.8 }]], cam: look([0.4, 0.3], "full"), sfx: ["creak", 0.3, 0.5] });
shot(9, "red", { thing: { name: "umbrella", by: "sam", o: RED, s: 1.1 }, sfx: ["cloth", 0, 0.5] });
shot(9, "inside", { people: [p("sam", 0, 0.4, "hold", "wonder", { hold: "umbrella", ho: RED, to: "cam" })], cam: look("sam", "close") });
shot(9, "rose", { thing: { name: "card", by: "sam", o: { text: "Rose" } }, sfx: ["bell", "rose", 0.3] });
shot(10, { place: "living", time: "night", people: [p("sam", -0.55, 1, "give", "calm", { hold: "umbrella", ho: RED, to: "granny" }), p("granny", 0.6, 1, "stand", "happy", { to: "sam" })], cam: look(["sam", "granny"], "medium") });
shot(10, "stops", { people: [p("granny", 0.6, 1, "gasp", "shock", { to: "left" })], cam: look("granny", "close", { move: "fast" }), sfx: ["heart", 0, 0.7] });
shot(11, { people: [p("sam", -0.55, 1, "stand", "wonder", { to: "granny" }), p("granny", 0.6, 1, "love", "sad", { to: "sam" })], cam: look("granny", { over: "sam" }) });
shot(11, "mayor's", { thing: { name: "photo", by: "granny", o: { old: 1, people: [LK.rose, LK.littlemayor] } }, sfx: ["paper", 0, 0.4] });
// ---------------------------------------------------------------- 5. why (the past = fx "memory")
shot(12, { place: "square", time: "night", people: [p("littlemayor", 0.5, 2, "shiver", "scared", { to: "rose" }), p("rose", -0.5, 2, "stand", "worried", { over: "umbrella", oo: RED, to: "littlemayor" })], cam: look(["rose", "littlemayor"], "full"), fx: [["memory"], ["rain"]], sfx: ["impact", 0.2, 0.5] });
shot(12, "gave", { people: [p("littlemayor", 0.5, 2, "stand", "wonder", { over: "umbrella", oo: RED, to: "rose" }), p("rose", -0.4, 2, "give", "love", { to: "littlemayor" })], cam: look("littlemayor", "medium", { side: -0.2 }), fx: [["memory"], ["rain"]] });
shot(12, "ran", { people: (t, d) => [p("littlemayor", 0.9, 3, "stand", "sad", { over: "umbrella", oo: RED, to: "rose" }), p("rose", move(t, 0, d, 0.3, -2.4), move(t, 0, d, 2, -4), "run", "scared", { to: "away" })], cam: look([[0, 1]], "wide"), fx: [["memory"], ["rain"]], sfx: ["steps", 0, 0.6] });
shot(13, { place: "living", time: "night", people: [p("granny", 0.6, 1, "stand", "tear", { to: "cam" })], cam: look("granny", "eyes") });
// ---------------------------------------------------------------- 6. the brave thing
shot(14, { place: ["door", { open: 1 }], time: "day", people: [p("sam", 0, 1.4, "one", "serious", { hold: "umbrella", ho: RED, hs: 0.9, to: "cam" })], cam: look("sam", "full", { move: "in" }), fx: "rain", sfx: ["door", 0, 0.5] });
shot(14, "walk", { place: "square", time: "day", people: (t, d) => [p("sam", move(t, 0, d, -3, -1), 2, "stand", "serious", { over: "umbrella", oo: RED }), p("mayor", 1.1, 2, "hips", "angry", { to: "left" }), crowd(8, { x: [-4, 4], z: [-2, -0.6], face: "shock" })], cam: look([[-0.4, 2]], "wide"), fx: "rain", sfx: ["steps", 0, 0.5] });
shot(15, { people: [p("cop", 0.9, 2, "point", "furious", { to: "sam" }), p("sam", -0.7, 2, "stand", "scared", { over: "umbrella", oo: RED, to: "cop" })], cam: look(["cop", "sam"], "medium"), fx: [["rain"], ["police"]] });
shot(16, { people: [p("mayor", 0, 2, "stand", "wonder", { to: "cam" })], cam: look("mayor", "close", { move: "in", amount: 2 }), fx: "rain" });
shot(16, "hers", { people: [p("mayor", 0, 2, "gasp", "tear", { to: "cam" })], cam: look("mayor", "eyes"), fx: "rain" });
// ---------------------------------------------------------------- 7. the truth, then the whole town
shot(17, { people: [p("sam", -0.5, 2, "give", "love", { hold: "umbrella", ho: RED, hs: 0.8, to: "mayor" }), p("mayor", 0.6, 2, "stand", "tear", { to: "sam" })], cam: look(["sam", "mayor"], "medium"), fx: "rain" });
shot(17, "standing", { people: [p("mayor", 0, 2, "stand", "tear", { over: "umbrella", oo: RED, to: "cam" }), p("sam", -0.95, 2, "stand", "happy", { to: "mayor" })], cam: look(["mayor", "sam"], "full"), fx: "rain" });
shot(18, { people: [p("granny", 0, 2, "stand", "happy", { over: "umbrella", oo: { col: "#8a5ae0" }, to: "cam" })], cam: look("granny", "medium"), fx: "rain", sfx: ["cloth", "opens", 0.6] });
shot(18, "ten", { people: crowd(10, { x: [-3.6, 3.6], z: [-2, 1.5], face: "happy", o: { over: "umbrella" } }).map((q, i) => ({ ...q, oo: { col: ["#ffd24a", "#3fae8f", "#ff7a5f", "#5b8ae0", "#e06aa8"][i % 5] } })), cam: look([[0, 0]], "wide", { up: 0.8 }), fx: "rain", sfx: ["cheer", 0.2, 0.5] });
shot(18, "whole", { people: crowd(26, { x: [-8, 8], z: [-6, 3], face: "laugh", o: { over: "umbrella" } }).map((q, i) => ({ ...q, oo: { col: ["#ffd24a", "#3fae8f", "#ff7a5f", "#5b8ae0", "#e06aa8"][i % 5] } })), cam: { pos: [0, 5.5, 13], at: [0, 1.4, 0], fov: 46 }, fx: [["rain"], ["confetti", 0.5]] });
shot(19, { place: "square", time: "dusk", people: [p("mayor", 0, 2, "stand", "love", { over: "umbrella", oo: RED, to: "left" }), p("granny", 0.9, 2, "stand", "tear", { to: "mayor" })], cam: look(["mayor", "granny"], "medium") });
shot(19, "hide", { people: [p("mayor", 0, 2, "stand", "love", { over: "umbrella", oo: RED, to: "cam" })], cam: look("mayor", "close") });
shot(20, { time: "night", people: [p("sam", 0, 2.6, "stand", "calm", { over: "umbrella", oo: RED, to: "cam" })], cam: look("sam", "medium", { move: "in", amount: 2 }) });
