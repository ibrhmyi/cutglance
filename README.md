# Cutglance

A stranger watches your demo. See where they got lost and the 45 seconds worth keeping.

Cutglance is a free, MIT-licensed Agent Skill for a vision-capable agent such as Codex on GPT-6.3 Astra. Run it from a project where your agent can read local files and write beside the recording.

~~~sh
DISABLE_TELEMETRY=1 npx skills add ibrhmyi/cutglance
~~~

Choose your agent in the installer. Open a fresh agent session in that directory and try this prompt.

> Review my demo video ./launch.mp4

[Watch the 44-second cut](https://github.com/ibrhmyi/cutglance/raw/main/launch/cut.mp4) · [See how we tested it](REPORT.md)

To try the interactive review offline, right-click [the sample report](https://github.com/ibrhmyi/cutglance/raw/refs/heads/main/docs/report.html?download=1), choose **Save link as**, and open the saved `report.html` in your browser. The recording is embedded.

## What you get

- **report.html** opens offline. Click a note or timeline mark to seek. Toggle picks and use **Play this cut** to preview the sequence with captions. These controls affect the current preview. The exported file has the initial picks and its own zooms.
- **notes.md** contains timestamped observations, evidence, suggested edits, captions and source ranges.
- **cut.mp4** is a fresh H.264 1920×1080 edit with burned-in captions, source sound when present and close-ups from screen changes. With no supported highlights, you get the review files and an explanation.

The agent reads the skill, runs local Python scripts, looks at contact sheets and writes structured notes. FFmpeg measures screen changes, freezes, silence and sustained loudness. Python checks each timestamp against the sampled frames and measured intervals, requires an evidence anchor and discards malformed notes. The agent judges what that evidence means.

## What goes to the model

Your agent processes your prompt, file paths and tool output as usual. The skill asks it to read up to 60 timestamped 640×360 frames on JPEG sheets, a JSON summary (duration, trim and audio flags, frame times, change amounts, boxes and detected intervals), and available timed text. Its notes and validation results are part of the session. Any of those can reveal sensitive content. The scripts make no network requests and collect no telemetry. They provide no raw audio or video to a model. Your agent's own data handling and usage limits apply.

Processing uses the filesystem where the agent runs. For on-device privacy use a local agent. The offline HTML contains a playable 720p preview, including sound when present. Share it like the original recording. The private .cutglance-* directory beside the source contains working files including frames, text and notes. Remove it when finished.

## Requirements and limits

- Python 3.9+ with the standard library, FFmpeg and ffprobe on PATH. Use a build with libx264, drawtext, a usable font, freezedetect, silencedetect and ebur128. The installer uses Node.js and npm (tested on Node 22.22). The review itself needs no Node runtime, keys, server or subscription beyond your agent.
- Use a seekable video of at least half a second. The first five minutes are analyzed and available in the report. Use separate folders for recordings to avoid output name collisions. Outputs require a writable filesystem supporting hard links.
- The scanner tries the first embedded text subtitle track. For speech recognition, optionally set CUTGLANCE_WHISPER_MODEL to a local model file if whisper-cli from whisper.cpp is already on PATH. Otherwise the review proceeds without a transcript. A loud mix is a clue about masking. The skill cannot isolate the voice.
- Sampling at two frames per second before selection can miss quick clicks and tiny changes. Legibility depends on preview size. Evidence checks use text heuristics and cannot verify the truth of a visual claim. Short footage or close picks shorten the edit. Cuts can interrupt speech and crops can hide context. Check before sharing.
- Tested in Devin with GPT-6.3 Astra (Preview). The public installer was verified for Codex, Claude Code and Cursor. Agent execution in those three hosts remains unverified.

## Development

Run the same tests as CI with `python3 -m unittest discover -s tests -v`. The installable directory is [skills/cutglance](skills/cutglance). See [decisions](DECISIONS.md) for the documentation and tradeoffs.
