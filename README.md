# Entertain Time: video queue and maker

Hindi storyteller Shorts about old Bollywood for the YouTube channel एंटरटेन टाइम (channel id `UChh9Wvx6RdkfbbWqqSG72bA`).

- `videos/`: finished mp4 files. Public address: `https://raw.githubusercontent.com/mudit-lgtm/entertain-time-videos/main/videos/<file>`
- `queue.json`: the videos with title, description and tags. `status` is `waiting`, `hold`, or `scheduled` for those sent before `autopost/` existed.
- `credits.md`: photo credits (linked from every description). `titles.txt`: titles and credits per video.
- `maker/`: the code that draws the videos.

## Uploading

The uploading tool is called **My uploader**. It uploads and schedules the owner's own videos on their own YouTube channels. [Privacy policy](https://github.com/mudit-lgtm/entertain-time-videos/blob/main/autopost/PRIVACY.md) · [Terms](https://github.com/mudit-lgtm/entertain-time-videos/blob/main/autopost/TERMS.md)

**Do not upload to YouTube from a chat, and do not use Windsor.ai for it.** Uploads are done only by `autopost/`, which runs on GitHub once a day, takes the videos of `queue.json` in the order of the number in the file name, and schedules them. A second uploader would post videos twice. Setup and daily use: `autopost/README.md`.

One folder and one queue per channel. Never put a video in another channel's folder or queue.

| Channel | Videos | Queue |
| --- | --- | --- |
| Entertain Time | `videos/` | `queue.json` |
| Hacked | `hacked/` | `hacked/queue.json` |
| Tongue Twister | `tongue-twister/` | `tongue-twister/queue.json` |

To add a video: push the mp4 first, then add its entry to the queue with `"status": "waiting"`. The number in the file name is the number shown in the video. To hold a video back, set `"status": "hold"`.

## Making a video

1. Pick a story not already in `queue.json`. Check it with at least two independent sources. Say "कहते हैं" or "रिपोर्ट्स के मुताबिक" for anything disputed. No lyrics, no claims about private lives beyond what the person said themselves, nothing about suicide or crime.
2. Write 700 to 860 characters of Hindi: hook in the first line, short sentences, one twist, a closing question.
3. Voice: Speko `audio_synthesize`, voice `Charon`, `constraints.allowedProviders.tts: ["google-tts:gemini-3.8-flash-lite-tts"]`, language `hi`, instructions: "Speak as a warm, intimate Hindi radio storyteller. Unhurried, with natural pauses, quiet suspense and a gentle smile. Conversational, never like a news reader." Never imitate a real person's voice.
4. Transcribe with `audio_transcribe` (`language: hi`, `word_timestamps: true`). Save the wav as `maker/audio/vN.wav` and `[[text,start_ms,end_ms],...]` as `maker/words/vN.json`. Correct misheard words against the script.
5. Add `V[N]` to `maker/data.py` (name, palette, beats: anchor words in order, big lines, small line, "", background kind) and `P[N]` to `maker/pics.py` (one photo key per beat, same count as beats).
6. Photos: only objects and places from Wikimedia Commons, listed with author and licence in `maker/dl.py`. No photos of actors or other real people, no flowers behind actresses' names. Avoid keys maratha, clap, ghung2, gramo1, gramo2, rose1, rose2.
7. In `maker/`: `python3 render.py N s` draws a preview strip `out/sN.png`; look at it. `python3 render.py N` renders `out/NN-name.mp4`. Needs ffmpeg and `pip install opencv-python-headless cairocffi numpy pillow` (Pillow with Raqm).
8. Look at a few frames, copy the mp4 to `videos/`, add title (max 100 characters, Hinglish in English letters | Hindi #shorts), description, tags and credits, append to `queue.json`, commit and push.

Vary subjects, openings and look, so that videos do not read as mass-produced.
