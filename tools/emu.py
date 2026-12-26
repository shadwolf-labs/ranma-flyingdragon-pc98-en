"""Invisible runs of the private DOSBox-X copy (captures/dosbox-x) on a hidden desktop, without sound output.

  python -X utf8 tools/emu.py NAME start FOLDER     start the game from a copy of FOLDER (work/ja, work/en, a jump.py folder); stays running: start it
                                                    in the background. The copy is captures/runs/NAME/game; "start same" goes on with that copy (saves!)
  python -X utf8 tools/emu.py NAME do STEP [STEP ...]   steps for the running game; prints pointer and answers
Steps: wait:S | shot:NAME | every:S:N:NAME | move:X:Y | click[:X:Y] | rclick[:X:Y] | clicks:N[:S] (N clicks, S seconds apart) |
key:NAME[:S] (press a key for S seconds: KEYS below; works in the opening and ending too) | peek:HEX:N (N bytes of the game's data segment) |
peekc:HEX:N (from the start of the program) | poke:HEX:HEXBYTES (data segment) | low:HEX:N (the machine's memory from 0) | stop
find:NUMBER (where this 16-bit number stands in the machine's memory) | find:NUMBER:again (which of those hold it now) | set:ADDRESS:NUMBER (test aid, e.g. hit points)
Pictures: captures/runs/NAME/*.png. Coordinates are the game's own (as "pointer" prints them; it goes to 608,368).
The hidden window gets no real mouse or keys. The pointer is moved through the game's own variables; keys are set in the machine's own table of pressed keys
(0:52A) and key buffer (0:502). MAIN.APL reads that table itself while the mouse rests: Enter = left button, Space / Esc / 0 = right button (NOTES).
Environment for start: WAV=1 records the sound to a file in the run's folder; CONF="section|key=value;..." adds settings; RUN="line;line" = other DOS commands; SOUND=1 emulates the sound, silently."""
import ctypes, ctypes.wintypes as wt, json, os, shutil, struct, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'capture'))
import game, hidden_desktop as hd
SIG, SIGLEN = 0x67ca, 0x7c                      # MAIN.APL's mouse interrupt: found by its bytes (no addresses in it that the loader changes)
DS = 0x59f40                                   # the game's data segment inside the program
KEYS = {'Esc': (0, 27), 'RollUp': (0x36, 0), 'RollDown': (0x37, 0), 'Enter': (0x1c, 13), 'Space': (0x34, 32), 'Up': (0x3a, 0), 'Left': (0x3b, 0), 'Right': (0x3c, 0), 'Down': (0x3d, 0), 'N7': (0x42, 55), 'N8': (0x43, 56), 'N9': (0x44, 57),
        'N4': (0x46, 52), 'N5': (0x47, 53), 'N6': (0x48, 54), 'N1': (0x4a, 49), 'N2': (0x4b, 50), 'N3': (0x4c, 51), 'N0': (0x4e, 48)}          # key number, letter
from PIL import Image
user32, gdi32, k32 = ctypes.windll.user32, ctypes.windll.gdi32, ctypes.WinDLL('kernel32', use_last_error=True)
ctypes.windll.shcore.SetProcessDpiAwareness(2)
for f in (user32.GetDC, gdi32.CreateCompatibleDC, gdi32.CreateCompatibleBitmap, gdi32.SelectObject): f.restype = ctypes.c_void_p
k32.OpenProcess.restype = wt.HANDLE
EMU = os.path.join(game.ROOT, 'captures', 'dosbox-x', 'bin', 'x64', 'Release'); RUNS = os.path.join(game.ROOT, 'captures', 'runs')
CONF = {'sdl': {'output': 'surface', 'autolock': 'false', 'mouse_emulation': 'always', 'showmenu': 'false', 'priority': 'normal,normal', 'windowresolution': 'original',
                'usescancodes': 'false'},
        'dosbox': {'machine': 'pc98', 'memsize': '8', 'quit warning': 'false', 'startbanner': 'false', 'fastbioslogo': 'true'},
        'render': {'scaler': 'none', 'aspect': 'false', 'doublescan': 'false'},
        'cpu': {'core': 'normal', 'cputype': '486', 'cycles': 'fixed 20000'},
        'pc98': {'pc-98 fm board': 'board86', 'pc-98 bus mouse': 'true'}, 'mixer': {'nosound': 'true'}}
