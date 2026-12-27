#!/usr/bin/env python3
"""Terminal screensaver: procedurally generated landscapes (mountains, city lights, sea shore,
meadow), stars, snow, sun/moon, big clock and system status.

Works on Linux, macOS and Windows 10+ (Windows Terminal, conhost, any ANSI terminal).
Draws with letters (runs anywhere, also the bare Linux console), block characters or braille dots.

Keys (the same in screensaver.py and planet.py, also in the Russian and Ukrainian layouts):
  O, M or Ctrl+O - settings menu (Up/Down - move, Left/Right/Space - change, Esc - close and save)
  P - next landscape / planet    G - letters / blocks / braille dots    U - language
  S - status    C - time    D - date    Space - pause    any other key - exit
  N or Ctrl+N - new landscape    Left/Right - previous / next landscape

  python3 screensaver.py                     # default location: Kyiv
  python3 screensaver.py --scene city        # mountains | city | sea | meadow | auto | off
  python3 screensaver.py --seed 42           # repeatable landscapes
  python3 screensaver.py --lat 52.52 --lon 13.40
  python3 screensaver.py --fps 12 --disk / --disk /home
  python3 screensaver.py --stay              # ignore keys, only Ctrl+C exits

Location can also be set with env vars SCREENSAVER_LAT / SCREENSAVER_LON.
For richer stats on any OS:  pip install psutil
"""
import os, sys, time, random, math, shutil, socket, platform, signal, argparse, subprocess, json

try:
    import psutil
except ImportError:
    psutil = None

WIN = os.name == "nt"
if WIN:
    import ctypes, msvcrt

DIG = {
 '0': [" ### ", "#   #", "#   #", "#   #", " ### "],
 '1': ["  #  ", " ##  ", "  #  ", "  #  ", " ### "],
 '2': [" ### ", "#   #", "  ## ", " #   ", "#####"],
 '3': ["#### ", "    #", " ### ", "    #", "#### "],
 '4': ["#   #", "#   #", "#####", "    #", "    #"],
 '5': ["#####", "#    ", "#### ", "    #", "#### "],
 '6': [" ### ", "#    ", "#### ", "#   #", " ### "],
 '7': ["#####", "    #", "   # ", "  #  ", "  #  "],
 '8': [" ### ", "#   #", " ### ", "#   #", " ### "],
 '9': [" ### ", "#   #", " ####", "    #", " ### "],
 ':': ["   ", " # ", "   ", " # ", "   "],
 ' ': ["   ", "   ", "   ", "   ", "   "],
 '-': ["     ", "     ", " ### ", "     ", "     "],
}
MOON = ["   _.._  ", " .' .-'` ", "/  /     ", "|  |     ", "\\  \\     ", " '._'-._ ", "    `''  "]
SUN = ["  \\  |  /  ", "   .---.   ", "--(     )--", "   `---'   ", "  /  |  \\  "]
LIGHTHOUSE = ["  /\\  ", " |[]| ", " |==| ", " |  | ", " |==| ", " |  | ", "/____\\"]
BOAT = ["  |\\   ", "  | \\  ", "__|__\\_", "\\_____/"]
PALM = ["  _\\|/_ ", " /  |  \\", "    )   ", "    (   ", "    )   "]
HOUSE = ["   /\\   ", "  /  \\  ", " /____\\ ", " | [] | ", " |____| "]
TREES = [  # (art, rows of foliage)
    (["  @@@  ", " @@@@@ ", "@@@@@@@", " @@@@@ ", "   |   ", "   |   "], 4),
    (["   ^   ", "  /^\\  ", " //^\\\\ ", "///^\\\\\\", "   |   "], 4),
    ([" @@@ ", "@@@@@", "  |  "], 2),
    (["  ^  ", " /^\\ ", "//^\\\\", "  |  "], 3),
]
C = {"star": "33", "star2": "1;37", "moon": "1;33", "sun": "1;33", "far": "34", "near": "32",
     "cap": "1;37", "snow": "1;37", "clock": "1;36", "date": "36", "box": "36", "lbl": "32",
     "val": "1;37", "warn": "1;31", "title": "1;35", "sel": "30;46", "hint": "33",
     # landscapes
     "bld": "37", "win": "1;33", "red": "1;31", "glass": "36", "sea": "34", "crest": "1;36",
     "sand": "33", "rock": "37", "hill": "32", "grass": "32", "grass2": "1;32", "trunk": "33",
     "roof": "31", "bird": "37",
     "car0": "1;31", "car1": "1;34", "car2": "1;36", "car3": "1;35", "car4": "1;37",
     "fl0": "1;31", "fl1": "1;35", "fl2": "1;33", "fl3": "1;37"}
C = {k: "\033[0;%sm" % v for k, v in C.items()}  # every colour resets first (no leftover background)
C[None] = "\033[0m"
CPU_SENSORS = ("coretemp", "k10temp", "zenpower", "cpu_thermal", "cpu-thermal", "soc_thermal", "acpitz")
BW = 44  # status box width

# ---------------------------------------------------------------- drawing styles
# Scenes are drawn with ASCII; restyle() swaps the glyphs afterwards. Text cells are left alone.
BLOCKS = dict(zip("^/\\_|-=+#@*.:'%&~o[]", "▲▟▙▄│─═┼■▓•·░·▓▒≈●▐▌"))
DOTS = dict(zip("^/\\_|-=+#@*.:'%&~o[]A", "⣤⣠⣄⣀⡇⠤⠶⢼⣿⣾⠿⠄⠶⠁⣫⣷⠢⠶⢸⡇⣴"))
BY_COLOUR = {
    "blocks": {"far": {".": "░", ":": "▒"}, "rock": {".": "░", ":": "▒", "'": "░"},
               "near": {"#": "▓", "%": "▒", "&": "▓", "A": "▲"}, "hill": {".": "░", "A": "▲"},
               "snow": {".": "·", "*": "•"}},
    "dots": {"far": {".": "⠡", ":": "⠭"}, "rock": {".": "⠌", ":": "⠭", "'": "⠊"},
             "hill": {".": "⢂"}, "snow": {".": "⠂", "*": "⠛"}},
}
BIG_ART = str.maketrans("█▄▀▟▙▜▛▐", "⣿⣤⠛⣾⣷⢿⡿⢸")
TEXT = {"val", "lbl", "warn", "title", "sel", "hint"}
SUN_B = ["    ▄▄▄    ", "  ▟█████▙  ", "  ███████  ", "  ▜█████▛  ", "    ▀▀▀    "]
MOON_B = ["   ▄▄▄  ", " ▟██▀   ", "▐██     ", "███     ", "▐██     ", " ▜██▄   ", "   ▀▀▀  "]
# Russian and Ukrainian letters -> the Latin letter on the same physical key
LAYOUT = dict(zip("йцукенгшщзфывапролдячсмитьі", "qwertyuiopasdfghjklzxcvbnms"))


def corner(ch, x, y, W, H):
    """The box-drawing character for a "+" of an ASCII frame."""
    l, r = x > 0 and ch[y][x - 1] in "-+", x < W - 1 and ch[y][x + 1] in "-+"
    u, d = y > 0 and ch[y - 1][x] in "|+", y < H - 1 and ch[y + 1][x] in "|+"
    return {(False, True, False, True): "┌", (True, False, False, True): "┐",
            (False, True, True, False): "└", (True, False, True, False): "┘"}.get((l, r, u, d), "┼")


def restyle(ch, co, style, W, H):
    if style == "letters":
        return ch
    base, extra = BLOCKS if style == "blocks" else DOTS, BY_COLOUR[style]
    out = [row[:] for row in ch]
    for y in range(H):
        for x in range(W):
            c, k = ch[y][x], co[y][x]
            if c == " " or k is None or k in TEXT:
                continue
            if k in ("clock", "date"):
                if c == "#":
                    out[y][x] = "█" if style == "blocks" else "⣿"
            elif c == "+" and k in ("box", "bld"):
                out[y][x] = corner(ch, x, y, W, H)
            elif k == "box":
                out[y][x] = {"-": "─", "|": "│"}.get(c, c)
            else:
                out[y][x] = extra.get(k, {}).get(c, base.get(c, c))
    return out


