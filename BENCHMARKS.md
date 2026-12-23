# Voice-to-click measurements

## Native desktop text commands

[Linux desktop run](https://github.com/SANTANATILAK/scogo-realtime-agent/actions/runs/51290111958) · Python 3.11, 960 × 640 Xvfb display, Tk buttons, PocketSphinx, Tesseract and PyAutoGUI. The test streamed synthesized speech, captured actual display pixels through Pillow, checked the fresh frame and sent native pointer events. A separate Tk process confirmed the button that received each click. The test replaced the interactive approval dialog with an automatic yes inside the fixture only.

| Button | Inference | End of audio to application receipt |
|---|---:|---:|
| Search | 88 ms | 440 ms |
| Settings | 86 ms | 445 ms |
| Next | 90 ms | 494 ms |

The three trials give a median of 445 ms. [An earlier run](https://github.com/SANTANATILAK/scogo-realtime-agent/actions/runs/51289891357) took 498, 481 and 526 ms respectively. These observations cover one generated voice, one layout and no human approval time. They do not measure arbitrary desktop tasks. The OCR unit tests also check duplicate labels, a moved multiword label, low confidence and unsupported compound commands.

## Original paired browser experiment

**Result.** Overlapping screen analysis with speech reduced the median delay after the audio ended by 169.2 ms (31.8%). All 18 browser clicks reached the requested target. The sub-second target was met after the end of generated audio in these trials. Speaking time alone exceeded a second.

| Measurement | Sequential | Overlapped |
|---|---:|---:|
| Correct clicks | 9/9 | 9/9 |
| Median from end of input audio | 532.0 ms | 362.8 ms |
| Slowest from end of input audio | 601.7 ms | 488.1 ms |
| Median from final transcript | 240.3 ms | 93.1 ms |
| Median from audio start | 1,967.0 ms | 1,797.8 ms |
| Slowest from audio start | 2,073.8 ms | 1,949.7 ms |
| Under 1 s from end of audio | 9/9 | 9/9 |
| Under 1 s from start of audio | 0/9 | 0/9 |

## Method

Run python browser_run.py after the [setup](README.md). The [raw data](results.json) comes from a Linux sandbox running Python 3.12, Chromium 158.0.8127.0 and PocketSphinx 5.0.4. FFmpeg Flite generated “click the [color] button” with three voices (slt, kal, rms) and three colors. Each pair reused its audio and layout. The target order rotated between pairs and the first mode alternated. This small fixed set does not measure generalization to unseen screens, accents or noise.

The runner delivered audio at real-time cadence. The main timer starts at the scheduled end of the generated PCM, including any silence in the clip, and ends when the mouse call returns. It includes speech endpoint detection, remaining recognition, any pending vision work and a fresh screenshot check. The onset timer starts after the 300 ms silence prefix. The final-transcript timer excludes speech processing. Page verification happens after timing. Browser launch, model initialization, audio generation, human approval and microphone hardware are outside these measurements.

The sequential mode captures and locates all controls after the transcript. The overlapped mode captures during listening and reuses positions when pixels match. Both perform the same last screenshot check. The comparison bundles scheduling and unchanged-frame reuse. It does not isolate the effect of either technique alone.

[An earlier pilot](pilot.json) rotated the layout on every trial and recomputed unchanged frames. It recorded a 3,859.5 ms sequential outlier. Those timings are kept separately because the protocol changed. [Three walkthrough trials](takes.json) were also separate. The video pairs recorded before/after frames with their source audio and holds results for reading.

## Optional vision-language model

[GitHub Actions run 51286618230](https://github.com/SANTANATILAK/scogo-realtime-agent/actions/runs/51286618230) exercised Qwen2.5-VL 3B with Ollama on a CPU runner. It returned a valid selection and local geometry placed the point at (0.314, 0.334) on a 640 × 480 test image. One inference took **81,777 ms**. An earlier 92,169 ms attempt returned invalid coordinate arrays. The corrected test verifies grounding on one generated rectangle. It does not click a desktop or establish a general speedup for Qwen.

The small browser experiment supports a result for constrained local commands. It cannot establish sub-second arbitrary computer use. A next evaluation would vary noise, target size and location independently, include negative commands, and measure hardware microphone and desktop approval delays separately.

## Expanded desktop checks

[Editor test with a virtual microphone](https://github.com/SANTANATILAK/scogo-realtime-agent/actions/runs/51292405317) used a PulseAudio monitor, the real PortAudio input loop and a native Tk editor. The fixture generated one phrase per action. It automatically approved only the exact expected navigation request, then checked the application's cursor or viewport position.

| Command | Observed effect | Delay after nominal audio end |
|---|---|---:|
| Move right | Cursor advanced one character | 279 ms |
| Move down | Cursor advanced one line | 388 ms |
| Page down | Viewport moved down | 391 ms |
| Page up | Viewport returned to the top | 623 ms |

The median was 389.5 ms. Timing starts just before feeding PCM to pacat, subtracts the duration of the generated samples and ends on receipt of the editor event. This includes audio buffering and scheduling. It excludes the time to speak, physical microphone hardware and human approval. An initial page-up attempt was rejected after a frame change. Navigation now waits briefly for an identical frame to return.

The [concurrent desktop OCR rerun](https://github.com/SANTANATILAK/scogo-realtime-agent/actions/runs/51292405366) delivered all three actions at 460, 467 and 515 ms after audio. Local isolated phrase checks recognized all 27 generated commands with one synthetic voice. No accuracy claim is made for unfamiliar accents or background noise.

## Browser and model follow-up

A [three-pair recheck](browser-recheck.json) on the expanded page reached all six targets. Median end-of-audio times were 797.4 ms sequential and 827.6 ms overlapped, with a 5,397.1 ms outlier in the latter. The earlier gain did not reproduce on this run. Two of three trials per mode finished under a second. The exact cause of the outlier is unknown. The runner now stops the background capture before final screen validation to reduce contention. Subsequent CI runs publish fresh timings as an artifact. The page shows the original recorded nine pairs.

The [reduced preview test](https://github.com/SANTANATILAK/scogo-realtime-agent/actions/runs/51292088737) took 81,754 ms for Qwen on CPU. Reducing the input did not establish a meaningful speedup. Use the local detector for interactive tasks. The three-second timeout discards slow proposals and does not make the model faster.
