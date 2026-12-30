// ---- own things: art(name, function). The box is 300 x 300 with 0,0 in the middle, y goes down. shape(c, colour, path) draws with the dark outline
art("can", (c, o) => {
  shape(c, "#aab4c4", (q) => q.roundRect(-85, -120, 170, 240, 18));
  shape(c, "#c8452e", (q) => q.rect(-85, -62, 170, 124));
  txt(c, o.text ?? "BEEF", 0, 0, 58, "#fff6e0");
  shape(c, "#d5dce8", (q) => q.ellipse(0, -118, 85, 24, 0, 0, 7));
});
art("hammer", (c) => { line(c, [[0, -60], [0, 135]], 34, "#17131c"); line(c, [[0, -60], [0, 130]], 20, "#b57a4a"); shape(c, "#8c94a6", (q) => q.roundRect(-85, -125, 170, 72, 12)); });
art("chisel", (c) => { shape(c, "#d9a441", (q) => q.roundRect(-24, -130, 48, 110, 12)); shape(c, "#aab4c4", (q) => { q.moveTo(-20, -20); q.lineTo(20, -20); q.lineTo(26, 130); q.lineTo(-26, 130); q.closePath(); }); });
art("knife", (c) => { shape(c, "#7a4a2a", (q) => q.roundRect(-22, 30, 44, 105, 12)); shape(c, "#cfd6e2", (q) => { q.moveTo(-22, 30); q.lineTo(22, 30); q.quadraticCurveTo(24, -90, -22, -135); q.closePath(); }); });
art("rock", (c) => { shape(c, "#8a8f9c", (q) => { q.moveTo(-120, 70); q.lineTo(-90, -50); q.lineTo(-10, -95); q.lineTo(85, -60); q.lineTo(125, 40); q.lineTo(70, 95); q.lineTo(-60, 100); q.closePath(); }); line(c, [[-40, -40], [0, 10], [50, -10]], 8, "#17131c"); });
art("opener", (c) => { shape(c, "#c8452e", (q) => q.roundRect(-20, -20, 40, 155, 18)); shape(c, "#aab4c4", (q) => { q.moveTo(-60, -20); q.lineTo(60, -20); q.lineTo(20, -135); q.closePath(); }); });
// ---- the people: every one another colour
cast("joe", "man", { topCol: "#d9372b", hat: "cap", hatCol: "#2f6fd0", hair: "short" });
cast("captain", "man", { topCol: "#2c4a9a", hair: "police", beard: "#efe9e0" });
cast("cook", "man", { topCol: "#2f9e6b", hat: "chef", extra: "mustache" });
cast("ada", "woman", { topCol: "#8a4fd0", hair: "bun", extra: "glasses", glasses: "round" });
// ---- 1. the strange thing first
shot(1, { place: "kitchen", time: "day", people: [p("joe", 0, 0.6, "hold", ["calm", "opener", "shock"], { hold: "can", hs: 0.75, to: "cam" })], cam: look("joe", "medium", { move: "in" }) });
shot(1, "opener", { thing: { name: "opener", by: "joe", hands: 1 }, sfx: ["metal", 0, 0.5] });
shot(1, "forty", { people: [p("joe", 0, 0.6, "hold", "suspect", { hold: "can", hs: 0.75, to: "cam" })], cam: look("joe", "close", { move: "in" }) });
shot(2, { place: "market", time: "day", people: [p("captain", 0, 2, "show", "proud", { hold: "can", hs: 0.7, to: "cam" }), crowd(6, { x: [-2, 2], z: [-1.4, 0.4], face: "wonder", to: "captain" })], cam: look("captain", "full") });
shot(2, "sealed", { thing: { name: "can", by: "captain", hands: 2 }, sfx: ["metal", 0, 0.5] });
shot(3, { place: "park", time: "dusk", people: [p("joe", -0.45, 1.6, "sit", "happy", { to: "cam" }), p("captain", 0.5, 1.6, "sithold", "laugh", { hold: "can", hs: 0.6, to: "joe" })], cam: look(["joe", "captain"], "medium") });
// ---- 2. the problem: the camera glides closer without a cut
shot(4, { people: [p("joe", -0.45, 1.6, "sit", ["calm", "problem", "worried"], { to: "cam" })], cam: [look("joe", "medium"), "one", look("joe", "close", { time: 1 })] });
shot(5, { people: [p("joe", 0, 2, "hold", "suspect", { hold: "can", hs: 0.8, to: "cam" })], cam: look("joe", "close", { move: "still" }) });
shot(6, { place: "backroom", time: "night", people: [p("cook", 0, 1.2, ["knock", "nobody", "shrug"], ["serious", "nobody", "tired"], { to: "cam" })], things: [["can", 0.55, 1.5, { h: 0.5 }]], cam: look("cook", "full"), sfx: ["metal", "iron", 0.7] });
shot(6, "tool", { people: [p("cook", 0, 1.2, "shrug", "tired", { to: "cam" })], cam: look("cook", "medium") });
// ---- 3. the hard way
shot(7, { thing: { name: "hammer", by: "cook", hands: 1 }, sfx: ["metal", "hammer", 0.8] });
shot(7, "chisel", { people: [p("cook", 0, 1.2, "push", "furious", { hold: "chisel", hs: 0.7, to: "cam" })], cam: look("cook", "medium", { move: "shake" }), sfx: ["metal", 0.1, 0.8] });
shot(8, { place: "park", time: "night", people: [p("captain", 0, 2, "one", "angry", { hold: "knife", hs: 0.7, to: "cam" })], cam: look("captain", "medium") });
shot(8, "failed", { people: [p("captain", 0, 2, "facepalm", "tired", { to: "cam" }), p("joe", 0.9, 1.4, "stand", "calm", { to: "captain" })], cam: look(["captain", "joe"], "full") });
shot(8, "rocks", { people: [p("captain", 0, 2, "one", "furious", { hold: "rock", hs: 0.9, to: "cam" })], cam: look("captain", "full", { move: "fast" }), sfx: ["impact", 0.2, 0.8] });
// ---- 4. the saddest picture: close, then far away and alone
shot(9, { people: [p("joe", 0, 2, "sitsad", "sad", { to: "cam" })], things: [["can", 0.75, 2.2, { h: 0.45 }]], cam: [look("joe", "close"), "just", look("joe", "wide", { time: 1.4 })] });
// ---- 5. the answer
shot(10, { place: "office", time: "day", people: [p("ada", 0, 0.6, "think", "suspect", { to: "cam" })], cam: look("ada", "medium") });
shot(10, "finally", { thing: { name: "opener", by: "ada", hands: 1 }, sfx: ["spark", 0, 0.5] });
shot(10, "opener", { people: [p("ada", 0, 0.6, "one", "proud", { hold: "opener", hs: 0.7, to: "cam" })], cam: look("ada", "full"), sfx: ["cheer", 0.1, 0.4] });
shot(11, { people: [p("ada", 0, 0.6, "cross", "tired", { to: "cam" })], cam: look("ada", "close") });
shot(12, { place: "kitchen", time: "dusk", people: [p("joe", 0, 0.6, "hold", ["worried", "relax", "sleepy"], { hold: "can", hs: 0.75, to: "cam" })], cam: look("joe", "full") });
shot(12, "whole", { people: [p("joe", 0, 0.6, "shrug", "smug", { to: "cam" })], cam: look("joe", "medium", { move: "in" }) });