# ---------------------------------------------------------------- language (same in both scripts)
LANG = "uk"
UK = {'Language': 'Мова', 'Drawing': 'Малюнок', 'letters': 'літери', 'blocks': 'блоки', 'braille dots': 'крапки Брайля', 'Landscape': 'Пейзаж', 'Mountains': 'Гори', 'City lights': 'Вогні міста', 'Sea shore': 'Берег моря', 'Meadow': 'Луг', 'None': 'Немає', 'Planet': 'Планета', 'Earth': 'Земля', 'Mars': 'Марс', 'Venus': 'Венера', 'Jupiter': 'Юпітер', 'Saturn': 'Сатурн', 'Sun': 'Сонце', 'switch every': 'змінювати кожні', 'never': 'ніколи', '1 min': '1 хв', '5 min': '5 хв', '15 min': '15 хв', '1 hour': '1 год', 'new one every': 'новий кожні', 'Generate new now': 'Створити новий', 'One turn': 'Оберт', 'Tilt': 'Нахил', 'Light': 'Світло', 'side': 'збоку', 'real': 'як зараз', 'stopped': 'стоїть', '%d s': '%d с', '%d s, backwards': '%d с, назад', 'Time': 'Час', 'position (with date)': 'позиція (з датою)', 'seconds': 'секунди', 'blinking colon': 'блимає двокрапка', 'auto': 'авто', 'center': 'по центру', 'top': 'зверху', 'bottom': 'знизу', 'top left': 'зверху ліворуч', 'top right': 'зверху праворуч', 'bottom left': 'знизу ліворуч', 'bottom right': 'знизу праворуч', 'moving slowly': 'повільно рухається', 'Date': 'Дата', 'large digits': 'великі цифри', 'Status table': 'Таблиця стану', 'position': 'позиція', 'System': 'Система', 'Uptime': 'Час роботи', 'CPU': 'Процесор', 'Load': 'Навантаження', 'Memory': "Пам'ять", 'CPU temp': 'Темп. CPU', 'Temp': 'Температура', 'Battery': 'Батарея', 'Disks': 'Диски', 'Disk': 'Диск', '%d%% of %d cores': '%d%% з %d ядер', '%d%% of %s': '%d%% з %s', '%dd %dh %02dm': '%dд %dг %02dхв', 'mains, ': 'мережа, ', 'battery, ': 'акум., ', '%d%%  free %s': '%d%%  вільно %s', 'Sun, moon, stars': 'Сонце, місяць, зорі', 'Snow': 'Сніг', 'Stars': 'Зорі', 'Moons': 'Супутники', 'Settings': 'Налаштування', 'Arrows Space  Esc - save & close': 'Стрілки Пробіл  Esc - зберегти', 'menu': 'меню', 'next': 'далі', 'new': 'новий', 'drawing': 'малюнок', 'status': 'стан', 'time': 'час', 'date': 'дата', 'language': 'мова', 'light': 'світло', 'spin/tilt': 'оберт/нахил', 'landscape': 'пейзаж', 'pause': 'пауза', 'exit': 'вихід', 'other key': 'інша клавіша', 'Space': 'Пробіл'}
UK_DAYS = ("пн", "вт", "ср", "чт", "пт", "сб", "нд")
UK_MONTHS = ("січ", "лют", "бер", "кві", "тра", "чер", "лип", "сер", "вер", "жов", "лис", "гру")


def T(text):
    return UK.get(text, text) if LANG == "uk" else text


def T_label(k):
    return T("Disk") + k[4:] if k.startswith("Disk ") else T(k)


def date_text(now):
    if LANG == "uk":
        return "%s %d %s %d" % (UK_DAYS[now.tm_wday], now.tm_mday, UK_MONTHS[now.tm_mon - 1], now.tm_year)
    return time.strftime("%a %d %b %Y", now)


def hint_text(W, items, stay):
    parts = ["%s:%s" % (T(k), T(v)) for k, v in items + [("Ctrl+C" if stay else "other key", "exit")]]
    while len(parts) > 1 and len("  ".join(parts)) + 2 >= W:
        parts.pop()
    return " " + "  ".join(parts) + " "


# ---------------------------------------------------------------- settings
STAT_ITEMS = ["System", "Uptime", "CPU", "Load", "Memory", "CPU temp", "Battery", "Disks", "IP"]
SCENE_NAMES = ["mountains", "city", "sea", "meadow"]
CHOICES = {"lang": [("uk", "Українська"), ("en", "English")],
           "cycle": [("off", "never"), ("1", "1 min"), ("5", "5 min"), ("15", "15 min"), ("60", "1 hour")],
           "style": [("letters", "letters"), ("blocks", "blocks"), ("dots", "braille dots")],
           "scene": [("mountains", "Mountains"), ("city", "City lights"), ("sea", "Sea shore"),
                     ("meadow", "Meadow"), ("off", "None")],
           "regen": [("off", "never"), ("5", "5 min"), ("15", "15 min"), ("60", "1 hour")],
           "clockpos": [("center", "center"), ("top", "top"), ("bottom", "bottom"),
                        ("top-left", "top left"), ("top-right", "top right"),
                        ("bottom-left", "bottom left"), ("bottom-right", "bottom right"),
                        ("moving", "moving slowly")],
           "boxpos": [("bottom-left", "bottom left"), ("bottom-right", "bottom right"),
                      ("top-left", "top left"), ("top-right", "top right")]}
ACTIONS = {"new"}
AUTO_PERIOD = 300  # seconds per landscape in "auto" mode
# (key, label, indent); keys in CHOICES cycle through values, ACTIONS run on Enter, the rest are on/off
MENU = [("lang", "Language", 0), ("style", "Drawing", 0),
        ("scene", "Landscape", 0), ("cycle", "switch every", 1), ("regen", "new one every", 1),
        ("new", "Generate new now", 1),
        ("clock", "Time", 0), ("clockpos", "position (with date)", 1),
        ("seconds", "seconds", 1), ("blink", "blinking colon", 1),
        ("date", "Date", 0), ("bigdate", "large digits", 1),
        ("status", "Status table", 0), ("boxpos", "position", 1)] + [("st:" + n, n, 1) for n in STAT_ITEMS] + \
       [("sky", "Sun, moon, stars", 0), ("snow", "Snow", 0)]
DEFAULTS = {k: True for k, _, _ in MENU if k not in ACTIONS}
DEFAULTS.update(lang="uk", cycle="off", style="letters", seconds=False, scene="mountains", regen="15", clockpos="center", boxpos="bottom-left")


def cfg_path():
    if WIN:
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(base, "terminal-screensaver", "settings.json")


def valid(k, v):
    if k in CHOICES:
        return v in [c for c, _ in CHOICES[k]]
    return k in DEFAULTS and isinstance(v, bool)


def load_cfg():
    cfg = dict(DEFAULTS)
    try:
        with open(cfg_path()) as f:
            d = json.load(f)
        if d.get("scene") == "auto":            # old "all, every 5 min"
            d["scene"] = "mountains"
            d.setdefault("cycle", "5")
        cfg.update({k: v for k, v in d.items() if valid(k, v)})
    except Exception:
        pass
    return cfg


def save_cfg(cfg):
    try:
        os.makedirs(os.path.dirname(cfg_path()), exist_ok=True)
        with open(cfg_path(), "w") as f:
            json.dump(cfg, f, indent=1)
    except Exception:
        pass


# ---------------------------------------------------------------- system info
def rd(p, d=""):
    try:
        with open(p) as f:
            return f.read().strip()
    except Exception:
        return d


def num(s, d=0):
    try:
        return int(s)
    except Exception:
        return d


def gib(n):
    return "%.1fG" % (n / 2 ** 30)


PSEUDO_FS = {"squashfs", "iso9660", "udf", "tmpfs", "devtmpfs", "overlay", "ramfs", "autofs", "proc", "sysfs"}
SKIP_MOUNTS = ("/boot", "/snap", "/var/lib/docker", "/var/lib/containers", "/run", "/proc", "/sys", "/dev",
               "/System/Volumes")
DRIVE_SENSORS = ("nvme", "drivetemp")
MAX_DISKS = 6


