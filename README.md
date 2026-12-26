# Entertain Time: video queue and maker

Hindi storyteller Shorts about old Bollywood for the YouTube channel एंटरटेन टाइम (channel id `UChh9Wvx6RdkfbbWqqSG72bA`).

- `videos/`: finished mp4 files. Public address: `https://raw.githubusercontent.com/mudit-lgtm/entertain-time-videos/main/videos/<file>`
- `queue.json`: upload order and state. `status` is `waiting` or `scheduled`. Update `status`, `video_id` and `publish_at` after each upload, then commit and push.
- `credits.md`: photo credits (linked from every description). `titles.txt`: titles and credits per video.
- `maker/`: the code that draws the videos.

## Uploading

Windsor.ai `youtube` connector, account whose channel is `UChh9Wvx6RdkfbbWqqSG72bA`, action `upload_video` with `privacy_status: private`, `made_for_kids: false`, `category_id: "24"`, `publish_at`, plus title, description and tags from `queue.json`. If `playlist` is set, call `add_video_to_playlist` afterwards.

Publish slots: 13:00 and 19:30 IST, one video per slot. Take the earliest free slot at least 45 minutes ahead. The free Windsor plan allows 1 upload a day (resets 13:30 IST in winter); a paid plan allows up to 100.
Never upload a file twice: check `queue.json` and the Windsor action history first.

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
