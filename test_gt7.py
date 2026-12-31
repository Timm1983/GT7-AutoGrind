import gt7 as g
from unittest.mock import patch
im=g.Image.new('L',(64,24),100)
step=[[0,0,160,60],[100]*1536,13]
assert g.matches(im,im)
assert not g.matches(im,g.Image.new('L',im.size,0))
with patch.object(g,'u',create=True) as backend, patch.object(g,'wait'),patch.object(g,'key') as keys,patch.object(g,'capture',return_value=im):
    backend.GetAsyncKeyState.return_value = 0
    g.detect(step,1,True)
    assert [x.args for x in keys.call_args_list]==[(38,True),(38,False),(13,True),(13,False)]
    keys.reset_mock()
    with patch.object(g,'capture',return_value=g.Image.new('L',im.size,0)),patch.object(g,'clock',side_effect=[0,0,0,0,2]):
        try: g.detect(step,1,True)
        except SystemExit: pass
        else: raise AssertionError
    assert [x.args for x in keys.call_args_list]==[(38,True),(38,False)]
for name in ("chiaki.exe", "Chiaki-NG.exe", "chiaki4deck.exe"):
    assert g.supported_client(name, "PS5 - Stream")
assert g.supported_client("RemotePlay.exe", "PS Remote Play")
assert not g.supported_client("browser.exe", "Chiaki-ng")
assert not g.supported_client("", "")
with patch.object(g, "tap") as taps:
    g.input_test()
    assert [x.args for x in taps.call_args_list] == [(38, 2)]

from unittest.mock import Mock
with patch.object(g,"direct_drive") as drive, patch.object(g,"tap") as taps, patch.object(g,"wait"):
    g.direct_run(2400, 1)
    assert [x.args for x in taps.call_args_list] == [(13,)]
    drive.assert_called_once_with(2400)
    taps.reset_mock()
    g.direct_run(2400, 2)
    assert [x.args[0] for x in taps.call_args_list] == [13]*7+[39,13,13]

win = Mock()
win.GetAsyncKeyState.return_value = 0
with patch.object(g,"u",win,create=True), patch.object(g,"check"), patch.object(g,"key") as keys, patch.object(g,"wait"), patch.object(g,"tap") as taps:
    with patch.dict(g.config,first_pulse_s=5), patch.object(g,"clock",side_effect=[0,0,3,3,2400]):
        g.direct_drive(2400)
    taps.assert_not_called()
    assert [x.args for x in keys.call_args_list] == [(38,True),(38,False)]
    win.GetAsyncKeyState.side_effect = [32768,0]
    g.direct_drive(2400)
    assert keys.call_args.args == (38,False)
    with patch.object(g,"check",side_effect=SystemExit):
        try: g.direct_drive(2400)
        except SystemExit: pass
        else: raise AssertionError
    assert keys.call_args.args == (38,False)
with patch("builtins.input",side_effect=["","0","2"]):
    assert g.number("Test",2400,14400)==2400
    assert g.number("Test",1,100)==2

events = []
with patch.object(g, "tap", side_effect=lambda k: events.append(("tap", k))), \
     patch.object(g, "wait", side_effect=lambda t: events.append(("wait", t))), \
     patch.object(g, "direct_drive", side_effect=lambda t: events.append(("gas", t))):
    g.direct_run(2400, 2, 15)
    for i, event in enumerate(events):
        if event[0] == "gas":
            assert events[i-2:i] == [("tap",13),("wait",15)]
    assert events.count(("gas",2400)) == 2
with patch.object(g,"tap"), patch.object(g,"wait",side_effect=SystemExit), patch.object(g,"direct_drive") as drive:
    try: g.direct_run(2400,1)
    except SystemExit: pass
    drive.assert_not_called()
with patch("builtins.input",side_effect=["0","61",""]):
    assert g.number("Test",12,60,0) == 0
    assert g.number("Test",12,60,0) == 12
from pathlib import Path
from tempfile import TemporaryDirectory
import json

with TemporaryDirectory() as folder:
    file = Path(folder) / "config.json"
    for change in ({"direction":"bad"}, {"pulse_min_ms":55,"pulse_max_ms":20},
                   {"pause_min_ms":-1}, {"first_pulse_s":False}):
        file.write_text(json.dumps({**g.config, **change}))
        try: g.load_config(file)
        except SystemExit: pass
        else: raise AssertionError(change)

defaults = {
  "launch_delay_s": 12,
  "first_pulse_s": 5,
  "direction": "right",
  "pulse_min_ms": 20,
  "pulse_max_ms": 40,
  "pause_min_ms": 1000,
  "pause_max_ms": 2000
}

