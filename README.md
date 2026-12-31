# GT7-AutoGrind
Automated credit farming for Gran Turismo 7 using Chiaki-ng or PS Remote Play, computer vision and Python.

## Windows input test

Map the arrow keys to the D-pad and Enter to Cross in Chiaki-ng. In GT7,
assign acceleration to D-pad up and steering to D-pad left/right.
Start a time trial, run `Start.cmd`, select **1** and focus the stream within
six seconds. Expect two seconds of throttle followed by a short right turn.
Hold F12 to stop. Verify Enter separately in a menu before recording.

See [Anleitung.txt](Anleitung.txt) for calibration and supervised testing.

## Direct start without a profile

Highlight Start in the loaded Daytona race. Run Start.cmd and press Enter
three times for mode 4, 2400 seconds (an estimate for 30 laps), and one race.
Focus the stream within six seconds. Hold F10 briefly on the results screen
to end the timer early, or F12 to abort. Confirm the final payout manually.
For multiple races the experimental retry sequence is timed, with no screen
checks. Supervise it and include a margin in the race duration.

## Live steering (modes 3 and 4)

The first 12 seconds include loading and countdown. Right pulses start
at second 2. Then the script pulses left for 30 ms with 1.5 s pauses.
F8 shifts steering left by 10 ms, F7 right by 10 ms, F9 disables steering.
Adjustments end the launch phase and last for the current session.
Throttle stays held. This is open-loop steering with no wall detection.
