---
name: clone-short
description: Clones the STYLE of any viral Short (never its story) and builds a new Short with pure code - study a reference video, write STYLE.md, ideas, script, 10 second test, full MP4 with sound. Use it when the user gives a reference video, says "clone this Short", asks for a new Short, or wants a style saved.
---

# Clone Short

You turn one reference Short into a style file, then make new Shorts in that style. Everything is drawn and mixed by code on this computer. No image AI, no video AI, no downloads of pictures.
`S` = the folder of this skill. Run everything from the project folder: `python S/short.py ...`

How to talk: short plain messages, for someone who never coded. Never show code. One question at a time. Say what you could not check (you cannot hear sound).

**Never open the files in `engine/` or `short.py`**: they are very long and use up the free limit. Everything you need is in BLOCK.md, TOON.md or FREE.md. Read each guide once, do not read a file twice.

## Which step?
- a video file in the folder and no STYLE.md -> Step 1
- STYLE.md exists, no idea chosen -> Step 2
- idea chosen -> Step 3
- "build it" -> Step 4, then stop and show the test. "full Short" -> Step 5
- "add a voice" -> Step 6. "save this style" -> Step 7

If `python` is missing, tell the user in one line and ask before you install it (`winget install Python.Python.3.12` on Windows, `brew install python` on a Mac). short.py gets its other small parts by itself.

## Step 1 - study the reference
`python S/short.py study reference.mp4` measures the cuts and colours and makes three pictures in `style/`. **Open all three pictures and look at them.** Then write `STYLE.md` (about 40 short lines):
1. Kind: what sort of Short this is, in one sentence
2. Look: people (skin colour, hair, eyes, outline, clothes), places, light, time of day, exact colours as #hex
3. Pictures: average shot length, close / medium / wide share, how the camera moves, close-ups of things
4. First 3 seconds: what happens and why people stay
5. Story formula: the steps of the story in general words. Use the title the user gave you. You cannot hear the video: a Short with fast pictures and no text on screen almost always has a narrator, so never write "no dialogue" or "silent"
6. Text and captions: size, place, colour. Sound: what kind of music and effects would fit (you cannot hear it: say it is a guess)
7. **Never copy**: write down the hero, story, names, logo and footage of this channel, so that nobody uses them
8. Engine: `BLOCK` if it shows 3D people made of blocks (big square heads), `TOON` if it shows drawn cartoon people in a town, otherwise `FREE`. Stick people with thin black arms and legs = engine `TOON` with `"look": "stick"` in story.json: read STICK.md before TOON.md

Copy the style, never the story, the hero, the name, the pictures or the music of the channel.
Then tell the user in 5 short lines what makes this Short work, and ask if you should give five ideas. If you do not know the title of the reference, ask for it in the same message.

## Step 2 - five ideas
Five numbered ideas, one line each, own stories in the same formula, for an American audience unless the user says something else. Under 20 words each. Each must be easy to draw and have a reason why it matters to somebody. The ideas must have the same basic idea as the reference (a reference about a town with a strange law -> five other strange laws; "how X was invented" -> five other things). With engine BLOCK every idea is one small impossible thing that happens to a kid ("Last night my echo moved out"): a child understands it in 3 seconds, you can SEE it, and there is a real feeling behind it. With engine TOON every idea is: "In this town, it's illegal to X" + who gets hurt by the law. X = something everybody does every day, harmless, that you can SEE. Ask only: which number?

## Step 3 - script
About 2.6 words per second (45 s = 115 to 125 words, count them). A narrator tells it to the viewer as "you", present tense. With engine TOON also 2 or 3 short lines by other people (`COP: ...`).
With engine BLOCK read "The story" in BLOCK.md now, answer its four questions for yourself, then write the 13 lines in that order: 95 to 120 words, the kid tells it in past tense, at most 14 words a line. Then stop: the part below is for the other engines.
With engine TOON use exactly this order, one part after the other:
1. Crime: "you" do the ordinary thing, somebody shouts at once (first 4 seconds)
2. Law: one line, with a strange exact number ("ninety days in jail")
3. Strange life: 3 funny pictures of how a shop, the school, the television live with this law
4. Secret: you find a photo, a letter or a box that shows why the law exists
5. Why: long ago somebody was hurt or lost. Pain, not evil. It must explain THIS law
6. Brave thing: you do it on purpose in front of everybody. One person joins, then ten, then the whole town
7. Last line: a question about the viewer's own life
With engine FREE follow the story formula in STYLE.md. "How it works" style: only the narrator, no other people. The biggest problem first, then a chain: problem -> the part that fixes it -> the new problem this makes -> the next part (3 or 4 parts, real and true), then the whole thing works, then the last line leads back to the first picture. Choose things made of few simple shapes.
Mix short and longer sentences and join them with so, but, and, because: it must sound like one person telling a story, not a list. Every sentence is something you can draw. No hello, no title.
Before you show it, read it once as a stranger: is it clear what happened and why? Show only the script and ask if it is good. Save it as `script.txt` too: only the spoken words, one line per script line, no names in front.