class MBI(ctypes.Structure):
    _fields_ = [('base', ctypes.c_ulonglong), ('abase', ctypes.c_ulonglong), ('aprot', wt.DWORD), ('part', wt.DWORD), ('size', ctypes.c_ulonglong), ('state', wt.DWORD), ('prot', wt.DWORD), ('type', wt.DWORD), ('pad', wt.DWORD)]
class BIH(ctypes.Structure):
    _fields_ = [('size', wt.DWORD), ('w', wt.LONG), ('h', wt.LONG), ('planes', wt.WORD), ('bits', wt.WORD), ('rest', wt.DWORD * 6)]

class Emu:
    def __init__(self, name, folder):
        self.out = os.path.join(RUNS, name); g = os.path.join(self.out, 'game'); os.makedirs(self.out, exist_ok=True)
        if folder != 'same':
            if os.path.isdir(g): shutil.rmtree(g)
            shutil.copytree(folder, g)
        conf = {k: dict(v) for k, v in CONF.items()}; conf['dosbox']['captures'] = self.out
        for x in filter(None, os.environ.get('CONF', '').split(';')): s, _, kv = x.partition('|'); k, _, v = kv.partition('='); conf.setdefault(s, {})[k] = v
        if os.environ.get('SOUND'): conf['mixer']['nosound'] = 'false'; os.environ['SDL_AUDIODRIVER'] = 'dummy'      # the sound is worked out, but goes nowhere
        c = os.path.join(self.out, 'run.conf')
        with open(c, 'w') as f:
            for s, kv in conf.items(): f.write(f'[{s}]\n' + ''.join(f'{k}={v}\n' for k, v in kv.items()))
            f.write(f'[autoexec]\n@echo off\nmount c "{g}"\nc:\n' + ('dx-capture /-V /A ' if os.environ.get('WAV') else '') + os.environ.get('RUN', 'startup').replace(';', '\n') + '\n')
        self.p = hd.HiddenProcess([os.path.join(EMU, 'dosbox-x.exe'), '-conf', c, '-log-file', os.path.join(self.out, 'dosbox.log')], cwd=self.out)
        self.h = k32.OpenProcess(0x1F0FFF, False, self.p.pid); self.hwnd = None; self.ram = self.prog = None
        end = time.time() + 20
        while not self.hwnd and time.time() < end:
            time.sleep(.3); w = [x for x in self.windows() if x[2] >= 640]
            if w: self.hwnd = w[0][0]
        assert self.hwnd, f'no emulator window (exit code {self.p.poll()}) {self.windows()}'
        m = game.original('MAIN.APL'); self.sig = m[(m[8] | m[9] << 8) * 16:][SIG:SIG + SIGLEN]; self.com = game.original('STARTUP.COM')[:48]
    def windows(self):
        def f():
            r = []
            @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
            def cb(h, _):
                pid = wt.DWORD(); user32.GetWindowThreadProcessId(h, ctypes.byref(pid))
                if pid.value == self.p.pid and user32.IsWindowVisible(h):
                    t = ctypes.create_unicode_buffer(200); user32.GetWindowTextW(h, t, 200); c = ctypes.create_unicode_buffer(200); user32.GetClassNameW(h, c, 200)
                    q = wt.RECT(); user32.GetClientRect(h, ctypes.byref(q)); r.append((h, t.value, q.right, q.bottom, c.value))
                return True
            user32.EnumDesktopWindows(ctypes.c_void_p(hd.desktop_handle()), cb, 0); return r
        return hd.on_desktop(f)
    # --- the machine's memory
    def read(self, a, n):
        b = ctypes.create_string_buffer(n); g = ctypes.c_size_t(); k32.ReadProcessMemory(self.h, ctypes.c_ulonglong(a), b, ctypes.c_size_t(n), ctypes.byref(g)); return b.raw[:g.value]
    def base(self):
        """where the emulated memory starts: found by STARTUP.COM, which stays loaded all the time (the block in front of it names its segment)"""
        if self.ram: return True
        a, m = 0, MBI()
        while k32.VirtualQueryEx(self.h, ctypes.c_ulonglong(a), ctypes.byref(m), ctypes.c_size_t(ctypes.sizeof(m))):
            if m.state == 0x1000 and m.prot & 0x44 and 0x100000 <= m.size < 1 << 28:
                d = self.read(m.base, m.size); i = d.find(self.com)
                while i >= 0:
                    p = i - 0x100                                        # the program's own block, "CD 20 ..."
                    if p >= 16 and d[p:p + 2] == b'\xcd\x20' and d[p - 16] in b'MZ':
                        b = p - struct.unpack('<H', d[p - 15:p - 13])[0] * 16
                        if b >= 0: self.ram = m.base + b; return True
                    i = d.find(self.com, i + 1)
            a = m.base + m.size
        return False
    def find(self):
        """is MAIN.APL running? self.prog = where it is in the machine's memory"""
        if not self.base(): return False
        if self.prog and self.read(self.ram + self.prog + SIG, len(self.sig)) == self.sig: return True
        i = self.read(self.ram, 0xa0000).find(self.sig); self.prog = i - SIG if i >= 0 else None; return i >= 0
    def data(self, o, n): return self.read(self.ram + self.prog + DS + o, n)
    def pointer(self): return struct.unpack('<hh', self.data(0x2d78, 4)) if self.find() else None
    # --- mouse and keyboard
    def post(self, m, w=0, l=0): hd.on_desktop(lambda: user32.PostMessageW(self.hwnd, m, w, wt.LPARAM(l)))
    def poke(self, o, b): k32.WriteProcessMemory(self.h, ctypes.c_ulonglong(self.ram + self.prog + DS + o), b, ctypes.c_size_t(len(b)), None)
    def write(self, a, b): k32.WriteProcessMemory(self.h, ctypes.c_ulonglong(self.ram + a), b, ctypes.c_size_t(len(b)), None)
    def move(self, x, y):
        if not self.find(): return 'the game is not running'
        self.poke(0x2d78, struct.pack('<hh', x, y)); self.poke(0x2d7e, b'\1\0'); time.sleep(.15)      # a movement of 1/8 dot: the game draws the pointer anew
        p = self.pointer(); return '' if p and abs(p[0] - x) < 3 and abs(p[1] - y) < 3 else f'pointer is at {p} instead of {x},{y}'
    def key(self, name, s=.12):
        assert self.base(), 'the game is not running'
        k, c = KEYS[name]; a = 0x52a + k // 8; bit = 1 << k % 8; self.write(a, bytes([self.read(self.ram + a, 1)[0] | bit]))
        n = self.read(self.ram + 0x528, 1)[0]; t = struct.unpack('<H', self.read(self.ram + 0x526, 2))[0]
        if n < 4 and 0x502 <= t < 0x522: self.write(t, bytes([c, k])); self.write(0x526, struct.pack('<H', t + 2 if t < 0x520 else 0x502)); self.write(0x528, bytes([n + 1]))
        time.sleep(s); self.write(a, bytes([self.read(self.ram + a, 1)[0] & ~bit])); time.sleep(.15)
    def click(self, right=False): self.key('Esc' if right else 'Enter')
    def shot(self, name):
        def grab():
            h = self.hwnd; r = wt.RECT(); user32.GetClientRect(h, ctypes.byref(r)); w, t = r.right, r.bottom
            dc = ctypes.c_void_p(user32.GetDC(h)); m = ctypes.c_void_p(gdi32.CreateCompatibleDC(dc)); b = ctypes.c_void_p(gdi32.CreateCompatibleBitmap(dc, w, t))
            o = ctypes.c_void_p(gdi32.SelectObject(m, b)); user32.PrintWindow(h, m, 3); buf = ctypes.create_string_buffer(w * t * 4)
            gdi32.SelectObject(m, o); gdi32.GetDIBits(m, b, 0, t, buf, ctypes.byref(BIH(40, w, -t, 1, 32)), 0)
            gdi32.DeleteObject(b); gdi32.DeleteDC(m); user32.ReleaseDC(h, dc); return w, t, buf.raw
        w, t, d = hd.on_desktop(grab); im = Image.frombuffer('RGB', (w, t), d, 'raw', 'BGRX', 0, 1); im.save(os.path.join(self.out, name + '.png'))
    def step(self, st):
        k, *v = st.split(':'); say = ''
        if k == 'wait': time.sleep(float(v[0]))
        elif k == 'shot': self.shot(v[0])
        elif k == 'every':
            for i in range(int(v[1])): self.shot(f'{v[2]}_{i:02d}'); time.sleep(float(v[0]))
        elif k == 'key': self.key(v[0], float((v + ['.12'])[1]))
        elif k == 'low': assert self.base(); say = self.read(self.ram + int(v[0], 16), int(v[1])).hex(' ')
        elif k == 'move': say = self.move(int(v[0]), int(v[1]))
        elif k in ('click', 'rclick'):
            assert self.find()
            if v: say = self.move(int(v[0]), int(v[1])); time.sleep(.1)
            self.click(k == 'rclick')
        elif k == 'clicks':
            assert self.find()
            for _ in range(int(v[0])): self.click(); time.sleep(float((v + ['.5'])[1]))
        elif k in ('peek', 'peekc'): assert self.find(); say = self.read(self.ram + self.prog + (DS if k == 'peek' else 0) + int(v[0], 16), int(v[1])).hex(' ')
        elif k == 'find':
            assert self.find(); d = self.read(self.ram, 0xa0000); w = struct.pack('<H', int(v[0])); old = getattr(self, 'found', None) if len(v) > 1 else None
            self.found = [i for i in (old if old is not None else range(len(d) - 1)) if d[i:i + 2] == w]; say = f'{len(self.found)}: ' + ' '.join(f'{i:x}' for i in self.found[:12])
        elif k == 'set': assert self.find(); k32.WriteProcessMemory(self.h, ctypes.c_ulonglong(self.ram + int(v[0], 16)), struct.pack('<H', int(v[1])), ctypes.c_size_t(2), None)
        elif k == 'poke':
            assert self.find(); self.poke(int(v[0], 16), bytes.fromhex(v[1]))
        else: raise ValueError('unknown step ' + st)
        return say
    def stop(self):
        if self.p.poll() is None: self.post(0x10)
        if self.p.wait(5) is None: print('had to force the emulator to stop'); self.p.terminate(); self.p.wait(5)

