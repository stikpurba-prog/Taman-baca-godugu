// EXAMPLE for the BLOCK look: 20 seconds, two scenes. Copy how it is written, never its story.
cast("leo", "boy", { hair: "messy", hairCol: "#5a3420", top: "hoodie", topCol: "#c8452e", pants: "#2c3f6b", shoes: "#e8e2d4" });
cast("mia", "girl", { skin: "#f0c39a", hair: "pony", hairCol: "#8a4a22", top: "varsity", topCol: "#3f7f78", trim: "#f0e6d2", pants: "#3a3550" });

// SCENE 1: the shop by day. Leo stays at 0.55, mia stays at -0.55 in every shot, so the cuts join.
shot(1, { place: "shop", time: "day", people: [p("mia", -0.55, 0, ["stand", "returned", "pointside"], ["smug", "returned", "proud"], { to: "leo" }), p("leo", 0.55, 0, ["stand", "returned", "shock"], ["happy", "returned", "shock"], { to: "cam" })], cam: look(["mia", "leo"], "full", { move: "in" }) });
shot(2, { people: [p("mia", -0.55, 0, "show", "smug", { hold: "paper", to: "cam" }), p("leo", 0.55, 0, "stand", "worried", { to: "mia" })], cam: look("mia", "medium", { move: "in" }) });
// one thing very big, on the word
shot(2, "receipt", { thing: { name: "paper", text: "RECEIPT|1 BROTHER|USED", by: "mia" } });
// the one who speaks is in the picture, the lips move by themselves
shot(3, { people: [p("leo", 0.55, 0, ["gasp", "return", "megaphone"], "furious", { to: "cam" })], cam: look("leo", "medium", { from: "low", move: "in" }) });
// closer without a cut: the camera glides in at the word "turns"
shot(4, { people: [p("leo", 0.55, 0, ["cross", "turns", "stand"], ["smug", "turns", "scared"], { to: "cam" })], cam: [look("leo", "full"), "turns", look("leo", "close", { time: 1.3 })] });

// SCENE 2: the same shop at night, he sits on a box. The box stays in every shot.
shot(5, { place: "shop", time: "night", people: [p("leo", 0.1, 0, "sit", "sad", { to: "cam" })], things: [["box", 0.1, 0, { s: 0.8 }], ["lamp", 1.1, -0.3], ["lamp", -0.95, -0.4]], cam: look("leo", "full", { move: "in" }) });
shot(5, "waiting", { people: [p("leo", 0.1, 0, "sitthink", ["wonder", "family", "sad"], { to: ["left", "family", "down"] })], things: [["box", 0.1, 0, { s: 0.8 }], ["lamp", 1.1, -0.3], ["lamp", -0.95, -0.4]], cam: look("leo", "medium", { move: "in" }) });
// further away without a cut shows that he is alone
shot(6, { people: [p("leo", 0.1, 0, "sitsad", "sad", { to: "down" })], things: [["box", 0.1, 0, { s: 0.8 }], ["lamp", 1.1, -0.3], ["lamp", -0.95, -0.4]], cam: [look("leo", "close"), "nobody", look("leo", "wide", { time: 1.6 })] });
shot(7, { people: [p("leo", 0.1, 0, ["sitsad", "stopped", "sit"], ["sad", "stopped", "wonder"], { to: ["down", "stopped", "cam"] })], things: [["box", 0.1, 0, { s: 0.8 }], ["lamp", 1.1, -0.3], ["lamp", -0.95, -0.4]], cam: look("leo", "medium", { move: "in" }) });
shot(8, { people: [p("mia", -0.5, 1.0, "hide", ["worried", "quiet", "tear"], { to: "cam" })], things: [["lamp", -0.95, -0.4]], cam: look("mia", "close", { move: "in" }) });
shot(8, "home", { people: [p("mia", -0.4, 0.6, "hug", "love", { to: "leo" }), p("leo", 0.35, 0.6, "hug", "laugh", { to: "mia" })], things: [["box", 0.1, -0.3, { s: 0.8 }], ["lamp", 1.1, -0.3], ["lamp", -0.95, -0.4]], cam: look(["mia", "leo"], "full", { move: "in" }) });
