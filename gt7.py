"""GT7-AutoGrind | Windows | Direct start"""
import ctypes as c
from datetime import datetime
import traceback
from ctypes import wintypes as w
from pathlib import Path
import time, json, os, random
import sys

UP, RIGHT, LEFT, ENTER = 38,39,37,13
clock = time.monotonic

CONFIG = Path(__file__).with_name("config.json")

LAP_DEFAULTS = {"first_lap_s": 110, "lap_s": 102, "buffer_s": 52}

def load_config(path=CONFIG):
    try:
        values = json.loads(path.read_text(encoding="utf-8-sig"))
        if isinstance(values, dict):
            values = {**LAP_DEFAULTS, **values}
        limits = {"first_lap_s": (1, 3600), "lap_s": (1, 3600), "buffer_s": (0, 3600),
                  "launch_delay_s": (0, 60), "first_pulse_s": (0, 120),
                  "pulse_min_ms": (0, 1000), "pulse_max_ms": (0, 1000),
                  "pause_min_ms": (0, 60000), "pause_max_ms": (0, 60000)}
        if not isinstance(values, dict) or set(values) != set(limits) | {"direction"}:
            raise ValueError("Felder der Konfiguration prüfen")
        if values["direction"] not in ("right", "left", "off"):
            raise ValueError("direction: right, left oder off")
        for field, (low, high) in limits.items():
            n = values[field]
            if type(n) is not int or not low <= n <= high:
                raise ValueError(f"{field}: ganze Zahl zwischen {low} und {high}")
        for field in ("pulse", "pause"):
            if values[field+"_min_ms"] > values[field+"_max_ms"]:
                raise ValueError(f"{field}: Minimum größer als Maximum")
        return values
    except (OSError, ValueError) as exc:
        raise SystemExit(f"config.json: {exc}") from exc

config = load_config()

class Steering:
    def __init__(self):
        self.next_at = clock() + config["first_pulse_s"]

    def update(self, deadline):
        direction = config["direction"]
        now = clock()
        if direction == "off" or now < self.next_at:
            return
        duration = random.randint(config["pulse_min_ms"], config["pulse_max_ms"]) / 1000
        if now + duration > deadline:
            return
        tap(RIGHT if direction == "right" else LEFT, duration)
        low, high = config["pause_min_ms"], config["pause_max_ms"]
        step = 10 if low % 10 == high % 10 == 0 else 1
        pause = random.randrange(low, high + 1, step) / 1000
        self.next_at = clock() + pause

def process_name(hwnd):
    kernel = c.windll.kernel32
    u.GetWindowThreadProcessId.argtypes = [w.HWND, c.POINTER(w.DWORD)]
    kernel.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
    kernel.OpenProcess.restype = w.HANDLE
    kernel.QueryFullProcessImageNameW.argtypes = [
        w.HANDLE, w.DWORD, w.LPWSTR, c.POINTER(w.DWORD)
    ]
    kernel.CloseHandle.argtypes = [w.HANDLE]
    pid = w.DWORD()
    if not u.GetWindowThreadProcessId(hwnd, c.byref(pid)):
        return ""
    handle = kernel.OpenProcess(0x1000, False, pid.value)  # Query limited information
    if not handle:
        return ""
    try:
        path = c.create_unicode_buffer(32768)
        size = w.DWORD(len(path))
        if kernel.QueryFullProcessImageNameW(handle, 0, path, c.byref(size)):
            return Path(path.value).name
        return ""
    finally:
        kernel.CloseHandle(handle)

def supported_client(executable, title):
    if executable.casefold() in {"chiaki.exe", "chiaki-ng.exe", "chiaki4deck.exe"}:
        return True
    return title.strip().casefold() in {"ps remote play", "playstation remote play"}

def check():
    if u.GetAsyncKeyState(0x7B) & 0x8000 or u.GetForegroundWindow()!=window:
        raise SystemExit("Stopp (F12 oder Fensterwechsel).")

def wait(seconds):
    end=clock()+seconds
    while clock()<end:
        check()
        time.sleep(min(.01, max(0, end-clock())))

def key(k,down):
    if down: check()
    u.keybd_event(k, u.MapVirtualKeyW(k, 0), (1 if k!=ENTER else 0) | (0 if down else 2), 0)

def tap(k,duration=.18):
    try:
        key(k,True)
        wait(duration)
    finally:
        key(k,False)

LOG_DIR = Path(__file__).with_name("logs")
log_file = None
race_label = "Sitzung"

def event(message):
    if log_file is None:
        return
    stamp = datetime.now().astimezone().isoformat(sep=" ", timespec="seconds")
    line = f"{stamp} | {race_label} | {message}"
    print(line, file=log_file, flush=True)
    os.fsync(log_file.fileno())
    print(line, flush=True)

def begin_race(index, count):
    global race_label
    race_label = f"Rennen {index+1}/{count}"
    event("Start vorbereiten")

class Progress:
    def __init__(self):
        self.started = self.last = time.monotonic()
        event("Gas gedrückt")

    def tick(self):
        now = time.monotonic()
        if now - self.last >= 30:
            event(f"Fahrschleife aktiv | seit Gasbeginn {int(now-self.started)} s | "
                  f"letzte Meldung vor {int(now-self.last)} s")
            self.last = now