with patch.object(g,"config",defaults), patch.object(g,"clock") as now, patch.object(g,"tap") as taps, patch.object(g.random,"randint",side_effect=[20,40]), patch.object(g.random,"randrange",side_effect=[1000,2000]):
    now.return_value = 0
    steering = g.Steering()
    now.return_value = 4.99
    steering.update(100)
    taps.assert_not_called()
    now.return_value = 5
    steering.update(100)
    assert steering.next_at == 6
    now.return_value = 5.99
    steering.update(100)
    assert taps.call_count == 1
    now.return_value = 6
    steering.update(100)
    assert steering.next_at == 8
    assert [x.args for x in taps.call_args_list] == [(39,.020),(39,.040)]

# Simulate time and interrupt mid-pulse to verify both keys are released.
win.GetAsyncKeyState.side_effect = None
win.GetAsyncKeyState.return_value = 0
for abort in (False, True):
    elapsed = [0]
    def advance(dt):
        if abort and dt == .02:
            raise SystemExit
        elapsed[0] += dt
    with patch.object(g,"config",defaults), patch.object(g,"u",win,create=True), patch.object(g,"check"), patch.object(g,"clock",side_effect=lambda:elapsed[0]), patch.object(g,"wait",side_effect=advance), patch.object(g,"key") as keys, patch.object(g.random,"randint",side_effect=lambda a,b:a), patch.object(g.random,"randrange",return_value=1000):
        try: g.direct_drive(5.5)
        except SystemExit: assert abort
        else: assert not abort
        assert [x.args for x in keys.call_args_list] == [(38,True),(39,True),(39,False),(38,False)]
with patch.dict(g.config, direction="right", first_pulse_s=0, pulse_min_ms=0, pulse_max_ms=199, pause_min_ms=0, pause_max_ms=990), patch.object(g,"clock",return_value=0), patch.object(g,"tap") as taps, patch.object(g.random,"randint",side_effect=[0,199]) as pulse, patch.object(g.random,"randrange",side_effect=[0,990]) as pause:
    steering = g.Steering()
    steering.update(10)
    assert steering.next_at == 0
    steering.update(10)
    assert steering.next_at == .990
    pulse.assert_called_with(0,199)
    pause.assert_called_with(0,991,10)
    assert [x.args for x in taps.call_args_list] == [(39,0),(39,.199)]
with patch.dict(g.config, g.LAP_DEFAULTS):
    assert [g.race_seconds(n) for n in (1, 2, 10, 30)] == [162, 264, 1080, 3120]
    with patch.object(g,"direct_drive") as drive, patch.object(g,"tap"), patch.object(g,"wait"):
        g.direct_run(g.race_seconds(30), 2, 12)
        assert [c.args for c in drive.call_args_list] == [(3120,), (3120,)]
with patch.dict(g.config, first_lap_s=90, lap_s=80, buffer_s=0):
    assert g.race_seconds(3) == 250
try: g.race_seconds(0)
except ValueError: pass
else: raise AssertionError("zero laps")
with TemporaryDirectory() as folder:
    file = Path(folder) / "config.json"
    file.write_text(json.dumps(defaults))
    assert g.load_config(file)["lap_s"] == 102
    file.write_text(json.dumps({**defaults, "buffer_s": -1}))
    try: g.load_config(file)
    except SystemExit: pass
    else: raise AssertionError("negative buffer")
def simulate_session():
    with patch.object(g,"tap"), patch.object(g,"wait"), patch.object(g,"direct_drive"):
        g.direct_run(3120, 2, 12)
    with patch.object(g.time,"monotonic",side_effect=[0,29,30,61]):
        progress = g.Progress()
        for _ in range(3):
            progress.tick()
    assert "Fahrschleife aktiv" in Path(g.log_file.name).read_text(encoding="utf-8")

with TemporaryDirectory() as folder, patch.object(g,"LOG_DIR",Path(folder)):
    with patch.object(g,"main",side_effect=simulate_session):
        g.run_logged()
    first = next(Path(folder).glob("*.log"))
    trace = first.read_text(encoding="utf-8")
    assert trace.index("Rennen 1/2 | Startbefehl") < trace.index("Menüschritt 8/8") < trace.index("Rennen 2/2 | Startbefehl")
    assert trace.count("Fahrschleife aktiv") == 2 and "regulär beendet" in trace
    for error in (SystemExit("F12"), RuntimeError("Testfehler")):
        with patch.object(g,"main",side_effect=error):
            try: g.run_logged()
            except type(error): pass
            else: raise AssertionError
    logs = list(Path(folder).glob("*.log"))
    assert len(logs) == 3 and first.read_text(encoding="utf-8") == trace
    content = "".join(p.read_text(encoding="utf-8") for p in logs)
    assert "Abbruch | F12" in content and "RuntimeError: Testfehler" in content
print("OK")