def find_disks():
    """Mount points of real local disks: fixed drives on Windows, /dev/* mounts on Linux, volumes on macOS."""
    if WIN:
        k, out = ctypes.windll.kernel32, []
        mask = k.GetLogicalDrives()
        for i in range(26):
            if mask >> i & 1:
                root = chr(65 + i) + ":\\"
                if k.GetDriveTypeW(root) in (2, 3):          # removable, fixed
                    out.append(root)
        return out
    mounts = []
    if psutil:
        mounts = [(p.device, p.mountpoint, p.fstype) for p in psutil.disk_partitions(all=False)]
    elif os.path.exists("/proc/mounts"):
        for l in rd("/proc/mounts").splitlines():
            f = l.split()
            if len(f) >= 3:
                mounts.append((f[0], f[1].replace("\\040", " "), f[2]))
    elif sys.platform == "darwin":
        mounts = [("/dev/root", "/", "apfs")] + \
                 [("/dev/vol/" + v, "/Volumes/" + v, "") for v in sorted(os.listdir("/Volumes"))]
    out, devs = [], set()
    for dev, mnt, fs in sorted(mounts, key=lambda m: len(m[1])):   # shortest path first: "/" before binds
        if fs in PSEUDO_FS or not dev.startswith("/dev/") or dev.startswith("/dev/loop"):
            continue
        if (mnt != "/" and mnt.startswith(SKIP_MOUNTS)) or dev in devs:
            continue
        devs.add(dev)
        out.append(mnt)
    return out or ["/"]


