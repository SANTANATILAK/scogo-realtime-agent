# Scogo Realtime Agent

[Browser demo](https://santanatilak.github.io/scogo-realtime-agent/) — GitHub Pages deployment; browser sandbox, not remote desktop control.

## Browser demo
Desktop screen preview, mobile screenshot upload, voice recognition where supported, latest-intent cancellation, layout-version rejection and synthetic timing comparison. Browser inference is simulated.

## Local desktop adapter
Python 3.10+, desktop session, screenshot permissions and an OpenAI-compatible vision endpoint required.
```sh
pip install -r requirements.txt
export VISION_BASE_URL=https://YOUR_PROVIDER/v1
export VISION_MODEL=YOUR_VISION_MODEL
export VISION_API_KEY=YOUR_KEY
export AGENT_INTENT="Click the blue button"
python agent.py
```
Only use a test desktop without sensitive information. Screenshots are sent to your configured provider. Credentials remain local. Explicit confirmation and fresh screenshot validation precede each click. Move mouse to upper-left for PyAutoGUI fail-safe.

The local adapter uses a single latest-frame slot, persistent HTTP client, bounded action queue, cancellation support and a bounded exact-frame inference cache. It supports click proposals only; voice is not yet wired into the desktop adapter. Capture rate is best effort, not guaranteed 30 FPS. Strict screen equality may reject valid clicks. Confirmation latency is included in execution measurements.

## Benchmark status
Browser comparison uses artificial model delays and is not evidence of real model speed. The local adapter prints measured inference and execution latency when run with a real endpoint. Real model testing, fair baseline comparison, continuous voice integration and verified sub-second performance remain outstanding. No claim of meeting the challenge target is made.
