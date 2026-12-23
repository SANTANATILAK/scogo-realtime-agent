# Signal · Scogo AI computer-use challenge

[Try the live demo](https://santanatilak.github.io/scogo-realtime-agent/) · [Watch the 32-second walkthrough](https://santanatilak.github.io/scogo-realtime-agent/watch.html) · [Architecture](ARCHITECTURE.md) · [Benchmarks](BENCHMARKS.md)

Signal recognizes a short spoken command, finds a red, green or blue rectangular control in screenshot pixels and clicks its center. On the controlled Chromium page, overlapping screen analysis with speech reduced median time after audio from **532.0 to 362.8 ms** across nine matched pairs. The median including speech was 1.80 s. See the [individual trials](results.json).

## Try it without installing anything

Open the live demo and select **Shuffle targets**. Type **click green** and press **Run command**, or select **Use voice** and say “click the green button.” Repeat with red or blue. The outline and click count show the result. Cancel or shuffle to invalidate a pending command.

The page runs a local pixel detector. Its timer starts with a completed transcript or typed command. Browser voice support depends on device permissions and can use an external speech service. Shared screens and uploaded images are preview-only. Use a screenshot if your mobile browser lacks screen sharing. The page only clicks its own canvas.

## Reproduce the audio experiment

Use Python 3.11 or 3.12 on Linux and FFmpeg with the Flite filter. On Ubuntu, install ffmpeg and fonts-dejavu-core via apt. Run from the repository root.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-browser.txt httpx
python -m playwright install --with-deps chromium
python -m unittest -v test_agent test_web
python browser_run.py
```

Set CHROME_BIN to a local Chromium executable to use an existing installation. The runner uses three generated voices, a streaming PocketSphinx decoder and actual Chromium screenshots and mouse events. It writes results.json. The experiment does not need a microphone or API key. To regenerate the captioned walkthrough from before/after frames and input audio, run the following on Linux with DejaVu Sans installed.

```sh
python browser_run.py --record --n 3
python walkthrough.py
```

## Run on a test desktop

Use a disposable, single-monitor session at 100% scaling. Install system screenshot support and PortAudio first. For Ubuntu X11, install python3-tk, scrot, gnome-screenshot and libportaudio2. Allow microphone and screen capture. Keep sensitive windows closed.

```sh
python -m pip install -r requirements.txt
python agent.py
```

Display one colored target and say “click blue”. Approve the proposed coordinates only if correct. A new utterance invalidates earlier proposals. Move the pointer to the upper-left for PyAutoGUI's fail-safe or press Ctrl+C to exit. To test a single typed instruction without microphone input, run `NO_MIC=1 AGENT_INTENT="click blue" python agent.py` and stop with Ctrl+C. The desktop version requires a fresh matching screen after approval. Animated content may prevent execution.

## Optional model check

For an additional model selection step, start Ollama and use the following in a separate terminal.

```sh
ollama pull qwen2.5vl:3b
export VISION_MODEL=qwen2.5vl:3b
export VISION_BASE_URL=http://localhost:11434/v1
export VISION_API_KEY=local
python agent.py
```

A configured endpoint receives screenshots. Keep credentials out of Git. The [real model test](https://github.com/SANTANATILAK/scogo-realtime-agent/actions/runs/51286618230) passed on one fixture in 81.8 seconds of CPU inference. The local browser benchmark uses no remote model. The optional benchmark.py script makes 21 requests including warm-up, measures capture plus model prediction only, and can incur charges on hosted endpoints.

## Scope

The walkthrough uses generated speech and recorded browser states. A physical microphone and full OS-level click loop still need device testing. This prototype handles a limited vocabulary and distinct colored controls. It does not claim general desktop navigation or guaranteed sub-second response.