class Stats:
    def __init__(self, disks):
        self.disks = disks
        self.prev = None
        self.fn = dict(zip(STAT_ITEMS, (self._os, self._uptime, self._cpu, self._load, self._mem,
                                        self._temp, self._battery, self._disks, self._ip)))
        if psutil:
            psutil.cpu_percent(None)  # first call always returns 0
        else:
            self.prev = self._cpu_times()

    def collect(self, cfg):
        s = []
        for name in STAT_ITEMS:
            if cfg.get("st:" + name, True):
                try:
                    s += self.fn[name]()
                except Exception:
                    pass
        return s

    def _os(self):
        name = {"Darwin": "macOS"}.get(platform.system(), platform.system())
        rel = platform.mac_ver()[0] if name == "macOS" else platform.release()
        return [("System", (name + " " + rel).strip(), False)]

    def _uptime(self):
        if psutil:
            up = time.time() - psutil.boot_time()
        elif WIN:
            f = ctypes.windll.kernel32.GetTickCount64
            f.restype = ctypes.c_ulonglong
            up = f() / 1000
        elif os.path.exists("/proc/uptime"):
            up = float(rd("/proc/uptime").split()[0])
        else:  # macOS / BSD: "{ sec = 1700000000, usec = 0 } ..."
            o = subprocess.run(["sysctl", "-n", "kern.boottime"], capture_output=True, text=True, timeout=2).stdout
            up = time.time() - int(o.split("sec =")[1].split(",")[0])
        up = int(up)
        return [("Uptime", T("%dd %dh %02dm") % (up // 86400, up % 86400 // 3600, up % 3600 // 60), False)]

    def _cpu_times(self):
        try:
            if WIN:
                ft = [ctypes.c_ulonglong() for _ in range(3)]
                if ctypes.windll.kernel32.GetSystemTimes(*[ctypes.byref(x) for x in ft]):
                    idle, kern, user = (x.value for x in ft)
                    return idle, kern + user  # kernel time includes idle
            else:
                v = [int(x) for x in rd("/proc/stat").splitlines()[0].split()[1:9]]
                return v[3] + v[4], sum(v)
        except Exception:
            return None

    def _cpu(self):
        if psutil:
            p = psutil.cpu_percent(None)
        else:
            cur, prev = self._cpu_times(), self.prev
            self.prev = cur
            if not cur or not prev or cur[1] <= prev[1]:
                return []
            p = 100 * (1 - (cur[0] - prev[0]) / (cur[1] - prev[1]))
        return [("CPU", T("%d%% of %d cores") % (p, os.cpu_count() or 1), p >= 90)]

    def _load(self):
        if not hasattr(os, "getloadavg"):
            return []
        return [("Load", "%.2f %.2f %.2f" % os.getloadavg(), False)]

    def _mem(self):
        if psutil:
            vm = psutil.virtual_memory()
            tot, avail = vm.total, vm.available
        elif WIN:
            class MS(ctypes.Structure):
                _fields_ = [("len", ctypes.c_ulong), ("load", ctypes.c_ulong)] + \
                           [(n, ctypes.c_ulonglong) for n in ("tot", "avail", "tp", "ap", "tv", "av", "ae")]
            m = MS()
            m.len = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            tot, avail = m.tot, m.avail
        else:
            mi = {}
            for l in rd("/proc/meminfo").splitlines():
                k, _, v = l.partition(":")
                mi[k] = num(v.split()[0]) * 1024 if v.split() else 0
            tot, avail = mi["MemTotal"], mi.get("MemAvailable", mi.get("MemFree", 0))
        pc = (tot - avail) * 100 // tot
        return [("Memory", T("%d%% of %s") % (pc, gib(tot)), pc >= 90)]

    def _temp(self):
        """CPU temperature if a CPU sensor exists, otherwise the hottest board/ACPI zone ("Temp")."""
        cpu, other = [], []
        if psutil and hasattr(psutil, "sensors_temperatures"):
            for name, lst in (psutil.sensors_temperatures() or {}).items():
                vals = [e.current for e in lst if e.current and 0 < e.current < 150]
                (cpu if name in CPU_SENSORS else other if name not in DRIVE_SENSORS else []).extend(vals)
        if not cpu and os.path.isdir("/sys/class/hwmon"):          # Linux without psutil
            for hw in os.listdir("/sys/class/hwmon"):
                d = "/sys/class/hwmon/" + hw
                name = rd(d + "/name")
                if name in DRIVE_SENSORS:
                    continue
                for f in os.listdir(d):
                    if f.startswith("temp") and f.endswith("_input"):
                        v = num(rd(d + "/" + f)) / 1000
                        if 0 < v < 150:
                            (cpu if name in CPU_SENSORS else other).append(v)
        if not cpu and os.path.isdir("/sys/class/thermal"):        # Linux/ARM thermal zones
            for z in os.listdir("/sys/class/thermal"):
                if z.startswith("thermal_zone"):
                    d = "/sys/class/thermal/" + z
                    v = num(rd(d + "/temp")) / 1000
                    if 0 < v < 150:
                        typ = rd(d + "/type")
                        (cpu if typ in CPU_SENSORS or typ == "x86_pkg_temp" else other).append(v)
        if not cpu and not other and WIN:                           # Windows: ACPI thermal zones (no admin)
            other = [k - 273.15 for k in self._win_thermal() if 200 < k < 420]
        if cpu:
            return [("CPU temp", "%d C" % max(cpu), max(cpu) >= 85)]
        if other:
            return [("Temp", "%d C" % max(other), max(other) >= 85)]
        return []

    def _win_thermal(self):
        """Kelvin readings of the "Thermal Zone Information" performance counter, via PDH."""
        if getattr(self, "_pdh", None) is False:
            return []
        pdh = ctypes.windll.pdh

        class FMT(ctypes.Structure):
            _fields_ = [("status", ctypes.c_ulong), ("value", ctypes.c_double)]

        class ITEM(ctypes.Structure):
            _fields_ = [("name", ctypes.c_wchar_p), ("fmt", FMT)]

        if getattr(self, "_pdh", None) is None:
            q, c = ctypes.c_void_p(), ctypes.c_void_p()
            if pdh.PdhOpenQueryW(None, None, ctypes.byref(q)) or pdh.PdhAddEnglishCounterW(
                    q, "\\Thermal Zone Information(*)\\Temperature", None, ctypes.byref(c)):
                self._pdh = False
                return []
            self._pdh = (q, c)
        q, c = self._pdh
        pdh.PdhCollectQueryData(q)
        size, count = ctypes.c_ulong(0), ctypes.c_ulong(0)
        pdh.PdhGetFormattedCounterArrayW(c, 0x200, ctypes.byref(size), ctypes.byref(count), None)  # 0x200 = double
        if not size.value:
            return []
        buf = ctypes.create_string_buffer(size.value)
        if pdh.PdhGetFormattedCounterArrayW(c, 0x200, ctypes.byref(size), ctypes.byref(count), buf):
            return []
        items = ctypes.cast(buf, ctypes.POINTER(ITEM))
        return [items[i].fmt.value for i in range(count.value) if items[i].fmt.status in (0, 1)]

    def _battery(self):
        pct = plugged = None
        if psutil and hasattr(psutil, "sensors_battery"):
            b = psutil.sensors_battery()
            if b:
                pct, plugged = b.percent, b.power_plugged
        elif os.path.isdir("/sys/class/power_supply"):
            for d in os.listdir("/sys/class/power_supply"):
                p = "/sys/class/power_supply/" + d
                typ = rd(p + "/type")
                if typ == "Battery" and pct is None and rd(p + "/capacity"):
                    pct = num(rd(p + "/capacity"))
                elif typ == "Mains":
                    plugged = rd(p + "/online") == "1"
        if pct is None:
            return []
        src = "" if plugged is None else T("mains, " if plugged else "battery, ")
        return [("Battery", "%s%d%%" % (src, pct), plugged is False and pct < 25)]

    def _disks(self):
        s, seen = [], set()
        for p in self.disks or find_disks():
            try:
                dev = os.stat(p).st_dev
                u = shutil.disk_usage(p)
            except OSError:
                continue
            if dev in seen or not u.total:       # same filesystem mounted twice
                continue
            seen.add(dev)
            pc = u.used * 100 // u.total
            name = p.rstrip("\\/") or "/"
            if len(name) > 7:
                name = os.path.basename(name)[:7]
            s.append(("Disk " + name, T("%d%%  free %s") % (pc, gib(u.free)), pc >= 90))
        return s[:MAX_DISKS]

    def _ip(self):
        # connect() on a UDP socket only picks the outgoing interface; nothing is sent
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("10.255.255.255", 1))
            ip = s.getsockname()[0]
        finally:
            s.close()
        return [("IP", ip, False)] if ip and not ip.startswith(("127.", "0.")) else []


# ---------------------------------------------------------------- terminal
def enable_vt():
    """Turn on ANSI escape processing in the Windows console."""
    if WIN:
        k = ctypes.windll.kernel32
        h = k.GetStdHandle(-11)
        m = ctypes.c_uint32()
        if k.GetConsoleMode(h, ctypes.byref(m)):
            k.SetConsoleMode(h, m.value | 0x0004)


NAMES = {"\x0f": "ctrl-o", "\x0e": "ctrl-n", "\r": "enter", "\n": "enter", " ": "space", "\x1b": "esc"}
ARROWS = {"A": "up", "B": "down", "C": "right", "D": "left",      # ANSI: ESC [ A
          "H": "up", "P": "down", "M": "right", "K": "left"}      # Windows: \xe0 H


def parse_keys(s):
    ks, i = [], 0
    while i < len(s):
        if s[i] == "\x1b" and s[i + 1:i + 2] in ("[", "O") and i + 2 < len(s):
            j = i + 2
            while j < len(s) - 1 and not s[j].isalpha() and s[j] != "~":
                j += 1
            ks.append(ARROWS.get(s[j], "other") if s[j] in "ABCD" else "other")
            i = j + 1
        else:
            ks.append(NAMES.get(s[i], s[i]))
            i += 1
    return ks


class Keys:
    """Waits up to `timeout` seconds (doubles as frame sleep) and returns the keys pressed."""
    def __enter__(self):
        self.fd = None
        if not WIN and sys.stdin.isatty():
            import termios
            self.fd = sys.stdin.fileno()
            self.old = termios.tcgetattr(self.fd)
            new = termios.tcgetattr(self.fd)
            # no line buffering, no echo, and no IEXTEN: on macOS/BSD it would eat Ctrl+O (DISCARD)
            new[3] &= ~(termios.ICANON | termios.ECHO | termios.IEXTEN)
            new[6][termios.VMIN], new[6][termios.VTIME] = 1, 0
            termios.tcsetattr(self.fd, termios.TCSAFLUSH, new)
        return self

    def __exit__(self, *a):
        if self.fd is not None:
            import termios
            termios.tcsetattr(self.fd, termios.TCSADRAIN, self.old)

    def wait(self, timeout):
        if WIN:
            end = time.time() + timeout
            while not msvcrt.kbhit():
                if time.time() >= end:
                    return []
                time.sleep(0.02)
            ks = []
            while msvcrt.kbhit():
                c = msvcrt.getwch()
                if c in ("\x00", "\xe0"):
                    ks.append(ARROWS.get(msvcrt.getwch(), "other"))
                else:
                    ks.append(NAMES.get(c, c))
            return ks
        if self.fd is None:
            time.sleep(timeout)
            return []
        import select
        if select.select([self.fd], [], [], timeout)[0]:
            return parse_keys(os.read(self.fd, 1024).decode("utf-8", "ignore"))
        return []


# ---------------------------------------------------------------- procedural helpers
def fbm(r, w, period, octaves=4, gain=0.5):
    """1-D fractal value noise: `octaves` layers of smooth random curves, each twice as fine. ~[-1, 1]."""
    out, amp, tot = [0.0] * w, 1.0, 0.0
    for o in range(octaves):
        p = max(1.0, period / 2 ** o)
        pts = [r.uniform(-1, 1) for _ in range(int(w / p) + 3)]
        off = r.uniform(0, p)
        for x in range(w):
            f = (x + off) / p
            i = int(f)
            t = f - i
            t = t * t * (3 - 2 * t)
            out[x] += amp * (pts[i] + (pts[i + 1] - pts[i]) * t)
        tot += amp
        amp *= gain
    return [v / tot for v in out]


def terrain(r, W, H, base, amp, period, ridged=False, octaves=4):
    """Heights (rows above the bottom) of a ridge line; ridged noise gives sharp alpine peaks."""
    n = fbm(r, W, period, octaves)
    if ridged:
        n = [1.2 - 3 * abs(v) for v in n]
    else:
        n = [v * 1.8 for v in n]
    return [min(H - 1, max(1, int(H * base + H * amp * v))) for v in n]


def mirror(art):
    t = str.maketrans("/\\()<>[]", "\\/)(><][")
    return [l[::-1].translate(t) for l in art]


def layer(put, hs, H, edge, fill, col, caps=None):
    """Draw a ridge line with /\\^_ edges, filled down to the bottom of the screen."""
    W = len(hs)
    for x in range(W):
        hx = hs[x]
        top = H - 1 - hx
        l = hs[x - 1] if x > 0 else hx
        r = hs[x + 1] if x < W - 1 else hx
        c = "^" if l < hx and r < hx else ("/" if l < hx else ("\\" if r < hx else "_"))
        put(x, top, c, "cap" if caps is not None and hx > caps else edge)
        for y in range(top + 1, H):
            put(x, y, fill if isinstance(fill, str) else fill(x, y), col)


def sprite(put, x, y, art, col):
    """Draw ASCII art with transparent spaces; col is a colour or a per-row list."""
    for i, l in enumerate(art):
        put(x, y + i, l.replace(" ", "\0"), col[i] if isinstance(col, list) else col)


def water(put, x, y, d, t, light, wp):
    """One cell of animated water, d rows below the horizon; sun/moon path under `light`."""
    if light and abs(x - light[0]) <= 1 + d // 2 and math.sin(x * 2.3 + d * 1.7 + t * 4) > 0.1:
        put(x, y, "=" if d else "-", "sun" if light[1] else "star")
    elif d == 0:
        put(x, y, "-", "far")
    else:
        v = math.sin(x * wp[0] - t * wp[1] + d * 1.3) + math.sin(x * wp[2] + t * wp[3] - d * 0.5)
        put(x, y, "~" if v > 0.9 else ("-" if v > 0 else " "), "crest" if v > 1.5 else "sea")


def wave_params(r):
    return r.uniform(0.25, 0.45), r.uniform(1.0, 2.0), r.uniform(0.08, 0.18), r.uniform(0.4, 1.0)


def make_birds(r, W, H, n):
    return [[r.uniform(0, W), r.uniform(1, H * 0.35), r.choice((-1, 1)) * r.uniform(2, 5), r.uniform(0, 6)]
            for _ in range(n)]


def draw_birds(put, birds, W, t, dt):
    for b in birds:
        b[0] += b[2] * dt
        b[1] += 0.4 * math.sin(t * 0.5 + b[3]) * dt
        if b[0] > W + 2:
            b[0] = -2
        elif b[0] < -2:
            b[0] = W + 2
        put(int(b[0]), int(b[1]), "v" if math.sin(t * 6 + b[3]) > 0 else "-", "bird")


def noise_str(r, chars, n=997):
    """Random texture string; index it with (x*31 + y*17) % n for a stable per-cell glyph."""
    return "".join(r.choice(chars) for _ in range(n))


# ---------------------------------------------------------------- landscapes
class Scene:
    def __init__(self, W, H, rnd):
        self.W, self.H, self.rnd = W, H, rnd
        self.birds = []
        self.build()

    def build(self):
        pass

    def draw(self, put, t, dt, day, light):
        """light: None, or (x, is_sun) of the sun/moon centre, for reflections."""
        pass


class Mountains(Scene):
    """2-3 ranges of alpine peaks or rounded hills, snow caps, pine forest, sometimes a lake."""
    def build(self):
        W, H, r = self.W, self.H, self.rnd
        ridged = r.random() < 0.6
        n = r.choice((2, 3, 3))
        styles = [("far", r.choice(".:"), "far"), ("rock", r.choice(".:'"), "rock"), ("near", r.choice("#%&"), "near")]
        if n == 2:
            styles = [styles[0], styles[2]]
        self.layers = []
        for i in range(n):
            k = i / (n - 1)
            base = 0.34 - 0.2 * k + r.uniform(-0.04, 0.04)
            amp = (0.13 - 0.06 * k) * r.uniform(0.7, 1.3)
            hs = terrain(r, W, H, base, amp, r.uniform(25, 70) * (1 - 0.4 * k), ridged and i < n - 1)
            caps = max(hs) - (max(hs) - min(hs)) * r.uniform(0.15, 0.45) if i < n - 1 else H
            self.layers.append((hs,) + styles[i] + (caps,))
        near = self.layers[-1][0]
        dens = r.uniform(0.1, 0.5) if r.random() < 0.65 else 0
        self.pines = [(x, r.choice((1, 1, 2))) for x in range(W) if r.random() < dens]
        self.lake = None
        if r.random() < 0.4:
            lw = r.randint(max(8, W // 6), max(9, W // 3))
            self.lake = (r.randrange(0, max(1, W - lw)), lw, r.randint(2, 4))
            self.wp = wave_params(r)
        self.birds = make_birds(r, W, H, r.randint(0, 4))

    def draw(self, put, t, dt, day, light):
        H = self.H
        for hs, edge, fill, col, caps in self.layers:
            layer(put, hs, H, edge, fill, col, caps)
        near = self.layers[-1][0]
        for x, h in self.pines:
            top = H - 1 - near[x]
            put(x, top - 1, "A", "near")
            if h > 1:
                put(x, top - 2, "^", "near")
        if self.lake:
            x0, lw, depth = self.lake
            for j in range(depth):                         # trapezoid: narrower towards the viewer
                y = H - depth + j
                for x in range(x0 + 2 * j, x0 + lw - 2 * j):
                    water(put, x, y, j, t, light if light and x0 <= light[0] < x0 + lw else None, self.wp)
        if day:
            draw_birds(put, self.birds, self.W, t, dt)


class City(Scene):
    """Skyline with lit windows, varied roofs, an optional TV tower, cars or a river with reflections."""
    def build(self):
        W, H, r = self.W, self.H, self.rnd
        self.gy = gy = H - 3                       # lowest row of the buildings; 2 rows of street/river
        self.river = r.random() < 0.35
        self.backfill = r.choice(".:")
        hb = r.uniform(0.3, 0.6)
        self.back, x = [], -r.randrange(4)
        while x < W:
            w, h = r.randint(3, 9), max(3, int(r.uniform(0.2, hb) * H))
            lit = [(x + r.randrange(w), gy - r.randrange(h)) for _ in range(w * h // 14)]
            self.back.append((x, w, h, lit))
            x += w
        wmin = r.randint(5, 8)
        wmax, hmax, gap = wmin + r.randint(3, 9), r.uniform(0.25, 0.45), r.randint(0, 3)
        sx, sy, litp = r.choice((2, 2, 3)), r.choice((1, 2, 2)), r.uniform(0.25, 0.6)
        self.front, x = [], -r.randrange(6)
        while x < W:
            w, h = r.randint(wmin, wmax), max(4, int(r.uniform(0.1, hmax) * H))
            roof = r.choice(("flat", "flat", "spire", "antenna", "stepped", "dome"))
            if roof == "spire" and w > 10:
                roof = "dome"
            self.front.append((x, w, h, roof, r.uniform(0, 6)))
            x += w + r.randint(0, gap)
        self.win = {}
        for bx, w, h, _, _ in self.front:
            for wy in range(gy - h + 3, gy, sy):
                for wx in range(bx + 2, bx + w - 2, sx):
                    self.win[(wx, wy)] = r.random() < litp
        self.wkeys = list(self.win)
        self.tower = None
        if r.random() < 0.4:
            self.tower = (r.randrange(W // 6, W - W // 6), int(H * r.uniform(0.5, 0.7)))
        self.wp = wave_params(r)
        self.cars = [] if self.river else [
            [r.uniform(-10, W + 10), d, r.uniform(5, 12), y, "car%d" % r.randrange(5)]
            for d, y in ((1, H - 2), (-1, H - 1)) for _ in range(max(1, r.randint(1, 3) * W // 40))]
        self.birds = make_birds(r, W, H, r.randint(0, 2))

    def draw(self, put, t, dt, day, light):
        W, H, gy, r = self.W, self.H, self.gy, self.rnd
        for bx, w, h, lit in self.back:
            for y in range(gy - h + 1, gy + 1):
                put(bx, y, self.backfill * w, "far")
            if not day:
                for x, y in lit:
                    put(x, y, "'", "star")
        if self.tower:
            tx, th = self.tower
            top = gy - th + 1
            for y in range(top + 1, gy + 1):
                put(tx, y, "||", "bld")
            pod = top + th // 4
            put(tx - 2, pod, "(====)", "bld")
            put(tx - 1, pod + 1, "\\__/", "bld")
            if not day:
                put(tx - 1, pod, "::::", "win")
            put(tx, top, "*" if math.sin(t * 2.5) > 0 else ".", "red")
        if not day and self.wkeys and r.random() < dt * 4:     # someone switches a light on/off
            k = r.choice(self.wkeys)
            self.win[k] = not self.win[k]
        for bx, w, h, roof, ph in self.front:
            top = gy - h + 1
            put(bx, top, "+" + "-" * (w - 2) + "+", "bld")
            for y in range(top + 1, gy + 1):
                put(bx, y, "|" + " " * (w - 2) + "|", "bld")
            mid = bx + w // 2
            if roof == "antenna":
                put(mid, top - 1, "|", "bld")
                put(mid, top - 2, "*" if math.sin(t * 3 + ph) > 0 else ".", "red")
            elif roof == "spire":
                for k in range(w):
                    lx, rx = bx + 1 + k, bx + w - 2 - k
                    if lx > rx:
                        break
                    put(lx, top - 1 - k, "/" if lx < rx else "^", "bld")
                    if lx < rx:
                        put(rx, top - 1 - k, "\\", "bld")
            elif roof == "stepped":
                sw = max(3, w - 4)
                put(bx + (w - sw) // 2, top - 2, "+" + "-" * (sw - 2) + "+", "bld")
                put(bx + (w - sw) // 2, top - 1, "|" + " " * (sw - 2) + "|", "bld")
            elif roof == "dome":
                put(bx + 1, top - 1, "/" + "-" * (w - 4) + "\\", "bld")
                if w >= 8:
                    put(bx + 3, top - 2, "_" * (w - 6), "bld")
        for (x, y), on in self.win.items():
            if day:
                put(x, y, "#", "glass")
            else:
                put(x, y, "#" if on else ".", "win" if on else "bld")
        if self.river:
            for y in (H - 2, H - 1):
                for x in range(W):
                    water(put, x, y, y - H + 3, t, light, self.wp)
            if not day:                                   # lit windows shimmer in the water
                for x in {x for (x, _), on in self.win.items() if on}:
                    for y in (H - 2, H - 1):
                        if math.sin(t * 4 + x * 1.7 + y * 2) > 0.2:
                            put(x, y, "|" if y == H - 2 else "'", "win")
        else:
            put(0, H - 2, " " * W, None)
            put(0, H - 1, " " * W, None)
            for c in self.cars:
                c[0] += c[1] * c[2] * dt
                if c[1] > 0 and c[0] > W + 5:
                    c[0], c[2] = -5 - r.uniform(0, W * 0.4), r.uniform(5, 12)
                elif c[1] < 0 and c[0] < -6:
                    c[0], c[2] = W + 5 + r.uniform(0, W * 0.4), r.uniform(5, 12)
                x, y = int(c[0]), c[3]
                put(x, y, "[##]", c[4])
                if not day:  # headlights ahead, red tail light behind
                    put(x + 4 if c[1] > 0 else x - 1, y, "=", "win")
                    put(x - 1 if c[1] > 0 else x + 4, y, ".", "red")
        if day:
            draw_birds(put, self.birds, W, t, dt)


class Sea(Scene):
    """Waves, a sun/moon path, surf on a curved beach, islands, lighthouse, sailboats, palms, gulls."""
    def build(self):
        W, H, r = self.W, self.H, self.rnd
        self.y0 = y0 = int(H * r.uniform(0.48, 0.62))                # horizon row
        sb = r.uniform(1.5, 4.0)
        self.shore = [max(y0 + 3, min(H - 1, int(H - sb - 2.5 * v))) for v in fbm(r, W, r.uniform(20, 60), 3)]
        self.surf = r.uniform(0.5, 1.2)
        self.sand = noise_str(r, " " * r.randint(3, 7) + "..,.:'`")
        self.wp = wave_params(r)
        self.islands = []
        for _ in range(r.choice((0, 0, 1, 1, 2))):
            w, h = r.randint(8, max(9, W // 4)), r.randint(1, 3)
            x0 = r.randrange(-w // 3, max(1, W - w // 2))
            self.islands.append((x0, [max(0, round(h * math.sin(math.pi * (i + 0.5) / w) ** 0.6 + r.uniform(-0.3, 0.3)))
                                      for i in range(w)]))
        self.lh = None
        if r.random() < 0.65:
            if self.islands and r.random() < 0.5:
                x0, hs = self.islands[0]
                self.lh = (x0 + len(hs) // 2 - 3, y0 - max(hs), False)
            else:
                self.lh = (r.choice((r.randint(3, max(4, W // 4)), r.randint(W * 3 // 4, max(W * 3 // 4 + 1, W - 10)))),
                           y0, True)
        self.boats = []
        for _ in range(r.choice((0, 1, 1, 2, 3))):
            v = r.choice((-1, 1)) * r.uniform(0.4, 1.3)
            self.boats.append([r.uniform(0, W), v, y0 - 2 + r.choice((0, 1)), BOAT if v > 0 else mirror(BOAT)])
        self.palms = [(r.randrange(2, max(3, W - 10)), r.random() < 0.5) for _ in range(r.choice((0, 0, 1, 2)))]
        self.birds = make_birds(r, W, H, r.randint(0, 5))

    def draw(self, put, t, dt, day, light):
        W, H, y0 = self.W, self.H, self.y0
        for x in range(W):
            wl = self.shore[x] + int(round(self.surf * math.sin(t * 0.8 + x * 0.06)))  # surf runs up/down
            for y in range(y0, H):
                if y >= wl:
                    put(x, y, self.sand[(x * 31 + y * 17) % 997], "sand")
                elif y == wl - 1 and y > y0:
                    put(x, y, "~" if math.sin(x * 0.9 + t * 3) > -0.3 else ".", "cap")
                else:
                    water(put, x, y, y - y0, t, light, self.wp)
        for x0, hs in self.islands:
            for i, hh in enumerate(hs):
                if hh > 0:
                    l = hs[i - 1] if i > 0 else 0
                    rr = hs[i + 1] if i < len(hs) - 1 else 0
                    put(x0 + i, y0 - hh, "^" if l < hh > rr else ("/" if l < hh else ("\\" if rr < hh else "_")), "hill")
                    for y in range(y0 - hh + 1, y0 + 1):
                        put(x0 + i, y, ".", "hill")
        for b in self.boats:
            b[0] += b[1] * dt
            if b[0] > W + 2:
                b[0] = -10.0
            elif b[0] < -10:
                b[0] = W + 2.0
            sprite(put, int(b[0]), b[2], b[3], ["cap", "cap", "trunk", "trunk"])
        if self.lh:
            lx0, base, rock = self.lh
            ly = base - len(LIGHTHOUSE) + 1
            if rock:
                put(lx0 - 2, base + 1, "/^^^^^^^\\", "rock")
            sprite(put, lx0, ly, LIGHTHOUSE, ["cap", "cap", "red", "cap", "red", "cap", "cap"])
            if not day:                                   # rotating beam
                ph = (t % 6) / 6
                put(lx0 + 2, ly + 1, "**" if ph < 0.25 or 0.5 <= ph < 0.75 else "[]", "win")
                beam = "= - -  -   -"
                if ph < 0.25:
                    put(lx0 + 1 - len(beam), ly + 1, beam[::-1], "win")
                elif 0.5 <= ph < 0.75:
                    put(lx0 + 5, ly + 1, beam, "win")
            else:
                put(lx0 + 2, ly + 1, "[]", "bld")
        for px, flip in self.palms:
            sprite(put, px, H - len(PALM), mirror(PALM) if flip else PALM, ["grass2", "grass2", "trunk", "trunk", "trunk"])
        if day:
            draw_birds(put, self.birds, W, t, dt)


class Meadow(Scene):
    """Rolling hills, distant forest, grass in the wind, flowers, trees, a cottage, fence, fireflies."""
    def build(self):
        W, H, r = self.W, self.H, self.rnd
        self.far = terrain(r, W, H, r.uniform(0.25, 0.36), r.uniform(0.03, 0.06), r.uniform(30, 80))
        self.near = terrain(r, W, H, r.uniform(0.12, 0.2), r.uniform(0.015, 0.04), r.uniform(40, 100), octaves=3)
        self.forest = [x for x in range(W) if r.random() < 0.6] if r.random() < 0.5 else []
        self.grass = noise_str(r, " " * r.randint(2, 6) + ",.'\"`")
        self.wind = (r.uniform(1.0, 2.5), r.uniform(0.15, 0.4))
        pal = r.sample(["fl0", "fl1", "fl2", "fl3"], r.randint(1, 4))
        glyphs = r.choice(("*o@", "*%", "o@", "*o@%", "*"))
        self.flowers = []
        for _ in range(int(W * H * r.uniform(0.01, 0.05))):
            x = r.randrange(W)
            top = H - 1 - self.near[x]
            if top + 2 < H:
                self.flowers.append((x, r.randrange(top + 2, H), r.choice(glyphs), r.choice(pal)))
        used = set()
        self.house = None
        if r.random() < 0.5:
            hx = r.randrange(2, max(3, W - 12))
            self.house = hx
            used.update(range(hx - 2, hx + 10))
        self.trees = []
        for _ in range(r.randint(0, max(1, W // 18))):
            art, fol = r.choice(TREES)
            x = r.randrange(0, max(1, W - len(art[0])))
            span = range(x, x + len(art[0]))
            if not used.intersection(span):
                used.update(span)
                self.trees.append((x, art, fol))
        self.fence = None
        if r.random() < 0.4:
            a = r.randrange(0, max(1, W - 20))
            self.fence = (a, min(W, a + r.randint(15, max(16, W // 2))))
        self.flies = [[r.uniform(0, W), r.uniform(H * 0.45, H - 1), r.uniform(0, 6)]
                      for _ in range(r.randint(max(2, W // 16), max(3, W // 6)))]
        self.birds = make_birds(r, W, H, r.randint(0, 4))

    def draw(self, put, t, dt, day, light):
        W, H, r = self.W, self.H, self.rnd
        layer(put, self.far, H, "hill", ".", "hill")
        for x in self.forest:
            put(x, H - 2 - self.far[x], "A", "hill")
        sp, wl = self.wind
        for x in range(W):
            top = H - 1 - self.near[x]
            s = math.sin(t * sp - x * wl)                       # wind gusts run across the grass
            put(x, top, "/" if s > 0.4 else ("\\" if s < -0.4 else "|"), "grass2")
            for y in range(top + 1, H):
                put(x, y, self.grass[(x * 31 + y * 17) % 997], "grass")
        if self.fence:
            for x in range(*self.fence):
                put(x, H - 2 - self.near[x], "+" if (x - self.fence[0]) % 4 == 0 else "-", "trunk")
        for x, y, g, c in self.flowers:
            put(x, y, g, c)
        if self.house is not None:
            hx = self.house
            base = H - 1 - min(self.near[hx:hx + 8] or [self.near[-1]])
            y = base - len(HOUSE) + 1
            sprite(put, hx, y, HOUSE, ["roof", "roof", "roof", "bld", "bld"])
            put(hx + 3, y + 3, "[]", "glass" if day else "win")
        for x, art, fol in self.trees:
            base = H - 1 - self.near[min(W - 1, x + len(art[0]) // 2)]
            sprite(put, x, base - len(art) + 1, art, ["grass2"] * fol + ["trunk"] * (len(art) - fol))
        if not day:
            for f in self.flies:
                f[0] = (f[0] + r.uniform(-3, 3) * dt) % W
                f[1] = min(H - 1, max(H * 0.4, f[1] + r.uniform(-2, 2) * dt))
                v = math.sin(t * 2.5 + f[2])
                if v > 0.2:
                    put(int(f[0]), int(f[1]), "*" if v > 0.8 else ".", "win")
        else:
            draw_birds(put, self.birds, W, t, dt)


SCENES = dict(zip(SCENE_NAMES, (Mountains, City, Sea, Meadow)))


# ---------------------------------------------------------------- sky, clock, menu, output
def big(text):
    rows = [""] * 5
    for ch in text:
        for i in range(5):
            rows[i] += "".join(c * 2 for c in DIG[ch][i]) + "  "
    return [r[:-2] for r in rows]


def sky(lat, lon):
    """(is_day, fraction of the current day/night arc already passed)."""
    t = time.localtime()
    h = t.tm_hour + t.tm_min / 60 + t.tm_sec / 3600
    dec = 23.44 * math.sin(math.radians(360 / 365 * (t.tm_yday - 81)))
    c = -math.tan(math.radians(lat)) * math.tan(math.radians(dec))
    ha = math.degrees(math.acos(max(-1.0, min(1.0, c)))) / 15
    noon = 12 - lon / 15 + (t.tm_gmtoff or 0) / 3600
    rise, sets = noon - ha, noon + ha
    if sets - rise >= 24:                      # polar day
        return True, (h - noon + 12) % 24 / 24
    if sets - rise <= 0:                       # polar night
        return False, (h - noon) % 24 / 24
    if (h - rise) % 24 < sets - rise:
        return True, (h - rise) % 24 / (sets - rise)
    return False, (h - sets) % 24 / (24 - (sets - rise))


def render(ch, co, prev, W, H):
    """Escape sequences for the cells that changed since the previous frame."""
    buf, last, cur = [], -1, None
    for y in range(H):
        row, crow = ch[y], co[y]
        prow = prev[y] if prev else None
        for x in range(W - 1 if y == H - 1 else W):  # never touch bottom-right: it would scroll
            c, k = row[x], crow[x]
            if prow is not None and prow[x] == (c, k):
                continue
            if cur != (x, y):
                buf.append("\033[%d;%dH" % (y + 1, x + 1))
            if k != last:
                buf.append(C[k])
                last = k
            buf.append(c)
            cur = (x + 1, y)
    return "".join(buf)


def clock_rows(cfg, now, t0, W, H):
    """Big-digit (or plain text) rows for time and date, according to the settings."""
    time_rows = date_rows = []
    if cfg["clock"]:
        sep = " " if cfg["blink"] and int(t0) % 2 else ":"
        fmt = "%H" + sep + "%M" + (sep + "%S" if cfg["seconds"] else "")
        time_rows = big(time.strftime(fmt, now))
        if len(time_rows[0]) > W - 6 and cfg["seconds"]:          # too wide: drop seconds
            time_rows = big(time.strftime("%H" + sep + "%M", now))
        if len(time_rows[0]) > W - 6 or H < 9:                     # still too wide: plain text
            time_rows = [time.strftime("%H:%M:%S" if cfg["seconds"] else "%H:%M", now)]
    if cfg["date"]:
        date_rows = [date_text(now)]
        if cfg["bigdate"]:
            b = big(time.strftime("%d-%m-%y", now))
            if len(b[0]) <= W - 6 and H >= 24:
                date_rows = b
    return time_rows, date_rows


def clock_pos(pos, W, H, bw, bh, t):
    """Top-left corner of the time/date block for the chosen position."""
    left, right, top, bottom = 4, W - bw - 4, 2, H - bh - 2
    mx, my = (W - bw) // 2, (H - bh) // 2
    if right < left:                       # too narrow / too low for corners: centre that axis
        left = right = mx
    if bottom < top:
        top = bottom = my
    if pos == "moving":                    # slow Lissajous drift, one loop every ~8 minutes
        return (int(left + (right - left) * (0.5 + 0.5 * math.sin(t * 0.013))),
                int(top + (bottom - top) * (0.5 + 0.5 * math.sin(t * 0.021 + 1))))
    x = left if "left" in pos else (right if "right" in pos else mx)
    y = top if pos.startswith("top") else (bottom if pos.startswith("bottom") else my)
    return x, y


def overlap(a, b):
    """Do rectangles (x, y, w, h) intersect?"""
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def draw_menu(put, cfg, sel, W, H):
    mw = 50
    vis = max(1, min(len(MENU), H - 7))                       # rows of items that fit
    top = min(max(0, sel - vis // 2), len(MENU) - vis)
    mh = vis + 6
    mx, my = (W - mw) // 2, max(0, (H - mh) // 2)
    put(mx, my, "+" + "-" * (mw - 2) + "+", "box")
    for y in range(my + 1, my + mh - 1):
        put(mx, y, "|", "box")
        put(mx + 1, y, " " * (mw - 2), None)
        put(mx + mw - 1, y, "|", "box")
    put(mx, my + mh - 1, "+" + "-" * (mw - 2) + "+", "box")
    put(mx + 3, my + 1, T("Settings"), "title")
    for i in range(vis):
        n = top + i
        key, label, ind = MENU[n]
        label = T(label)
        if key in ACTIONS:
            line = "  " * ind + ">>  " + label
        elif key in CHOICES:
            line = "  " * ind + label + ":  < %s >" % T(dict(CHOICES[key])[cfg[key]])
        else:
            line = "  " * ind + "[%s] " % ("x" if cfg[key] else " ") + label
        put(mx + 3, my + 3 + i, line[:mw - 6].ljust(mw - 6), "sel" if n == sel else ("val" if ind == 0 else "lbl"))
    if top > 0:
        put(mx + mw - 3, my + 3, "^", "hint")
    if top + vis < len(MENU):
        put(mx + mw - 3, my + 2 + vis, "v", "hint")
    put(mx + 3, my + mh - 2, T("Arrows Space  Esc - save & close")[:mw - 6], "hint")


def run(a, out, keys, cfg):
    global LANG
    stats = Stats(a.disk)             # None: find all local disks automatically (re-checked, so USB disks appear)
    title = a.title or platform.node() or "this computer"
    rnd = random.Random()             # animation (twinkling, snow)
    gen = random.Random(a.seed)       # landscape generation; --seed makes it repeatable
    W = H = 0
    prev, st, st_t, tw_t = None, [], 0.0, 0.0
    menu = None                       # index of the selected menu item while the menu is open
    frame = 1.0 / max(1, a.fps)
    t_end = time.time() + a.seconds if a.seconds else None
    last_t = time.time()
    scene, scene_name, born, want_new = None, None, 0.0, False
    paused, ta, switched = False, time.time(), time.time()   # ta: animation clock, stops on pause
    while True:
        t0 = time.time()
        dt, last_t = min(t0 - last_t, 0.5), t0
        if t_end and t0 >= t_end:
            return
        LANG = cfg["lang"]
        adt = 0.0 if paused else dt
        ta += adt
        if cfg["cycle"] != "off" and cfg["scene"] in SCENES and not paused and menu is None \
                and t0 - switched >= int(cfg["cycle"]) * 60:
            cfg["scene"], switched = SCENE_NAMES[(SCENE_NAMES.index(cfg["scene"]) + 1) % len(SCENE_NAMES)], t0
        w, h = shutil.get_terminal_size((100, 30))
        if (w, h) != (W, H):
            W, H = max(w, 10), max(h, 5)
            LH = H - 1            # the last row belongs to the key hint
            scene = None              # regenerated for the new size
            stars = [(rnd.randrange(W), rnd.randrange(1, max(2, int(LH * 0.6)))) for _ in range(W * H // 60)]
            glyphs = []
            flakes = [[rnd.uniform(0, W), rnd.uniform(0, LH), rnd.uniform(0.3, 1.0)] for _ in range(W * H // 50)]
            prev, tw_t = None, 0.0
            out.write("\033[0m\033[2J")
        if cfg["status"] and t0 - st_t >= 3:
            st, st_t = stats.collect(cfg), t0
        if t0 - tw_t >= 1:  # stars twinkle once a second, independent of fps
            glyphs = [rnd.random() for _ in stars]
            tw_t = t0

        ch = [[" "] * W for _ in range(H)]
        co = [[None] * W for _ in range(H)]

        def put(x, y, s, c):
            if 0 <= y < H:
                for i, cc in enumerate(s):
                    if 0 <= x + i < W and cc != "\0":
                        ch[y][x + i] = cc
                        co[y][x + i] = c

        # sky
        day, sf = sky(a.lat, a.lon)
        light = None
        if cfg["sky"]:
            if not day:
                for (x, y), r in zip(stars, glyphs):
                    put(x, y, "*" if r < 0.03 else ("+" if r < 0.08 else "."), "star2" if r < 0.08 else "star")
            art, key = (SUN, "sun") if day else (MOON, "moon")
            if cfg["style"] != "letters":
                art = SUN_B if day else MOON_B
                if cfg["style"] == "dots":
                    art = [l.translate(BIG_ART) for l in art]
            aw = max(len(l) for l in art)
            sx = 2 + int(sf * max(0, W - aw - 4))
            sy = 1 + int((1 - math.sin(math.pi * sf)) * LH * 0.22)
            for i, l in enumerate(art):
                put(sx, sy + i, l.replace(" ", "\0"), key)
            light = (sx + aw // 2, day)

        # landscape: a fresh one on start, resize, change of type, Ctrl+N, or by the regen timer
        name = cfg["scene"]
        if name in SCENES:
            period = int(cfg["regen"]) * 60 if cfg["regen"] != "off" else 0
            if scene is None or scene_name != name or want_new or (period and t0 - born >= period):
                scene = SCENES[name](W, LH, random.Random(gen.randrange(2 ** 32)))
                scene_name, born, want_new = name, t0, False
            scene.draw(put, ta, adt, day, light)

        # snow (keeps falling while hidden, so it reappears naturally)
        for f in flakes:
            f[1] += f[2] * 2.5 * adt
            f[0] += 1.2 * math.sin(ta + f[1] / 4) * f[2] * adt
            if f[1] >= LH:
                f[0], f[1] = rnd.uniform(0, W), 0.0
            if cfg["snow"]:
                put(int(f[0]) % W, int(f[1]), "*" if f[2] > 0.75 else ".", "snow")

        # status box: corner from the settings
        rows = st if cfg["status"] else []
        bh = len(rows) + 4
        box = None                                   # (x, y) of the status box
        if rows and W >= BW + 6 and LH >= bh + 3:
            bp = cfg["boxpos"]
            box = (3 if "left" in bp else W - BW - 3, 1 if bp.startswith("top") else LH - 1 - bh)

        # time + date: position from the settings, moved out of the status box's way if they collide
        time_rows, date_rows = clock_rows(cfg, time.localtime(t0), t0, W, LH)
        block = time_rows + ([""] if time_rows and date_rows else []) + date_rows
        if block:
            bw_, bh_ = max(len(l) for l in block), len(block)
            cx, cy = clock_pos(cfg["clockpos"], W, LH, bw_, bh_, t0)
            if box and overlap((cx - 3, cy - 1, bw_ + 6, bh_ + 2), (box[0], box[1], BW, bh)):
                cy = box[1] - bh_ - 2 if box[1] > cy else box[1] + bh + 1   # above / below the box
                if cy < 1 or cy + bh_ > LH - 1:
                    box = None                       # no room for both: drop the box
                    cx, cy = clock_pos(cfg["clockpos"], W, LH, bw_, bh_, t0)
            for y in range(cy - 1, cy + bh_ + 1):
                put(cx - 3, y, " " * (bw_ + 6), None)
            for i, l in enumerate(block):
                put(cx + (bw_ - len(l)) // 2, cy + i, l, "clock" if i < len(time_rows) else "date")

        if box:
            bx, by = box
            put(bx, by, "+" + "-" * (BW - 2) + "+", "box")
            for y in range(by + 1, by + bh - 1):
                put(bx, y, "|" + " " * (BW - 2) + "|", "box")
            put(bx, by + bh - 1, "+" + "-" * (BW - 2) + "+", "box")
            put(bx + 3, by + 1, title[:BW - 6], "title")
            for i, (k, v, bad) in enumerate(rows):
                put(bx + 3, by + 3 + i, T_label(k)[:12], "lbl")
                put(bx + 16, by + 3 + i, str(v)[:BW - 18], "warn" if bad else "val")

        if menu is not None:
            draw_menu(put, cfg, menu, W, LH)
        hint = hint_text(W, [("O", "menu"), ("P", "next"), ("N", "new"), ("G", "drawing"), ("S", "status"),
                             ("C", "time"), ("D", "date"), ("U", "language"), ("Space", "pause")], a.stay)
        ch[H - 1], co[H - 1] = [" "] * W, [None] * W
        put(max(0, (W - len(hint)) // 2), H - 1, hint, "lbl")

        ch = restyle(ch, co, cfg["style"], W, H)
        out.write(render(ch, co, prev, W, H))
        out.flush()
        prev = [list(zip(ch[y], co[y])) for y in range(H)]

        for k in keys.wait(max(0.0, frame - (time.time() - t0))):
            if len(k) == 1:
                k = LAYOUT.get(k.lower(), k.lower())
            if k == "\x03":
                return
            key, step = None, -1 if k == "left" else 1
            if menu is not None:
                if k in ("esc", "ctrl-o", "o", "m", "q"):
                    menu = None
                    save_cfg(cfg)
                elif k in ("up", "k", "w"):
                    menu = (menu - 1) % len(MENU)
                elif k in ("down", "j", "s"):
                    menu = (menu + 1) % len(MENU)
                elif k in ("space", "enter", "left", "right"):
                    key = MENU[menu][0]
            elif k in ("ctrl-o", "o", "m"):
                menu = 0
            elif k in ("ctrl-n", "n"):
                want_new = True
            elif k in ("p", "left", "right"):
                key = "scene"
            elif k in ("g", "u", "s", "c", "d"):
                key = {"g": "style", "u": "lang", "s": "status", "c": "clock", "d": "date"}[k]
            elif k == "space":
                paused = not paused
            elif not a.stay:
                return
            if key == "new":
                want_new = True
            elif key:
                if key in CHOICES:
                    vals = [v for v, _ in CHOICES[key]]
                    cfg[key] = vals[(vals.index(cfg[key]) + step) % len(vals)]
                else:
                    cfg[key] = not cfg[key]
                st_t = 0.0                      # refresh status rows right away
                if key in ("scene", "cycle"):
                    switched = t0
                if menu is None:
                    save_cfg(cfg)


def main():
    env = os.environ.get
    p = argparse.ArgumentParser(description="Terminal screensaver with procedural landscapes, clock and "
                                            "system status. Ctrl+O - settings, Ctrl+N - new landscape.")
    p.add_argument("--style", choices=[c for c, _ in CHOICES["style"]], help="drawing (also the G key)")
    p.add_argument("--scene", choices=[c for c, _ in CHOICES["scene"]] + ["auto"], help="landscape (also in the Ctrl+O menu)")
    p.add_argument("--lang", choices=["uk", "en"], help="interface language (also the U key)")
    p.add_argument("--seed", type=int, help="random seed: the same seed gives the same sequence of landscapes")
    p.add_argument("--lat", type=float, default=float(env("SCREENSAVER_LAT", 50.45)), help="latitude for sun/moon")
    p.add_argument("--lon", type=float, default=float(env("SCREENSAVER_LON", 30.52)), help="longitude for sun/moon")
    p.add_argument("--fps", type=int, default=8, help="frames per second (default 8)")
    p.add_argument("--disk", action="append", help="disk/mount to show (repeatable; default: all local disks)")
    p.add_argument("--title", help="status box title (default: hostname)")
    p.add_argument("--no-status", action="store_true", help="hide the status box this time")
    p.add_argument("--no-snow", action="store_true", help="no snowfall this time")
    p.add_argument("--stay", action="store_true", help="do not exit on key press (only Ctrl+C)")
    p.add_argument("--seconds", type=float, default=0, help="exit automatically after N seconds")
    p.add_argument("--reset", action="store_true", help="forget saved display settings")
    a = p.parse_args()

    cfg = dict(DEFAULTS) if a.reset else load_cfg()
    if a.reset:
        save_cfg(cfg)
    if a.style:
        cfg["style"] = a.style
    if a.lang:
        cfg["lang"] = a.lang
    if a.scene == "auto":
        cfg["cycle"] = "5"
    elif a.scene:
        cfg["scene"] = a.scene
    if a.no_status:
        cfg["status"] = False
    if a.no_snow:
        cfg["snow"] = False

    enable_vt()
    out = sys.stdout
    if hasattr(out, "reconfigure"):
        out.reconfigure(encoding="utf-8", errors="replace")
    linux_console = env("TERM") == "linux"
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    # alternate screen, hide cursor; on the bare Linux console also stop screen blanking
    out.write("\033[?1049h\033[?25l\033[2J" + ("\033[9;0]" if linux_console else ""))
    out.flush()
    try:
        with Keys() as keys:
            run(a, out, keys, cfg)
    except KeyboardInterrupt:
        pass
    finally:
        out.write("\033[0m\033[2J\033[H\033[?25h\033[?1049l" + ("\033[9;10]" if linux_console else ""))
        out.flush()


if __name__ == "__main__":
    main()
