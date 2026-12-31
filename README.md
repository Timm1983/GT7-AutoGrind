# GT7-AutoGrind
Automated credit farming for Gran Turismo 7 using Chiaki-ng or PS Remote Play, computer vision and Python.

## Windows input test

Map the arrow keys to the D-pad and Enter to Cross in Chiaki-ng. In GT7,
assign acceleration to D-pad up and steering to D-pad left/right.
Start a time trial, run `Start.cmd`, select **1** and focus the stream within
six seconds. Expect two seconds of throttle.
Hold F12 to stop. Verify Enter separately in a menu before recording.

See [Anleitung.txt](Anleitung.txt) for calibration and supervised testing.

## Direct start without a profile

Highlight Start in the loaded Daytona race. Run Start.cmd and press Enter
four times for mode 4, 30 laps, one race and a 12 s launch delay.
Match the lap count to GT7. The timer estimates each race from throttle onset
using `first_lap_s + (laps - 1) * lap_s + buffer_s` in config.json.
At 30 laps this gives 110 + 29 × 102 + 52 = 3120 seconds. The launch delay
is separate. The script does not read the lap counter.
Focus the stream within six seconds. Hold F10 briefly on the results screen
to end the timer early, or F12 to abort. Confirm the final payout manually.
For multiple races the experimental retry sequence is timed, with no screen
checks. Supervise it and include a margin in the race duration.

## Keyboard steering (modes 3 and 4)

Edit [config.json](config.json) and restart. Use whole numbers for timings.
The launch prompt overrides `launch_delay_s` (12 s including loading).
Throttle stays pressed. After `first_pulse_s` (5 s from throttle onset),
each pulse lasts a random 20–40 ms, followed by a random 0–990 ms
pause. Pause steps are 10 ms when both bounds are multiples of 10, otherwise 1 ms. Adjust the pulse and pause min/max fields in milliseconds.
Set `direction` to `right`, `left` or `off` for throttle only.
Timing depends on Windows and streaming latency. There is no wall or
traffic detection. Hold F12 to stop.

## Run logs

Each session creates a timestamped UTF-8 file under `logs/` next to gt7.py.
Search for `Startbefehl gesendet` to compare start commands across races.
During driving, the main loop writes a status line every 30 seconds.
Each entry is flushed and synced to disk. Logs record script activity,
not confirmation from GT7. A freeze may leave no final message.