def patient(f):
    """another program (virus scanner, the other side) may hold the file for a moment"""
    for _ in range(100):
        try: return f()
        except PermissionError: time.sleep(.05)
    return f()
def serve(name, folder):
    d = os.path.join(RUNS, name); q, a = os.path.join(d, 'steps.json'), os.path.join(d, 'answer.json')
    for f in (q, a):
        if os.path.exists(f) and time.time() - os.path.getmtime(f) > 10: os.remove(f)      # left over; steps sent while the run starts are kept
    e = Emu(name, folder)
    print('running', flush=True); last = time.time()
    try:
        while e.p.poll() is None and time.time() - last < 3600:                  # nobody asks for an hour: close
            if not os.path.exists(q): time.sleep(.05); continue
            steps = json.loads(patient(lambda: open(q, encoding='utf-8').read())); patient(lambda: os.remove(q)); out = []; last = time.time()
            for st in steps:
                if st == 'stop': break
                try: r = e.step(st)
                except Exception as x: out.append(f'{st}: {x!r}'); break
                if r: out.append(f'{st}: {r}')
                if e.p.poll() is not None: out.append('the emulator has ended'); break
            if e.p.poll() is None: out.append(f'pointer {e.pointer()} window {[w[1:4] for w in e.windows()]}')
            open(a + '~', 'w', encoding='utf-8').write(json.dumps(out)); patient(lambda: os.replace(a + '~', a))
            if 'stop' in steps: break
    finally: e.stop()
def ask(name, steps):
    d = os.path.join(RUNS, name); q, a = os.path.join(d, 'steps.json'), os.path.join(d, 'answer.json')
    if not os.path.isdir(d): sys.exit(f'no run named {name}')
    open(q + '~', 'w', encoding='utf-8').write(json.dumps(steps)); patient(lambda: os.replace(q + '~', q)); t = time.time()
    while not os.path.exists(a):
        if os.path.exists(q) and time.time() - t > 25: os.remove(q); sys.exit(f'{name} is not running')          # a starting run needs a few seconds
        time.sleep(.05)
    time.sleep(.05); print('\n'.join(json.loads(patient(lambda: open(a, encoding='utf-8').read())))); patient(lambda: os.remove(a))
if __name__ == '__main__':
    if len(sys.argv) < 4: print(__doc__); sys.exit(2)
    n, what, *r = sys.argv[1:]
    serve(n, r[0]) if what == 'start' else ask(n, r)
