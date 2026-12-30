# Engine FREE: any other look, painted by your own code

Used by the clone-short skill, steps 4 and 5, when the reference is not a cartoon town: 3D objects, maps, charts, text films, paper cut-outs, simple figures.
`story.json` is the same as in TOON.md: `title, out, size "9:16", height 1080, lines ["nar: ..."], music, pause, captions, caption_style {size, y, color, letters, upper, key: ["spring"], key_color}` (`letters: 1` = one word at a time, `key` = words in the second colour). Leave out `town` and `sign`.
Every shot in `scenes.js` paints its own picture:

```js
shot(1, { sfx: ["impact", 0, 0.5], picture: (c, t, d, w, h) => { ... } });
shot(1, "pencil", { picture: (c, t, d, w, h) => { ... } });     // starts when this word is spoken
```
- `c` = normal 2D canvas, `w` = 1080 and `h` = 1920 in 9:16, `t` = second in this shot, `d` = its length. The picture must depend only on `t` (no Math.random, no Date): use `rnd(5)()` for fixed random numbers.
- `move(t, from, to, a, b)` = soft movement from a to b between two seconds. `ease(k)`. `at("word")` = second of a word in this shot.
- Drawing helps: `shape(c, "#col", (q) => q.roundRect(x, y, w, h, r))` with dark outline, `line(c, [[x, y], [x, y]], width, "#col")`, `txt(c, "HI", x, y, size, "#col")`, `big(c, "TEXT", x, y, size, "#col")` large with outline, `paint(c, "clock", x, y, scale, {})` for a ready thing (list in TOON.md). Everything else with normal canvas commands.
- `fx` and `sfx` work as in TOON.md: flash confetti snow rain title fadein; impact steps door paper flip stamp metal beep spark heart cheer clap bell glass marker.

## 3D pictures (a complete small film, copy this way of working)
```json
{"title": "How You Invented the Flashlight", "out": "test.mp4", "size": "9:16", "height": 1080, "music": {"1": "mystery", "2": "rise"},
 "caption_style": {"letters": 1, "upper": true, "key": ["spring"], "y": 0.78}, "lines": ["nar: A spring pushes the battery.", "nar: And the light comes on."]}
```
```js
const torch = (scene) => {                       // build the world once: 2 or 3 good things, used again in all shots
  studio(scene, { back: ["#1f6fc4", "#a9cbf2"], real: true, size: 7 });
  const g = new THREE.Group();
  const body = turned([[0.42, 0], [0.45, 0.1], [0.45, 2.3], [0.7, 2.7], [0.72, 3], [0.64, 3], [0.62, 2.72], [0.37, 2.3], [0.37, 0.1]], "#c9ced6", { metal: 1, rough: 0.25, cut: 0.42 });
  const coil = spring(0.26, 0.5, 6, 0.035);
  const battery = mesh(new THREE.CylinderGeometry(0.33, 0.33, 0.75, 48), "#d0202c", { at: [0, 0.95, 0], rough: 0.35, gloss: 1 });
  const lamp = glow("#ffd98a", 1.6, { at: [0, 2.75, 0] }), ray = beam(3, 0.5, 1.5, "#ffe9a8", { at: [0, 3, 0], alpha: 0.35 });
  const page = paper(4, 5, (q, w, h) => { q.strokeStyle = "#8a8f99"; q.lineWidth = 14; q.beginPath(); q.arc(w / 2, h / 2, 200, 0, 7); q.stroke(); });
  g.add(body, coil, battery, lamp, ray); scene.add(g, page); return { g, coil, battery, lamp, ray };
};
shot(1, { sfx: ["metal", 0, 0.5], picture: (c, t, d, w, h) => {
  let coil; three(c, "torch", torch, (o, cam) => { coil = o.coil; o.lamp.visible = o.ray.visible = false; o.coil.scale.y = 1 - 0.3 * Math.abs(Math.sin(t * 3));
    fly(cam, t, d, { from: [2.6, 2.2, 6.5], to: [3.4, 1.6, 4.2], look: [0, 1.5, 0], look2: [0, 0.9, 0] }); });
  label(c, "SPRING", 230, 1200, ...spot("torch", coil, 0, 0.25, 0));
} });
shot(2, { picture: (c, t, d, w, h) => three(c, "torch", torch, (o, cam) => { o.lamp.visible = o.ray.visible = t > at("light"); fly(cam, t, d, { from: [1, 2.5, 7], to: [-1, 3.2, 9], look: [0, 2, 0], look2: [0, 3, 0] }); }) });
```
- `three(c, "name", build, update)`: `build(scene, cam)` runs once per name, `update(o, cam)` for every picture. `THREE` is there everywhere. The same name in later shots = the same world with a new camera. Set EVERY movement and `visible` again in every shot. Text and arrows are painted on top with `c` after `three(...)`.
- `studio(scene, {back, floor, sun, sunCol, from, rim, fog: [near, far], size, real})` = background, light, shadows. `back: ["#1f6fc4", "#a9cbf2"]` = glow in the middle. **`real: true` for shiny things**: reflections of a photo studio, film colours. The floor is at y 0.
- `mesh(geometry, "#col", {at, rot, rough, metal, gloss, glow, alpha, both})` = one part: steel `metal: 1, rough: 0.22`, brass `"#d9a441", metal: 1, rough: 0.25`, lacquer or plastic `rough: 0.35, gloss: 1`, rubber `rough: 0.85`.
- `turned([[radius, y], ...], "#col", {cut: 0.42})` = everything round (bottle, tube, pen, cup, bulb, reflector); `cut` opens the front so that the inside can be seen: draw the outside wall up and the inside wall down again. `spring(radius, length, turns, wire)`. `glow(col, size)` = light spot, keep it small and only one per picture. `beam(length, r0, r1, col)` = cone of light going up. `paper(w, h, draw)` = sheet with your drawing. `fly(cam, t, d, {from, to, look, look2, fov})` = soft camera. `spot("name", thing, dx, dy, dz)` = where a thing is on the picture. `label(c, "TEXT", x, y, tx, ty)` = text with a line to a point.
- Everything else with normal three.js: `CapsuleGeometry`, `ExtrudeGeometry` with bevel, `TorusGeometry`. Good things have 5 to 10 small parts, round edges, two or three tones. A single box or ball looks cheap.
- **Small and clever: at most 150 lines for the test, 350 for the whole film.** No own material, texture or light helpers: use the ones above.

## What makes it look good
1. A new shot every 1.2 to 2.5 s, or as STYLE.md says. The camera moves in every shot. Never the same view twice in a row.
2. The spoken word is on the screen as a thing, not as text. Text only for numbers and names, big, inside the middle 80 % of the width, not in the lowest fifth (buttons of the app) .
3. One clear thing per picture, filling half the screen or more. Light from one side, soft shadow, two or three main colours from STYLE.md.
4. Something happens in every shot: falls, opens, grows, breaks, counts up.
5. The first picture alone must make somebody stop.
6. No real logos, no real people, no flags of parties. Numbers only if the user gave them or you say in the chat where they come from.

Check on the sheets: is everything inside the picture, can text be read on a phone, does each picture show its line, is nothing hidden behind the caption?