## Step 4 - a 10 second test
Read ONE guide now: `S/BLOCK.md` and `S/example/block_scenes.js` with engine BLOCK, `S/TOON.md` with engine TOON, `S/FREE.md` with engine FREE (`example/scenes.js` belongs to TOON). Write `story.json` with only the first lines of the script (about 10 seconds) and `"out": "test.mp4"`, and `scenes.js` with the shots of these lines. Then
`python S/short.py setup` (once), `timing`, `stills`. **Look at every `work/sheet_*.jpg`** and repair what is wrong: heads cut off, wrong place or time, two people in the same colour, a word that is not shown. With engine BLOCK also ask: is the head complete, is there light on the face, does every shot go on where the last one stopped? The line `problem: ... jumps` shows where it does not. **One look, one repair, then** `render --budget 90` until it says ALL READY, and `finish`. The test is there to be quick: small faults are fine, the user tells you what to change. A shot that is still wrong after one repair: replace it with a simple one (one person medium, or a `thing` close-up) and go on.
Give the user `test.mp4` and ask: what should I change?

## Step 5 - the full Short
If there is no voice file yet, ask once: "Put your voice into this folder as voice.mp3, or say: no voice." With a voice file do Step 6 and this step together.
Put all lines into story.json, give `out` a real name, write all shots. `timing`, `stills`, look at every sheet once, fix all ERROR and problem lines in one go, look again (2 rounds, 3 at most). Then `render --budget 90`, the same command again until it says ALL READY, then `finish`. Take 8 frames of the MP4 with ffmpeg, look at them, give the user the file.
Fixes later: change only the shots that are wrong. render draws only changed shots again.

## The director's note (this makes the difference)
The user tells you how the film must look and move, in plain words: contrast, shadows, outline, camera, feeling. This can come before the test or after it. A note is an order, not an idea:
1. Write it into STYLE.md under "Director's note", one line per point, in the user's words.
2. Turn EVERY line into something you change. With engine BLOCK: contrast, shadows, outline, colours -> `"picture"` in story.json (see BLOCK.md). Camera -> the `cam` of each shot and where people stand. Feeling -> `time`, pose, face, size. With the other engines: light, colours and `cam` of each shot.
3. `stills`, look at every sheet and hold it against the note, line by line. Repair what does not follow it.
4. Answer with one short line per point: what you changed. If you cannot do a point, say so plainly.
If the user only says "it does not look good", ask one question: "What is wrong: light, shadows, outline, camera or story?" The note stays valid for every later Short with this style.

## Step 6 - voice
Own voice or any voice tool (for example ElevenLabs: paste `script.txt`, pick a voice, Generate, Download): the file goes into the folder as `voice.mp3`, one file with all lines in the order of the script. Put `"voice": "voice.mp3", "captions": true` into story.json, then `timing`, read the table (a line marked `<-- check` needs `"line_start": {"7": 21.4}`), `stills`, `render`, `finish`.

## If the free limit is reached
The model stops with "Free usage limit reached". Nothing is lost: every finished file stays in the folder. The user can wait and then write "continue", or go on without this app: `python S/short.py chat` writes `for-chat.md`, one file with everything a free web chat needs to write the missing scenes. The code from the chat goes into the file that the command names, and `python S/short.py make` builds the whole film without any AI.
To save the limit: finish the 10 second test before the full Short, write all scenes in one go, look at the sheets once.

## Step 7 - save the style
Write `.opencode/skills/<style-name>/SKILL.md`: frontmatter with `name` (small letters, same as the folder) and `description`, then STYLE.md, every fix the user asked for as a rule, the working `story.json` settings, and 3 of the best shots of scenes.js as examples. It must say that it builds with the clone-short skill. Next time one line is enough: "Make a new Short with <style-name>".

## Always
- Title for the upload: curious and true. Description: "Animated, fictional story". Promise no views and no income.
- 9:16, `"height": 1080`, unless the user says something else.
