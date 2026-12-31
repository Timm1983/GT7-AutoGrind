"""GT7 Remote Play • Windows • lokale Kalibrierung"""
import ctypes as c
from ctypes import wintypes as w
from pathlib import Path
import time, json, os
from PIL import Image, ImageGrab, ImageChops, ImageStat

PROFILE = Path(__file__).with_name("profil.json")
UP, RIGHT, LEFT, ENTER = 38,39,37,13
clock = time.monotonic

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

def input_test():
    tap(UP, 2)
    tap(RIGHT, .3)

def matches(a,b):
    return ImageStat.Stat(ImageChops.difference(a,b)).mean[0] < 13

def check():
    if u.GetAsyncKeyState(0x7B) & 0x8000 or u.GetForegroundWindow()!=window:
        raise SystemExit("Stopp (F12 oder Fensterwechsel).")

def wait(seconds):
    end=clock()+seconds
    while clock()<end:
        check()
        time.sleep(.015)

def key(k,down):
    if down: check()
    u.keybd_event(k, u.MapVirtualKeyW(k, 0), (1 if k!=ENTER else 0) | (0 if down else 2), 0)

def tap(k,duration=.18):
    try:
        key(k,True)
        wait(duration)
    finally:
        key(k,False)

def capture(box):
    check()
    img=ImageGrab.grab(bbox=tuple(box),all_screens=True).convert("L").resize((64,24))
    check()
    return img

def record():
    steps=[]
    while True:
        wait(.03)
        if u.GetAsyncKeyState(120)&32768 and len(steps)>=3:
            PROFILE.write_text(json.dumps(steps))
            return print("Gespeichert:",len(steps),"Schritte")
        for f,k in [(117,ENTER),(118,RIGHT),(119,LEFT)]:
            if not u.GetAsyncKeyState(f)&32768: continue
            p=w.POINT()
            u.GetCursorPos(c.byref(p))
            box=[p.x-80,p.y-30,p.x+80,p.y+30]
            rect=w.RECT()
            u.GetWindowRect(window,c.byref(rect))
            if not (rect.left<=box[0]<box[2]<=rect.right and rect.top<=box[1]<box[3]<=rect.bottom):
                u.MessageBeep(16)
                continue
            img=capture(box)
            if ImageStat.Stat(img).stddev[0]<18:
                u.MessageBeep(16)
                print("Zu wenig Kontrast. Text anvisieren.")
                continue
            steps.append([box,list(img.getdata()),k])
            print("Schritt",len(steps),k)
            tap(k)
            while u.GetAsyncKeyState(f)&32768: wait(.03)
            wait(.35)
            break

def detect(step,timeout,drive=False):
    box,data,k=step
    ref=Image.new("L",(64,24))
    ref.putdata(data)
    end=clock()+timeout
    stable=0
    pulse=clock()+2
    try:
        if drive: key(UP,True)
        while clock()<end:
            stable=stable+1 if matches(ref,capture(box)) else 0
            if stable>=3: break
            if drive and not stable and clock()>=pulse:
                tap(RIGHT,.065)
                pulse=clock()+.8
            wait(.16)
        else:
            raise SystemExit("Zeitlimit. Erwartetes Bild fehlt.")
    finally:
        if drive: key(UP,False)
    wait(.18)
    if not matches(ref,capture(box)): raise SystemExit("Bild hat sich geändert.")
    tap(k)
    wait(1)

def main():
    global u,window
    if os.name!="nt": raise SystemExit("Windows erforderlich")
    u=c.windll.user32
    u.SetProcessDPIAware()
    u.GetForegroundWindow.restype=w.HWND
    u.GetWindowTextW.argtypes=[w.HWND,w.LPWSTR,c.c_int]
    u.GetWindowRect.argtypes=[w.HWND,c.POINTER(w.RECT)]
    mode=input("1 Eingabetest | 2 Anlernen | 3 Automatik > ").strip()
    if mode not in ("1","2","3"): return
    if mode=="3":
        steps=json.loads(PROFILE.read_text())
        count=int(input("Anzahl Rennen (1-100) > "))
        if not 1<=count<=100: return
    print("Jetzt Chiaki-ng oder PS Remote Play fokussieren. Start in 6 Sekunden. F12 stoppt.")
    time.sleep(6)
    window=u.GetForegroundWindow()
    title=c.create_unicode_buffer(512)
    u.GetWindowTextW(window,title,512)
    executable = process_name(window)
    if not supported_client(executable, title.value):
        raise SystemExit(f"Kein unterstützter Client im Vordergrund ({executable or 'unbekannt'}).")
    print("Client erkannt:", executable or title.value, flush=True)
    if mode=="1":
        input_test()
        return
    if mode=="2": return record()
    for i in range(count):
        for j,step in enumerate(steps):
            print("Rennen",i+1,"Schritt",j+1,flush=True)
            detect(step,3600 if j==1 else 60,j==1)
    print("Fertig.")

if __name__=="__main__": main()
