# How Signal turns speech into a click

Signal handles a limited vocabulary of English click commands for labeled controls and red, green and blue rectangles. The central design decision is to locate candidate targets while the user speaks. That moves most of the screen work out of the delay the speaker experiences after finishing a command.

## Controlled browser experiment

1. **Observe.** In browser_run.py, Playwright captures a 1080 × 720 Chromium viewport. One producer replaces a single slot containing the screenshot and candidate centers. It skips analysis when the image is unchanged. It never builds a backlog. Capture is best effort with a 30 Hz target.
2. **Listen.** speech.py feeds 16 kHz mono samples to PocketSphinx in 30 ms blocks. Its English grammar accepts a click, optional article, color and optional “button”, plus stop and cancel. The decoder exposes partial text. Only the final phrase may select a target.
3. **Locate.** vision.py reduces a frame to at most 480 × 320. A channel must exceed the other two by over 62 levels. Four-neighbor connected components are filtered by size and fill ratio. A region must span at least 12 × 7 pixels, fill 65% of its bounds and cover under 60% of the image. Multiple qualifying components of one color produce no target. Coordinates are normalized relative to the captured frame.
4. **Execute.** The runner reads the recognized color, rechecks the screenshot, and sends a Playwright mouse click to the measured center. A subsequent page read verifies the color and counter. The expected color is only an assertion. No DOM lookup supplies click coordinates. The runner stops on a mismatch.

The sequential control performs the same analysis after recognition. Both modes use the same speech model, geometry, screenshot check and browser. Browser automation drives only the local test page.

## Desktop adapter

The Python desktop agent runs observation, listening, inference and execution as separate asyncio tasks. It uses a single screenshot slot, a capacity-one action queue and up to 32 cached predictions keyed by frame digest and intent. The desktop path locates the requested color or text after the transcript arrives. It does not precompute all three colors like the browser experiment.

Speech onset increments a revision, clears the old intent and cancels in-flight prediction. A new final phrase increments it again. Every proposal carries the original revision. The agent checks it before and after approval and after recapture. Moving the pointer to the upper-left activates the PyAutoGUI fail-safe. Ctrl+C stops the process.

For a non-color command the agent runs Tesseract locally on a grayscale screenshot. It groups words by detected line and requires a unique exact match with every word scoring at least 65. The proposed point is the center of that line. A text line can also be a heading or decorative label, so approval remains necessary. One worker at a time may enter the OCR process. Text commands use this path even with a model configured.

By default the adapter uses local color detection for color commands. If VISION_MODEL is set, the adapter sends the screenshot and command to the configured endpoint once per uncached request. A structured answer must agree with the requested color before local geometry can propose a click. The HTTP client reuses connections. This path waits for a complete answer and does not stream model tokens. Cancellation may leave work running on a remote server.

## Public demo and limits

The standalone web page uses browser speech recognition or typed commands and a JavaScript pixel mask on the canvas. It rechecks the target location and a command version before dispatching a canvas event. Editing, cancellation and shuffling invalidate pending actions. A generation counter rejects old voice callbacks. The four trial controls are resolved by visible button text and checked again before dispatch. The charts show saved measurements from results.json. Other screen captures are preview-only. Use the Python runner for reproducible speech measurements.

The detector cannot reliably distinguish every real button from a decorative region. Similar colors, scaling, multiple displays and dynamic content can cause misses or rejected actions. Exact screen checks can reject harmless changes. A change between final capture and click is still possible. The grammar may mishear out-of-vocabulary speech or a correction inside a phrase. Keep desktop confirmation enabled and use a disposable test session.


## Audio input and navigation

The desktop recorder reads 480 signed 16-bit samples per block from PortAudio. The expanded grammar recognizes 14 click phrases and 13 navigation phrases. A fixed mapping supplies the keystroke or wheel movement. The agent checks the recognized instruction again before approval. Model output cannot supply a free-form keyboard command. A newly detected utterance advances the revision and invalidates pending work.

The native editor check uses a PulseAudio null sink and its monitor as a virtual input. Audio travels through PortAudio and the production listen loop. A Tk text widget in Xvfb reports its cursor and scroll position. Only the fixture accepts approval automatically. A blinking caret can change the screenshot between proposal and execution. For navigation, the agent waits up to 750 ms for the exact approved frame to return. A new instruction or persistent difference rejects the proposal. Clicks never retry after a mismatch.

The optional model sees a scaled color preview. Local geometry still uses the original captured frame representation. Interactive prediction expires after three seconds. Direct model benchmarks wait for the response independently. A timeout cancels the local wait and never authorizes an action.

The public page confines dictation to a textarea, keeps up to 30 undo states in memory and exports plain text only on an explicit download. Its four-second level check uses Web Audio without saving a recording. Browser recognition is separate and may use a network service.
