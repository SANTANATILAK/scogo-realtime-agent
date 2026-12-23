# Signal · Scogo AI computer-use challenge

[Try the live demo](https://santanatilak.github.io/scogo-realtime-agent/) · [Watch the 32-second walkthrough](https://santanatilak.github.io/scogo-realtime-agent/watch.html) · [Architecture](ARCHITECTURE.md) · [Benchmarks](BENCHMARKS.md)

Signal recognizes short English commands, locates text labels and colored controls in screenshots, and navigates a desktop with the keyboard and mouse.

[Check your microphone](https://santanatilak.github.io/scogo-realtime-agent/#testMic) · Select **Check microphone**, allow audio and speak for four seconds. This meter runs locally and releases its stream afterward. It measures sound level only. Use **Use voice** separately for transcription. Browser speech services may process audio remotely.

**Native desktop test** · [See the recorded GitHub Actions output](https://github.com/SANTANATILAK/scogo-realtime-agent/actions/runs/51290111958). A Linux application received three OS mouse clicks on Search, Settings and Next, 440–494 ms after the generated audio ended. The test used an isolated X11 display and automated consent. Human approval time is excluded.

**Original color experiment** · On the controlled Chromium page, overlapping screen analysis with speech reduced median time after audio from **532.0 to 362.8 ms** across nine matched pairs. The median including speech was 1.80 s. See the [individual trials](results.json) and the [slower follow-up run](BENCHMARKS.md#browser-and-model-follow-up).

## Try it without installing anything

Try a short notes task using one command at a time. Use **Use voice** for each phrase or type the phrase and select **Run command**.

1. Say “type meeting notes” and then “new line”.
2. Say “type share the results” and try “undo”.
3. Select **Download notes** to save the text. Refreshing clears the note. Text entry is confined to this page.

Open the live demo and select **Shuffle targets**. Type **click green** and press **Run command**, or select **Use voice** and say “click the green button.” Repeat with red or blue. The outline and click count show the result. Cancel or shuffle to invalidate a pending command.

Try **click next** to advance through the nine recorded benchmark pairs. **Click settings** opens the timing options. Select a window and use **click reports** to return. **Click back** steps to the previous trial. These four commands resolve visible page controls by accessible text. Desktop label recognition uses OCR.

The page runs a local pixel detector for colors. Its timer starts with a completed transcript or typed command. Browser voice support depends on device permissions and can use an external speech service. Shared screens and uploaded images are preview-only. Use a screenshot if your mobile browser lacks screen sharing. The page only clicks its own canvas.

## Reproduce the audio experiment

Use Python 3.11 or 3.12 on Linux and FFmpeg with the Flite filter. On Ubuntu, install ffmpeg and fonts-dejavu-core via apt. Run from the repository root.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-browser.txt httpx
python -m playwright install --with-deps chromium
python -m unittest -v test_agent test_navigation test_web
python browser_run.py
```

Set CHROME_BIN to a local Chromium executable to use an existing installation. The runner uses three generated voices, a streaming PocketSphinx decoder and actual Chromium screenshots and mouse events. It writes results.json. The experiment does not need a microphone or API key. To regenerate the captioned walkthrough from before/after frames and input audio, run the following on Linux with DejaVu Sans installed.

```sh
python browser_run.py --record --n 3
python walkthrough.py
```

## Run on a test desktop

Use a disposable, single-monitor session at 100% scaling. Install system screenshot support and PortAudio first. For Ubuntu X11, install python3-tk, scrot, gnome-screenshot and libportaudio2. For text recognition, install tesseract-ocr and tesseract-ocr-eng and put tesseract on the system path. Allow microphone and screen capture. Keep sensitive windows closed.

```sh
python -m pip install -r requirements.txt
python agent.py
```

Try “click settings” with one clearly visible Settings button. The desktop speech vocabulary covers search, settings, back, next, open, save, close, refresh, profile, reports, new project and the three colors. Run `python check_voice.py` to exercise all 27 generated phrases, including the navigation commands below. Typed instructions also support other short English labels, e.g. `NO_MIC=1 AGENT_INTENT="click Task List" python agent.py`. The agent looks for a unique complete line of text. Check that the proposed coordinates refer to the right control before approving.

Display one colored target and say “click blue”. Approve the proposed coordinates only if correct. A new utterance invalidates earlier proposals. Move the pointer to the upper-left for PyAutoGUI's fail-safe or press Ctrl+C to exit. To test a single typed instruction without microphone input, run `NO_MIC=1 AGENT_INTENT="click blue" python agent.py` and stop with Ctrl+C. The desktop version requires a fresh matching screen after approval. Animated content may prevent execution.

### Navigation commands

| Task | Voice or typed command |
| --- | --- |
| Move the caret | move left, move right, move up, move down |
| Move between fields | next field, previous field |
| Move within a document | page up, page down, go to top, go to bottom |
| Scroll beneath the pointer | scroll up, scroll down |
| Dismiss a panel | press escape |

Focus a disposable application before testing. Every desktop action requires approval. Commands operate on the currently focused window or the current pointer position, which may change when a modal dialog opens. Avoid using sensitive applications. For a specific input set SIGNAL_INPUT to the microphone name listed by `python -m sounddevice`.

## Optional model check

For an additional model selection step, start Ollama and use the following in a separate terminal.

```sh
ollama pull qwen2.5vl:3b
export VISION_MODEL=qwen2.5vl:3b
export VISION_BASE_URL=http://localhost:11434/v1
export VISION_API_KEY=local
python agent.py
```

A configured endpoint receives screenshots for model requests. Color requests send a preview with a maximum edge of 196 pixels. The interactive agent drops proposals after three seconds. Leave VISION_MODEL unset on a slow CPU to keep the local path responsive. Keep credentials out of Git. The [real model test](https://github.com/SANTANATILAK/scogo-realtime-agent/actions/runs/51286618230) passed on one fixture in 81.8 seconds of CPU inference. The local browser benchmark uses no remote model. The optional benchmark.py script makes 21 requests including warm-up, measures capture plus model prediction only, and can incur charges on hosted endpoints.

## Scope

The walkthrough uses generated speech and recorded browser states. The native input test uses an isolated Linux desktop. A physical microphone and manual approval still need device testing. This prototype uses a fixed spoken vocabulary. Desktop keyboard input is limited to the listed navigation actions. It does not claim general desktop navigation or guaranteed sub-second response.
