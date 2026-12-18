# Garaad's recorded English voice

The app plays a recording for any English sentence listed in `lines.json`, and the phone's own voice for everything else. With no recordings it talks exactly as before.

`script.csv` lists every English line the app speaks that can be recorded (2,804 lines):

| priority | what | lines |
| --- | --- | --- |
| 1 | praise, try again, hints, showing the answer | 65 |
| 2 | game instructions and questions | 108 |
| 3 | words and numbers said on their own (picture words, colours, shapes, 0–20, tens) | 158 |
| 4 | "Find the …" and "That is the …" for every picture word, colour, shape and number | 273 |
| 5 | the game lines children hear most (counting, sizes, days, animal sounds, greetings), more words, numbers 0–100, days and months | 1,405 |
| 6 | the next most common game lines | 795 |

Priorities 5 and 6 come from playing every voiced game many times in a test browser and counting how often each sentence is said. With 1–5 recorded, about 80% of what a child hears is your voice; with 1–6, about 86%.

The child's name is not spoken (it shows on screen), so greetings like "Hi! Tap start for today's practice." are recorded. A list such as "1, 2, 3" or "Monday, Tuesday" plays the recorded word for each item.

Rarer lines built from numbers or answers on the fly (for example "7 plus 5 is 12") stay with the phone's voice. A line can mix the two: in "Correct! 7 plus 5 is 12." the recorded "Correct!" plays, then the phone says the rest.

## Making the clips with ElevenLabs (automatic)

1. In GitHub, open **Settings › Secrets and variables › Actions**. Add the secret `ELEVENLABS_API_KEY` (ElevenLabs › Developers › API keys) and the variable `ELEVENLABS_VOICE_ID` (ElevenLabs › Voices › your voice › copy ID).
2. Open **Actions › English voice › Run workflow**. Choose the priority (start with 1) and run.
3. It opens a pull request with the new clips. Download **english-voice-clips** from the run to listen, then merge. The app uses them straight away.

Optional variables: `ELEVENLABS_SPEED` (default 0.9, lower is slower), `ELEVENLABS_MODEL` (default `eleven_v4`), `ELEVENLABS_STABILITY`, `ELEVENLABS_SIMILARITY`.

## Making clips by hand

Generate a line in ElevenLabs, download it as mp3, and name it with its `id` from `script.csv` (for example `not-quite-try-again.mp3`). Upload it to this folder on GitHub. The list rebuilds itself after each upload.

To redo a clip, upload a new file with the same name, or delete it and run the workflow again. Clip names carry a version, so phones pick up the new take.