def direct_drive(seconds):
    # F10 may finish the driving phase early once the results are visible.
    reason = "Timer abgelaufen"
    deadline = clock() + seconds
    try:
        key(UP, True)
        progress = Progress()
        steering = Steering()
        while clock() < deadline:
            check()
            if u.GetAsyncKeyState(0x79) & 0x8000:
                reason = "F10"
                break
            progress.tick()
            steering.update(deadline)
            wait(.03)
    finally:
        key(UP, False)
    event(f"Gas losgelassen | {reason}")
    while u.GetAsyncKeyState(0x79) & 0x8000:
        wait(.03)

def direct_run(seconds, count, launch_delay=None):
    if launch_delay is None:
        launch_delay = config["launch_delay_s"]
    for index in range(count):
        begin_race(index, count)
        print(f"Direktstart {index+1}/{count} – Fahrzeit {seconds}s", flush=True)
        tap(ENTER)
        event("Startbefehl gesendet")
        wait(launch_delay)
        direct_drive(seconds)
        if index + 1 == count:
            print("Fahrzeit beendet. Ergebnis und Auszahlung selbst bestätigen.")
            return
        print("Zeitgesteuerter Neustart – F12 bricht ab.", flush=True)
        wait(3)
        for n, action in enumerate((ENTER,)*6 + (RIGHT, ENTER), 1):
            tap(action)
            event(f"Neustart für Rennen {index+2}/{count} | Menüschritt {n}/8 gesendet")
            wait(2.5)
        wait(4)

def number(prompt, default, limit, minimum=1):
    while True:
        raw = input(f"{prompt} [{default}] > ").strip()
        if not raw:
            return default
        if raw.isdecimal() and len(raw)<=6 and minimum<=int(raw)<=limit:
            return int(raw)
        print(f"Bitte {minimum} bis {limit} eingeben.")

def race_seconds(laps):
    if type(laps) is not int or laps < 1:
        raise ValueError("Mindestens eine Runde erforderlich")
    return config["first_lap_s"] + (laps - 1) * config["lap_s"] + config["buffer_s"]

def show_logo():
    logo = (
        "\n  ██  ██  ██    ╱╱ GT7-AutoGrind\n"
        "    ██  ██  ██  ━━━━━━━━━━━━━━━━━\n"
        "  ██  ██  ██    DAYTONA  •  TRI-OVAL\n"
    )
    try:
        logo.encode(sys.stdout.encoding or "ascii")
    except UnicodeEncodeError:
        logo = "\n  /// GT7-AutoGrind  |  DAYTONA TRI-OVAL\n"
    print(logo, flush=True)

def race_settings():
    print("Start markieren. Dieselbe Rundenzahl wie in GT7 eingeben.")
    print("F10 bei Ergebnis, F12 zum Stoppen. Mehrere Rennen nutzen eine blinde Menüfolge.")
    laps = number("Runden pro Rennen", 30, 999)
    seconds = race_seconds(laps)
    minutes, remainder = divmod(seconds, 60)
    print(f"Timer ab Gasgabe: {minutes}:{remainder:02d} min inkl. {config['buffer_s']} s Puffer.")
    count = number("Anzahl Rennen", 1, 100)
    delay = number("Wartezeit nach Start bis Vollgas (Sekunden)", config["launch_delay_s"], 60, 0)
    event(f"Direktstart | {count} Rennen | Startverzögerung {delay} s")
    event(f"{laps} Runden | Timer {seconds} s je Rennen")
    return seconds, count, delay

def main():
    global u,window
    if os.name!="nt": raise SystemExit("Windows erforderlich")
    u=c.windll.user32
    u.SetProcessDPIAware()
    u.GetForegroundWindow.restype=w.HWND
    u.GetWindowTextW.argtypes=[w.HWND,w.LPWSTR,c.c_int]
    seconds, count, launch_delay = race_settings()
    print("Jetzt Chiaki-ng oder PS Remote Play fokussieren. Start in 6 Sekunden. F12 stoppt.")
    time.sleep(6)
    window=u.GetForegroundWindow()
    title=c.create_unicode_buffer(512)
    u.GetWindowTextW(window,title,512)
    executable = process_name(window)
    if not supported_client(executable, title.value):
        raise SystemExit(f"Kein unterstützter Client im Vordergrund ({executable or 'unbekannt'}).")
    print("Client erkannt:", executable or title.value, flush=True)
    direct_run(seconds, count, launch_delay)

def run_logged():
    show_logo()
    global log_file, race_label
    LOG_DIR.mkdir(exist_ok=True)
    path = LOG_DIR / datetime.now().strftime("GT7-%Y-%m-%d_%H-%M-%S-%f.log")
    print(f"Logdatei: {path}", flush=True)
    race_label = "Sitzung"
    with path.open("x", encoding="utf-8") as stream:
        log_file = stream
        try:
            event("Skript gestartet")
            main()
        except (SystemExit, KeyboardInterrupt) as exc:
            event(f"Abbruch | {str(exc) or type(exc).__name__}")
            raise
        except Exception:
            event("Fehler | " + traceback.format_exc().rstrip())
            raise
        else:
            event("Skript regulär beendet")
        finally:
            log_file = None

if __name__=="__main__": run_logged()
