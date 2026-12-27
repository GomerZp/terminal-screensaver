#!/usr/bin/env python3
"""ASCII planets for the terminal: a rotating Earth (coastlines, clouds, city lights, the Moon)
Mars (dark plains, polar caps, volcanoes, Phobos and Deimos), Venus, Jupiter with its four big moons,
Saturn with rings, or the Sun. Stars, a big clock and system status.

Single file, no required dependencies. Linux, macOS, Windows 10+. Draws with letters or block characters.
For richer stats:  pip install psutil

Keys (the same in screensaver.py and planet.py, also in the Russian and Ukrainian layouts):
  O, M or Ctrl+O - settings menu (Up/Down - move, Left/Right/Space - change, Esc - close and save)
  P - next landscape / planet    G - letters / blocks / braille dots    U - language
  S - status    C - time    D - date    Space - pause    any other key - exit
  N - next planet    L - light: side / real sun    arrows - spin and tilt

  python3 planet.py                     # one turn in 60 seconds
  python3 planet.py --planet mars     # earth mars venus jupiter saturn sun
  python3 planet.py --turn 180          # slower
  python3 planet.py --light real        # day and night as they are right now
  python3 planet.py --stay --fps 4      # only Ctrl+C exits, less CPU
"""
import os, sys, time, random, math, shutil, signal, argparse, zlib, base64, json, socket, platform, subprocess

try:
    import psutil
except ImportError:
    psutil = None

WIN = os.name == "nt"
if WIN:
    import ctypes, msvcrt

# Land mask, 360x180 cells of 1 degree, 1 bit each (Natural Earth, public domain)
LAND = zlib.decompress(base64.b85decode(
    'c-rlm&5ImG6u@6kZMG*kZZ8RFz_>l)AvY5dWCQE=c=P6;-'
    '~`XYfQMZnY_}KpU?5iy;^r@q92G<w7FloWQM}k;MLjH}mIduiI#s^v?&|vN$qZgoFw1QBZ(hH8U-'
    'h~Q;Ki6T2+tP5f`nIagX5nCM#A|SuZO&{(#uAiv$SSudu2P$@o&`w7jX@v(t%PY9XseKzRmeT%`%}s&%0ZtGr8+9`mhSQlnh(5?%'
    'tL&xx<%^c|{t@6TC2NR1?4Bw&+Xzs1g%PrQ~{q1%7H<h8G%KY{Cl1C&#+wAZ`pQBx{}uINW)Bz-'
    'p7!6KuvNjO%GUqA=Bc%ufDE@c9B(hNbY?PCbpXv39~2A55r;b4Mq{sIQn#D>*5IdQTNv`xOnak3qrG&wt`sn6_6#eDn%jXfVHMqr'
    'n}e(C~ZsVxk*3?16=a(Uc>@8!J7ca|ol_c=|Z&k(_N3>O|Xs{4VdGAL7GtdSN9Df8U)B(=2^Bjwqz4Y%V;R`0N~X-'
    '{J869FiuElPdMWM1HM+puOS-PD=;Ahm%Ihsf1A}(u7y)NM_<LB&X22fv{U$;<3nre_X30?w4kcLZjU_Vzb+&HNgz7*YFG)DJrGI9'
    'G=`XVSv3lucgoFWf}J*U$Z8NQtEp%Xf48s%qWsad1}Q~Af6hCPjly(x78x1;jt5hRa?)3W;RE%a&1w^e-'
    'EGwm8NX{CE@ofPskQpozrp$-nek!hmbq)!^Y109@xp3du?62IS-bhNB4|>wV~HtIgO1rG@R)4z!z%8;5^a1Sb1QknevEJ!zm8@T?'
    'ZfVEP14rBUf_Ou_wnIA`LF?I@XX6i`k_^tb0_;KH4vtt(@`u`ziq{y_iE+vl_S@y?%~}w8qm?IlF`9m6(o(C#aQ_{O8PoQ?9Q(F@'
    '@o$8l3M2nFDtbTfp=Vsv+UiO_G_5yao?K^v)-mOSU2%j!igbxN2%H*-RansfcCDs{($zH2W7l03rcvaaxkxSm^aWLp-M_3>X}^(5'
    '6e-J6eeum@B}61>5z=7$5Ox#ngh&`{0{gTg+wN^uar*#LNiTXT0?0369qgzNOodSG>AmlpZxMBfM@@5nS4?_P`^p-'
    'Rj`Y*4BSm@M@ZaRm>9fV_T@4{ws$cjHu$G|ENQk4IQ|+wrau$C^_MUtFnN1Ww^BPeS|}Vjnb91skGayULCxT&IoyyR#UfceM$%06'
    'Mce5=!}r#GCpxy<3Op_!Y62Y%&&x5{Y;&+)(XQPVYXxMk#G+ja0@=e3)s%!OMnZ5DjRLkm2=?4f}deB1T`GFaA?6oEdeLlCHHNFz'
    '$=C|*r0*qY>>Nf#(y&wI#xHjg9xsA-gAEbmubP@z<&c-'
    'fnegoJ8c0AwAA|mwS&M_1Fp73SBFQ~0|6;~?_h1|NL8MWL{FG|BnPrKCNxz^y{>f+R&}hu44X331j~q$9K4dH%ZaLetFtigk*vcF'
    'LuRoL4%LDcs`V(KX>rZ_l4rmm;p49yHj7p93AI&&ruh}u-'
    '?1V>t#+2lHy#(pN>QTK&b{Poc$|6Rva_Ph$t|++R!Y5a)zx!(|2k|yTn&A2tB1D4jNl58YPJ|G((O$ic<e0URH=c@a6p*PgB}>d)'
    '9K(GCX2zao?)^K-'
    '9VB~PVF^n?1?(*!o+|F+1MA)(#}G%s<c7rZWw3_q<~e4BXl+o<_5e&cij?g!rMwpx$6x(1=C7Rrn=j{rI;>Ma9(L<65m%Huh0(8N'
    '(*)kO{MxwZJC7n*2MGRq>h5jg$sF~1ypxdW=9fHwE%^6Ffm#)O*f{V49|tTP9A?&=%GtJFzw*7Q<C_aDjPPEVo|tPa?yF7nsDWT^'
    'X_Y5CPnF~xl6(7(fKm4779F1Tsudq?bk~Xwk@#_R>`67j1};z>+YBrJsXhqe5VV-Am%%^Haq9S>lU2%!S6bojq&`=R&%>5nGavHI'
    '^A9{totPcrt@HH<&66!5467TxoY58v#RLaed>*6V5@yi^CkAn7uznEuybY75AQ9rZNC>Rp>(>8<YXB*%Izg--WkF&rh75|$CxhT!'
    'Us#hqh+)(tC`r3hTvPi4IeX4Y!p_V{Iz>2^Axt3^Ky}B8~;`r(SIL`_A0Z^CbV(X!CP#SHd_GQcw)tGx@Yfn#yxvJ_?R_&50&{gh'
    '*s<AY`4o`)O)s3k1x~HK=s2tr#FqxFPk$CdJlDso0a}<?1hP?Rqqkf81zlNDiC$1_i#ywqUvO4lw&=Q`cH)nJ+hEgy=s*9&U7(H<'
    ';pf|70o#i%hhJa0;4%SdokMaAF!6ExB'
))
# lat, lon of cities that glow at night
CITIES = [
    (50, 30), (52, 21), (52, 13), (49, 2), (51, 0), (40, -4), (41, 12), (45, 9), (41, 29), (56, 38), (60, 30),
    (59, 18), (48, 16), (44, 26), (38, 24), (53, -6), (39, -9), (30, 31), (25, 55), (25, 47), (36, 51), (33, 44),
    (32, 35), (6, 3), (5, 0), (9, 7), (-1, 37), (9, 39), (-26, 28), (-34, 18), (-4, 15), (34, -7), (37, 3),
    (29, 77), (19, 73), (13, 78), (23, 88), (13, 80), (24, 90), (25, 67), (31, 74), (14, 101), (21, 106),
    (11, 107), (3, 102), (-6, 107), (-7, 112), (15, 121), (22, 114), (23, 113), (31, 121), (40, 116), (30, 104),
    (30, 114), (34, 109), (42, 123), (37, 127), (35, 129), (36, 140), (35, 136), (43, 141), (25, 121),
    (-34, 151), (-38, 145), (-27, 153), (-32, 116), (-37, 175), (41, -74), (42, -71), (39, -77), (34, -84),
    (26, -80), (42, -88), (42, -83), (44, -79), (45, -74), (33, -97), (30, -95), (39, -105), (33, -112),
    (34, -118), (37, -122), (47, -122), (45, -93), (39, -90), (19, -99), (21, -103), (26, -100), (23, -82),
    (10, -67), (5, -74), (0, -78), (-12, -77), (-23, -46), (-23, -43), (-20, -44), (-8, -35), (-13, -38),
    (-16, -48), (-35, -58), (-33, -71), (-25, -57), (55, 83), (57, 61), (43, 77), (41, 69), (55, 49)]
# lat, lon, half height, half width of deserts
DESERTS = [(23, 10, 9, 28), (23, 46, 9, 12), (32, 58, 6, 8), (41, 62, 5, 9), (40, 85, 4, 9), (43, 104, 4, 10),
           (27, 71, 4, 4), (-25, 133, 7, 14), (-23, 17, 7, 5), (-23, -69, 6, 2), (34, -112, 5, 6), (8, 47, 5, 4),
           (-45, -69, 6, 3)]
# Mars: lat, east lon, half height, half width
MARS_DARK = [(10, 70, 13, 7), (-1, 66, 5, 9), (45, 330, 12, 17), (-25, 320, 11, 20), (-4, 357, 4, 7),
             (-8, 25, 4, 20), (-20, 105, 9, 22), (-22, 140, 9, 22), (-31, 200, 8, 26), (-26, 274, 4, 5),
             (-42, 20, 9, 25), (-55, 110, 8, 40), (-58, 230, 6, 45), (50, 110, 9, 30), (-12, 338, 7, 10),
             (62, 200, 5, 60), (18, 105, 4, 9), (-45, 285, 6, 25)]
MARS_BRIGHT = [(-43, 70, 9, 19), (-50, 317, 6, 8), (22, 25, 12, 20), (8, 215, 14, 22), (25, 147, 9, 12)]
MARS_VOLCANO = [(18.6, 226, 5, 5), (11, 256, 3.2, 3.2), (1, 247, 3, 3), (-9, 239, 3.4, 3.4), (40, 250, 4, 5),
                (25, 147, 2.8, 2.8)]
MARS_CANYON = [(-7, 262, 2, 5), (-9, 275, 2, 9), (-11, 288, 2.8, 10), (-13, 302, 2.4, 9), (-9, 317, 3, 7),
               (0, 323, 4, 3)]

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
 ' ': ["   ", "   ", "   ", "   ", "   "],
 '-': ["     ", "     ", " ### ", "     ", "     "],
 ':': ["   ", " # ", "   ", " # ", "   "],
}
RAMP = ".`-:/+osyhdmNM"                       # dark -> bright
STYLES = {
    "letters": dict(ramp=RAMP, box="++++-|", star=("*", "+", "."), ring=(".", "=", "-"), shade=".",
                    flare=("*", ":", "."), city=("*", ":"), rim=":", night=".", digit="#"),
    "blocks": dict(ramp="·░▒▓█", box="┌┐└┘─│",
                   star=("•", "+", "·"), ring=("░", "▓", "▒"), shade="·",
                   flare=("▓", "▒", "░"), city=("•", "·"), rim="░",
                   night="·", digit="█"),
    "dots": dict(ramp="⠂⠆⠖⠶⠷⡷⣷⣿", box="┌┐└┘─│", star=("⠛", "⠒", "⠂"), ring=("⠤", "⠿", "⠶"), shade="⠂",
                 flare=("⠿", "⠶", "⠂"), city=("⠶", "⠂"), rim="⠅", night="⠄", digit="⣿"),
}
# Russian and Ukrainian letters -> the Latin letter on the same physical key
LAYOUT = dict(zip("йцукенгшщзфывапролдячсмитьі",
                  "qwertyuiopasdfghjklzxcvbnms"))
SEA, GREEN, FOREST, SAND, ICE, CLOUD, LIGHT, NIGHT, DUST, DARK, BRIGHT, VOLCANO, CANYON, \
    VENUS, HAZE, ZONE, BELT, SPOT, POLAR, SATZ, SATB, RING, PHOTO, SUNSPOT, FLARE = range(25)
BASE = {SEA: 0.62, GREEN: 0.72, FOREST: 0.60, SAND: 0.95, ICE: 1.0, CLOUD: 1.0,
        DUST: 0.78, DARK: 0.42, BRIGHT: 0.95, VOLCANO: 1.0, CANYON: 0.40,
        VENUS: 1.0, HAZE: 0.72, ZONE: 0.98, BELT: 0.58, SPOT: 0.78, POLAR: 0.50, SATZ: 0.95, SATB: 0.70,
        PHOTO: 1.0, SUNSPOT: 0.30}     # how bright each surface looks in full light
# (dim, bright) colours; 16-colour set is for the bare Linux console
C256 = {SEA: ("38;5;25", "38;5;75"), GREEN: ("38;5;65", "38;5;150"), FOREST: ("38;5;22", "38;5;71"),
        SAND: ("38;5;137", "38;5;229"), ICE: ("38;5;109", "1;38;5;231"), CLOUD: ("38;5;244", "38;5;255"),
        LIGHT: ("38;5;178", "1;38;5;221"), NIGHT: ("38;5;17", "38;5;237"),
        DUST: ("38;5;130", "38;5;173"), DARK: ("38;5;238", "38;5;95"), BRIGHT: ("38;5;137", "38;5;222"),
        VOLCANO: ("38;5;173", "38;5;230"), CANYON: ("38;5;88", "38;5;196"),
        VENUS: ("38;5;179", "38;5;230"), HAZE: ("38;5;136", "38;5;222"),
        ZONE: ("38;5;144", "38;5;230"), BELT: ("38;5;94", "38;5;173"), SPOT: ("38;5;124", "1;38;5;203"),
        POLAR: ("38;5;60", "38;5;146"), SATZ: ("38;5;143", "38;5;229"), SATB: ("38;5;101", "38;5;180"),
        RING: ("38;5;101", "38;5;223"), PHOTO: ("38;5;208", "1;38;5;226"),
        SUNSPOT: ("38;5;88", "38;5;130"), FLARE: ("38;5;166", "38;5;214")}
C16 = {SEA: ("34", "1;34"), GREEN: ("32", "1;32"), FOREST: ("32", "32"), SAND: ("33", "1;33"),
       ICE: ("36", "1;37"), CLOUD: ("37", "1;37"), LIGHT: ("33", "1;33"), NIGHT: ("34", "1;30"),
       DUST: ("31", "1;31"), DARK: ("33", "33"), BRIGHT: ("33", "1;33"), VOLCANO: ("33", "1;37"),
       CANYON: ("31", "31"),
       VENUS: ("33", "1;37"), HAZE: ("33", "1;33"), ZONE: ("37", "1;37"), BELT: ("31", "33"),
       SPOT: ("31", "1;31"), POLAR: ("34", "36"), SATZ: ("33", "1;33"), SATB: ("33", "33"),
       RING: ("37", "1;37"), PHOTO: ("33", "1;33"), SUNSPOT: ("31", "31"), FLARE: ("31", "1;31")}
MISC = {None: "0", "star": "37", "star2": "1;37", "moon": "37", "moon2": "1;37", "clock": "1;36",
        "date": "36", "hint": "32", "sel": "30;46", "box": "36", "lbl": "32", "val": "1;37", "warn": "1;31", "title": "1;35"}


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
def cfg_path():
    base = os.environ.get("APPDATA") if WIN else os.environ.get("XDG_CONFIG_HOME")
    return os.path.join(base or os.path.expanduser("~" if WIN else "~/.config"), "terminal-screensaver", "planet.json")


def load_cfg():
    cfg = dict(DEFAULTS)
    try:
        with open(cfg_path()) as f:
            d = json.load(f)
        for k, v in d.items():
            if k in ("turn", "tilt"):
                ok = isinstance(v, (int, float)) and not isinstance(v, bool)
            elif k == "planet":
                ok = v in PLANETS
            elif k in CHOICES:
                ok = v in CHOICES[k]
            else:
                ok = k in DEFAULTS and isinstance(v, bool)
            if ok:
                cfg[k] = v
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


# ---------------------------------------------------------------- system info (same as in screensaver.py)
STAT_ITEMS = ["System", "Uptime", "CPU", "Load", "Memory", "CPU temp", "Battery", "Disks", "IP"]
CPU_SENSORS = ("coretemp", "k10temp", "zenpower", "cpu_thermal", "cpu-thermal", "soc_thermal", "acpitz")
BW = 40  # status box width
CHOICES = {"lang": ["uk", "en"], "style": ["letters", "blocks", "dots"], "cycle": ["off", "1", "5", "15", "60"],
           "light": ["side", "real"], "boxpos": ["bottom-left", "bottom-right", "top-left", "top-right"],
           "clockpos": ["auto", "center", "top", "bottom", "top-left", "top-right", "bottom-left",
                        "bottom-right", "moving"]}
VALUE_NAMES = {"uk": "Українська", "en": "English", "dots": "braille dots", "off": "never", "1": "1 min",
               "5": "5 min", "15": "15 min", "60": "1 hour", "moving": "moving slowly"}
TURNS = [0, 20, 30, 60, 120, 300, 600, -60]
DEFAULTS = {"lang": "uk", "cycle": "off", "clockpos": "auto", "seconds": False, "blink": True,
            "bigdate": False, "planet": "earth", "style": "letters", "turn": 60, "tilt": 20, "light": "side", "stars": True, "moons": True,
            "clock": True, "date": True, "status": True, "boxpos": "bottom-left"}
DEFAULTS.update({"st:" + n: True for n in STAT_ITEMS})
MENU = [("lang", "Language", 0), ("style", "Drawing", 0),
        ("planet", "Planet", 0), ("cycle", "switch every", 1), ("turn", "One turn", 1), ("tilt", "Tilt", 1),
        ("light", "Light", 1),
        ("clock", "Time", 0), ("clockpos", "position (with date)", 1),
        ("seconds", "seconds", 1), ("blink", "blinking colon", 1),
        ("date", "Date", 0), ("bigdate", "large digits", 1),
        ("status", "Status table", 0), ("boxpos", "position", 1)] + [("st:" + n, n, 1) for n in STAT_ITEMS] + \
       [("stars", "Stars", 0), ("moons", "Moons", 0)]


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
            if not cfg.get("st:" + name, True):
                continue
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


# ---------------------------------------------------------------- planet
def noise_map(r, w, h, octaves=((8, 6), (16, 12), (32, 24))):
    """Smooth noise 0..1, wraps around horizontally."""
    out = [[0.0] * w for _ in range(h)]
    amp, total = 1.0, 0.0
    for gx, gy in octaves:
        g = [[r.random() for _ in range(gx)] for _ in range(gy + 2)]
        for y in range(h):
            v = y * gy / h
            j = int(v)
            fy = (v - j) ** 2 * (3 - 2 * (v - j))
            for x in range(w):
                u = x * gx / w
                i = int(u)
                fx = (u - i) ** 2 * (3 - 2 * (u - i))
                k = (i + 1) % gx
                a = g[j][i] + (g[j][k] - g[j][i]) * fx
                b = g[j + 1][i] + (g[j + 1][k] - g[j + 1][i]) * fx
                out[y][x] += (a + (b - a) * fy) * amp
        total += amp
        amp *= 0.55
    return [[v / total for v in row] for row in out]


def earth_map():
    """180 rows x 360 columns of surface types; row 0 is the north pole, column 0 is 180 W."""
    n = noise_map(random.Random(7), 360, 180)
    m = []
    for y in range(180):
        lat, row = 89.5 - y, []
        for x in range(360):
            lon, v = x - 179.5, n[y][x] - 0.5
            i = y * 360 + x
            if not LAND[i >> 3] >> (7 - (i & 7)) & 1:
                row.append(ICE if lat > 82 + v * 14 or lat < -72 + v * 10 else SEA)
            elif lat < -60 or lat > 74 + v * 10 or (lat > 60 and -56 < lon < -20):
                row.append(ICE)
            elif any(((lat - a) / c) ** 2 + ((lon - b) / d) ** 2 < 1 + v * 1.6 for a, b, c, d in DESERTS):
                row.append(SAND)
            elif abs(lat + 2) < 11 + v * 12 or 50 < lat + v * 14 < 66:
                row.append(FOREST)
            else:
                row.append(GREEN)
        m.append(row)
    return m


def mars_map():
    n = noise_map(random.Random(4), 360, 180, ((12, 9), (30, 22), (60, 45)))

    def hit(spots, lat, lon, v):
        return any(((lat - a) / c) ** 2 + (((lon - b + 180) % 360 - 180) / d) ** 2 < 1 + v
                   for a, b, c, d in spots)
    m = []
    for y in range(180):
        lat, row = 89.5 - y, []
        for x in range(360):
            lon, v = x - 179.5, n[y][x] - 0.5
            if lat > 79 + v * 14 or lat < -81 + v * 12:
                row.append(ICE)
            elif hit(MARS_VOLCANO, lat, lon, 0):
                row.append(VOLCANO)
            elif hit(MARS_CANYON, lat, lon, v):
                row.append(CANYON)
            elif hit(MARS_BRIGHT, lat, lon, v * 2):
                row.append(BRIGHT)
            elif hit(MARS_DARK, lat, lon, v * 2.5):
                row.append(DARK)
            else:
                row.append(BRIGHT if v > 0.17 else DUST)
        m.append(row)
    return m


def disc(R, tilt, aspect):
    """Cells of the visible half: (dx, dy, map row, longitude offset, normal x, y, z)."""
    cells, s, c = [], math.sin(tilt), math.cos(tilt)
    ry, rx = int(R), int(R * aspect)
    for dy in range(-ry, ry + 1):
        y = -dy / R
        for dx in range(-rx, rx + 1):
            x = dx / (R * aspect)
            zz = 1 - x * x - y * y
            if zz <= 0:
                continue
            z = math.sqrt(zz)
            lat = math.degrees(math.asin(max(-1.0, min(1.0, y * c + z * s))))
            cells.append((dx, dy, min(179, int(90 - lat)), math.degrees(math.atan2(x, z * c - y * s)), x, y, z))
    return cells


def earth_sun(t):
    """Latitude and longitude (degrees) where the Sun is overhead on the Earth."""
    g = time.gmtime(t)
    return (23.44 * math.sin(math.radians(360 / 365 * (g.tm_yday - 81))),
            (12 - g.tm_hour - g.tm_min / 60 - g.tm_sec / 3600) * 15)


def mars_sun(t):
    """The same for Mars (Allison & McEwen 2000, the formulas behind NASA's Mars24)."""
    jd = t / 86400 + 2440587.5 + 69.2 / 86400
    d = jd - 2451545.0
    sin = lambda x: math.sin(math.radians(x))
    M = 19.3871 + 0.52402073 * d
    eoc = 10.691 * sin(M) + 0.623 * sin(2 * M) + 0.050 * sin(3 * M) + 0.005 * sin(4 * M)
    ls = 270.3871 + 0.524038496 * d + eoc
    eot = 2.861 * sin(2 * ls) - 0.071 * sin(4 * ls) + 0.002 * sin(6 * ls) - eoc
    mtc = 24 * ((jd - 2451549.5) / 1.0274912517 + 44796.0 - 0.0009626) % 24
    return math.degrees(math.asin(0.42565 * sin(ls))) + 0.25 * sin(ls), -(mtc * 15 + eot + 180)


def sun_vector(sun, lon0, tilt):
    """Direction to the Sun, in screen axes, for a globe with longitude lon0 facing us."""
    dec, lon = math.radians(sun[0]), math.radians(sun[1] - lon0)
    x, y, z = math.cos(dec) * math.sin(lon), math.sin(dec), math.cos(dec) * math.cos(lon)
    s, c = math.sin(tilt), math.cos(tilt)
    return x, y * c - z * s, y * s + z * c


def band_map(seed, warp, pick):
    """A map striped by latitude; noise makes the stripes wavy."""
    n = noise_map(random.Random(seed), 360, 180, ((12, 18), (30, 45), (72, 90)))
    return [[pick(89.5 - y + (n[y][x] - 0.5) * warp, x - 179.5, n[y][x]) for x in range(360)] for y in range(180)]


def venus_map():
    def pick(lat, lon, v):
        w = math.sin(math.radians(abs(lat) * 5 + lon * 2 + v * 420))     # V-shaped cloud streaks
        return VENUS if w > -0.1 else HAZE
    return band_map(11, 30, pick)


def jupiter_map():
    def pick(lat, lon, v):
        if ((lat + 22) / 8) ** 2 + ((lon - 30) / 17) ** 2 < 1:           # Great Red Spot
            return SPOT
        if abs(lat) > 52:
            return POLAR
        return BELT if 8 < lat < 20 or -22 < lat < -8 or 29 < abs(lat) < 35 or 42 < abs(lat) < 46 else ZONE
    return band_map(21, 8, pick)


def saturn_map():
    def pick(lat, lon, v):
        if abs(lat) > 68:
            return POLAR
        return SATB if 10 < abs(lat) < 19 or 30 < abs(lat) < 37 or 48 < abs(lat) < 53 else SATZ
    return band_map(31, 5, pick)


def sun_map():
    r = random.Random(9)
    spots = [(r.choice((-1, 1)) * r.uniform(6, 30), r.uniform(-180, 180), r.uniform(2.5, 8)) for _ in range(14)]

    def pick(lat, lon, v):
        for a, b, size in spots:
            if ((lat - a) / size) ** 2 + (((lon - b + 180) % 360 - 180) / (size * 1.4)) ** 2 < 1:
                return SUNSPOT
        return PHOTO
    return band_map(5, 3, pick)


def ring_cells(R, tilt, aspect):
    """Saturn's rings: cells of the equator plane as (dx, dy, x, y, z, radius)."""
    s, c = math.sin(tilt), math.cos(tilt)
    if abs(s) < 0.08:                      # seen edge-on they would vanish
        s = -0.08 if s < 0 else 0.08
    out = []
    for dy in range(-int(R * 2.3), int(R * 2.3) + 1):
        y = -dy / R
        z = -y * c / s
        for dx in range(-int(R * aspect * 2.3), int(R * aspect * 2.3) + 1):
            x = dx / (R * aspect)
            r = math.sqrt(x * x + y * y + z * z)
            inside = 1 - x * x - y * y
            if 1.24 < r < 2.27 and not (inside > 0 and z < math.sqrt(inside)):   # not hidden by the globe
                out.append((dx, dy, x, y, z, r))
    return out


def corona_cells(R, aspect):
    """Cells around the Sun as (dx, dy, height above the surface, angle)."""
    out = []
    for dy in range(-int(R * 1.4), int(R * 1.4) + 1):
        for dx in range(-int(R * aspect * 1.4), int(R * aspect * 1.4) + 1):
            x, y = dx / (R * aspect), -dy / R
            r = math.hypot(x, y)
            if 1 <= r < 1.4:
                out.append((dx, dy, r - 1, math.atan2(y, x)))
    return out


# map, Sun position, clouds, city lights, moons: (radius, distance, seconds per orbit, start angle)
PLANETS = {
    "earth": dict(name="Earth", map=earth_map, sun=earth_sun, clouds=True, lights=True,
                  moons=[(0.14, 1.25, 90, 2.2)]),
    "mars": dict(name="Mars", map=mars_map, sun=mars_sun, clouds=False, lights=False,
                 moons=[(0.06, 1.12, 35, 2.6), (0.035, 1.35, 110, 4.4)]),
    "venus": dict(name="Venus", map=venus_map, sun=None, clouds=False, lights=False, moons=[], dir=-1),
    "jupiter": dict(name="Jupiter", map=jupiter_map, sun=None, clouds=False, lights=False, ext=1.2,
                    moons=[(0.055, 1.20, 30, 0.4), (0.048, 1.38, 48, 2.0), (0.08, 1.58, 75, 3.7),
                           (0.072, 1.82, 130, 5.3)]),
    "saturn": dict(name="Saturn", map=saturn_map, sun=None, clouds=False, lights=False, ext=2.3, rings=True,
                   moons=[(0.09, 2.5, 90, 1.0)]),
    "sun": dict(name="Sun", map=sun_map, sun=None, clouds=False, lights=False, moons=[], ext=1.35, glow=True),
}


# ---------------------------------------------------------------- terminal
def enable_vt():
    """Turn on ANSI escape processing in the Windows console."""
    if WIN:
        k = ctypes.windll.kernel32
        h = k.GetStdHandle(-11)
        m = ctypes.c_uint32()
        if k.GetConsoleMode(h, ctypes.byref(m)):
            k.SetConsoleMode(h, m.value | 0x0004)


ANSI = {"A": "up", "B": "down", "C": "right", "D": "left"}
WINK = {"H": "up", "P": "down", "M": "right", "K": "left"}


def parse_keys(s):
    ks, i = [], 0
    while i < len(s):
        if s[i] == "\x1b" and s[i + 1:i + 2] in ("[", "O") and i + 2 < len(s):
            j = i + 2
            while j < len(s) - 1 and not s[j].isalpha() and s[j] != "~":
                j += 1
            ks.append(ANSI.get(s[j], "other"))
            i = j + 1
        else:
            ks.append(s[i].lower())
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
                ks.append(WINK.get(msvcrt.getwch(), "other") if c in ("\x00", "\xe0") else c.lower())
            return ks
        if self.fd is None:
            time.sleep(timeout)
            return []
        import select
        if select.select([self.fd], [], [], timeout)[0]:
            data = os.read(self.fd, 1024)
            if not data:                       # stdin closed
                self.fd = None
            return parse_keys(data.decode("utf-8", "ignore"))
        return []


def big(text):
    rows = [""] * 5
    for ch in text:
        for i in range(5):
            rows[i] += "".join(c * 2 for c in DIG[ch][i]) + "  "
    return [r[:-2] for r in rows]


def render(ch, co, prev, W, H, colors):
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
                buf.append(colors[k])
                last = k
            buf.append(c)
            cur = (x + 1, y)
    return "".join(buf)


# ---------------------------------------------------------------- clock and menu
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


def menu_value(key, cfg):
    v = cfg[key]
    if key == "planet":
        return T(PLANETS[v]["name"])
    if key == "turn":
        return T("stopped") if not v else T("%d s, backwards" if v < 0 else "%d s") % abs(v)
    if key == "tilt":
        return "%d" % v
    return T(VALUE_NAMES.get(v, v.replace("-", " ")))


def menu_change(key, cfg, step):
    if key == "tilt":
        cfg[key] = max(-80, min(80, cfg[key] + 5 * step))
    elif key in ("planet", "turn") or key in CHOICES:
        vals = list(PLANETS) if key == "planet" else TURNS if key == "turn" else CHOICES[key]
        i = vals.index(cfg[key]) if cfg[key] in vals else 0
        cfg[key] = vals[(i + step) % len(vals)]
    else:
        cfg[key] = not cfg[key]


def draw_menu(put, cfg, sel, W, H):
    tl, tr, bl, br, hz, vt = STYLES[cfg["style"]]["box"]
    mw = 50
    vis = max(1, min(len(MENU), H - 7))
    top = min(max(0, sel - vis // 2), len(MENU) - vis)
    mh = vis + 6
    mx, my = (W - mw) // 2, max(0, (H - mh) // 2)
    put(mx, my, tl + hz * (mw - 2) + tr, "box")
    for y in range(my + 1, my + mh - 1):
        put(mx, y, vt + " " * (mw - 2) + vt, "box")
    put(mx, my + mh - 1, bl + hz * (mw - 2) + br, "box")
    put(mx + 3, my + 1, T("Settings"), "title")
    for i in range(vis):
        n = top + i
        key, label, ind = MENU[n]
        if key in CHOICES or key in ("planet", "turn", "tilt"):
            line = "  " * ind + T(label) + ":  < %s >" % menu_value(key, cfg)
        else:
            line = "  " * ind + "[%s] " % ("x" if cfg[key] else " ") + T(label)
        put(mx + 3, my + 3 + i, line[:mw - 6].ljust(mw - 6), "sel" if n == sel else ("val" if ind == 0 else "lbl"))
    put(mx + 3, my + mh - 2, T("Arrows Space  Esc - save & close")[:mw - 6], "hint")


# ---------------------------------------------------------------- main loop
def run(a, out, keys, colors, cfg):
    global LANG
    rnd = random.Random()
    maps = {}
    stats, st, st_t = Stats(None), [], 0.0
    title = platform.node() or "this computer"
    clouds = noise_map(rnd, 360, 180, ((9, 9), (20, 18), (45, 36)))
    lights = {(int(90 - la), int(lo + 180) % 360) for la, lo in CITIES}
    spin = 360.0 / cfg["turn"] if cfg["turn"] else 0.0   # degrees per second
    lon0, menu = a.lon, None
    paused, W, H, prev, cells, tw_t = False, 0, 0, None, None, 0.0
    frame = 1.0 / max(1, a.fps)
    last_t = start = time.time()
    ta, switched = start, start                # ta: animation clock, stops on pause
    while True:
        t0 = time.time()
        dt, last_t = max(0.0, min(t0 - last_t, 0.5)), t0
        if a.seconds and t0 - start >= a.seconds:
            return
        LANG = cfg["lang"]
        ta += 0.0 if paused else dt
        if cfg["cycle"] != "off" and not paused and menu is None and t0 - switched >= int(cfg["cycle"]) * 60:
            menu_change("planet", cfg, 1)
            switched = t0
        w, h = shutil.get_terminal_size((100, 30))
        if (w, h) != (W, H):
            W, H = max(w, 10), max(h, 5)
            stars = [(rnd.randrange(W), rnd.randrange(H)) for _ in range(W * H // 70)]
            prev, cells, tw_t = None, None, 0.0
            out.write("\033[0m\033[2J")
        g = STYLES[cfg["style"]]
        ramp, n = g["ramp"], len(g["ramp"])
        LH = H - 1                                 # the last row belongs to the key hint
        if t0 - tw_t >= 1:
            glyphs, tw_t = [rnd.random() for _ in stars], t0
        if not paused:
            lon0 = (lon0 - spin * PLANETS[cfg["planet"]].get("dir", 1) * dt + 180) % 360 - 180   # Venus turns backwards

        planet = PLANETS[cfg["planet"]]
        if cfg["planet"] not in maps:              # built on first use
            maps[cfg["planet"]] = planet["map"]()
        ground = maps[cfg["planet"]]
        if cfg["status"] and t0 - st_t >= 3:
            st, st_t = stats.collect(cfg), t0

        now = time.localtime(t0)
        time_rows, date_rows = clock_rows(cfg, now, t0, W, LH)
        auto = cfg["clockpos"] == "auto"           # a column beside the globe
        if auto and len(date_rows) > 1 and len(date_rows[0]) > W * 0.45:
            date_rows = [date_text(now)]           # large date does not fit the column
        rows = st if cfg["status"] else []
        ext = planet.get("ext", 1.0)           # rings and corona need room around the globe
        tilt = cfg["tilt"]
        full = max(2.0, min((LH - 3) / 2, (W - 4) / 2 / a.aspect / ext))
        if auto and rows and time_rows and (len(rows) + len(time_rows) + len(date_rows) + 8 > LH
                                            or (W - len(time_rows[0]) - 10) / 2 / a.aspect / ext < full * 0.5):
            time_rows = [time.strftime("%H:%M", now)]   # small window: small clock above the status box
            date_rows = [date_text(now)] if date_rows else []
        block = time_rows + ([""] if time_rows and date_rows else []) + date_rows
        block = [l.replace("#", g["digit"]) for l in block]
        column = block if auto else []
        rows = rows[:max(0, LH - 6 - (len(column) + 2 if column else 0))]
        bw = max([len(l) for l in column] + [BW if rows else 0])
        R = min(full, (W - bw - 10) / 2 / a.aspect / ext)
        side = bw > 0 and R >= full * 0.5          # room for a column beside the globe
        if not side:
            R = max(2.0, min(full, (LH - 5) / 2)) if column else full
        right = "right" in cfg["boxpos"]           # the globe takes the other side
        cx = int(R * a.aspect * ext + 5 if right else W - R * a.aspect * ext - 5) if side else W // 2
        cy = LH // 2 if side or not column else int(R) + 1
        key_ = (R, tilt, cfg["planet"])
        if cells is None or cells[0] != key_:
            extra = ring_cells(R, math.radians(tilt), a.aspect) if planet.get("rings") else \
                corona_cells(R, a.aspect) if planet.get("glow") else []
            cells = (key_, disc(R, math.radians(tilt), a.aspect), extra)

        ch = [[" "] * W for _ in range(H)]
        co = [[None] * W for _ in range(H)]

        def put(x, y, s, c):
            if 0 <= y < H:
                for i, cc in enumerate(s):
                    if 0 <= x + i < W:
                        ch[y][x + i] = cc
                        co[y][x + i] = c

        for (x, y), r in zip(stars if cfg["stars"] else [], glyphs):
            put(x, y, g["star"][0 if r < 0.04 else 1 if r < 0.09 else 2], "star2" if r < 0.09 else "star")

        # light: from the upper left, or where the Sun really is now
        if cfg["light"] == "real" and planet["sun"]:
            lx, ly, lz = sun_vector(planet["sun"](t0), lon0, math.radians(tilt))
        else:
            lx, ly, lz = -0.74, 0.30, 0.60

        # moons go round, passing in front of the planet and behind it
        def draw_moons(front):
            for size, dist, period, phase in (planet["moons"] if cfg["moons"] else []):
                ma = (ta - start) / period * 2 * math.pi + phase
                if (math.cos(ma) >= 0) != front:
                    continue
                mr = max(0.6, R * size)
                mx = int(cx + math.sin(ma) * R * a.aspect * dist)
                my = int(cy - math.sin(ma + 0.5) * R * 0.45)
                for dy in range(-int(mr), int(mr) + 1):
                    for dx in range(-int(mr * a.aspect), int(mr * a.aspect) + 1):
                        x, y = dx / (mr * a.aspect), -dy / mr
                        z = 1 - x * x - y * y
                        if z > 0:
                            b = max(0.0, x * lx + y * ly + math.sqrt(z) * lz)
                            put(mx + dx, my + dy, ramp[min(n - 1, int(b * n * 0.9))] if b > 0.03 else " ",
                                "moon2" if b > 0.5 else "moon")

        draw_moons(False)
        base, drift = lon0 + 180, (ta - start) * 0.4
        for dx, dy, my_, dl, nx, ny, nz in cells[1]:
            x, y = cx + dx, cy + dy
            if not (0 <= x < W and 0 <= y < H):
                continue
            u = base + dl
            lon = int(u) % 360
            kind = ground[my_][lon]
            b = nx * lx + ny * ly + nz * lz
            if planet.get("glow"):                 # the Sun shines by itself, with boiling granules
                grain = clouds[my_][int(u + drift * 6) % 360]
                b = max(0.05, (0.45 + 0.5 * nz + (grain - 0.5) * 1.1) * BASE[kind])
                ch[y][x] = ramp[min(n - 1, int(b * n))]
                co[y][x] = (kind, b > 0.62)
            elif b > 0.02:
                cv = clouds[my_][int(u + drift) % 360] if planet["clouds"] else 0
                b = b ** 0.6
                if cv > 0.60:
                    kind = CLOUD
                    b *= 0.62 + (cv - 0.60) * 2.2
                else:
                    b *= BASE[kind]
                ch[y][x] = ramp[min(n - 1, int(b * n))]
                co[y][x] = (kind, b > 0.42)
            elif planet["lights"] and kind != SEA and ((my_, lon) in lights or (my_, (lon + 1) % 360) in lights):
                ch[y][x], co[y][x] = (g["city"][0], (LIGHT, True)) if (my_, lon) in lights else (g["city"][1], (LIGHT, False))
            elif nz < 0.22:                        # faint rim, so the dark side keeps its shape
                ch[y][x], co[y][x] = g["rim"], (NIGHT, True)
            else:
                ch[y][x], co[y][x] = (" ", None) if kind == SEA else (g["night"], (NIGHT, True))
        if planet.get("rings"):
            for dx, dy, px, py, pz, r in cells[2]:
                if 1.95 < r < 2.03:                # Cassini division
                    continue
                pl = px * lx + py * ly + pz * lz   # is the globe between this spot and the Sun?
                shade = pl < 0 and pl * pl > r * r - 1
                glyph = g["ring"][0 if r < 1.52 else 1 if r < 1.95 else 2]
                put(cx + dx, cy + dy, g["shade"] if shade else glyph, (RING, 1.52 <= r and not shade))
        elif planet.get("glow"):
            for dx, dy, h_, ang in cells[2]:
                flame = math.sin(ang * 7 + ta * 0.9) + math.sin(ang * 17 - ta * 1.7) + math.sin(ang * 3 + ta * 0.4)
                if flame > h_ * 9 - 0.6:
                    put(cx + dx, cy + dy, g["flare"][0 if h_ < 0.08 else 1 if h_ < 0.18 else 2], (FLARE, h_ < 0.15))
        draw_moons(True)

        def draw_block(x, y, width):
            for i, l in enumerate(block):
                put(x + (width - len(l)) // 2, y + i, l, "clock" if i < len(time_rows) else "date")

        box = None
        if side:
            colx = max(0, W - bw - 2) if right else 2
            top, bottom = 1, LH - 1            # free rows left for the clock
            if rows:
                bh = len(rows) + 4
                by = 1 if cfg["boxpos"].startswith("top") else max(1, LH - bh - 1)
                bx = colx + bw - BW if right else colx
                box = (bx, by, BW, bh)
                tl, tr, bl, br, hz, vt = g["box"]
                put(bx, by, tl + hz * (BW - 2) + tr, "box")
                for i in range(len(rows) + 2):
                    put(bx, by + 1 + i, vt + " " * (BW - 2) + vt, "box")
                put(bx, by + bh - 1, bl + hz * (BW - 2) + br, "box")
                put(bx + 3, by + 1, title[:BW - 6], "title")
                for i, (k, v, bad) in enumerate(rows):
                    put(bx + 3, by + 3 + i, T_label(k)[:12], "lbl")
                    put(bx + 16, by + 3 + i, str(v)[:BW - 18], "warn" if bad else "val")
                if cfg["boxpos"].startswith("top"):
                    top = by + bh
                else:
                    bottom = by
            if column:
                draw_block(colx, max(1, top + (bottom - top - len(block)) // 2), bw)
        elif column:
            s = "  ".join(x for x in (time.strftime("%H:%M", now) if time_rows else "",
                                      date_text(now) if date_rows else "") if x)
            put((W - len(s)) // 2, LH - 1, " %s " % s, "clock")
        if block and not auto:                     # the same positions as in screensaver.py
            bw_, bh_ = max(len(l) for l in block), len(block)
            px_, py_ = clock_pos(cfg["clockpos"], W, LH, bw_, bh_, t0)
            if box and overlap((px_ - 3, py_ - 1, bw_ + 6, bh_ + 2), box):
                py_ = box[1] - bh_ - 2 if box[1] > py_ else box[1] + box[3] + 1
                py_ = max(0, min(py_, LH - bh_))
            for y in range(py_ - 1, py_ + bh_ + 1):
                put(px_ - 3, y, " " * (bw_ + 6), None)
            draw_block(px_, py_, bw_)

        if menu is not None:
            draw_menu(put, cfg, menu, W, LH)
        hint = hint_text(W, [("O", "menu"), ("P", "next"), ("G", "drawing"), ("S", "status"), ("C", "time"),
                             ("D", "date"), ("U", "language"), ("Space", "pause"), ("L", "light"),
                             ("\u2190\u2191\u2192\u2193", "spin/tilt")], a.stay)
        ch[H - 1], co[H - 1] = [" "] * W, [None] * W
        put(max(0, (W - len(hint)) // 2), H - 1, hint, "hint")

        out.write(render(ch, co, prev, W, H, colors))
        out.flush()
        prev = [list(zip(ch[y], co[y])) for y in range(H)]

        for k in keys.wait(max(0.0, frame - (time.time() - t0))):
            k = LAYOUT.get(k, k)
            if k == "\x03":
                return
            key, step = None, -1 if k == "left" else 1
            if menu is not None:
                if k in ("\x1b", "\x0f", "o", "m", "q"):
                    menu = None
                    save_cfg(cfg)
                elif k in ("up", "k", "w"):
                    menu = (menu - 1) % len(MENU)
                elif k in ("down", "j", "s"):
                    menu = (menu + 1) % len(MENU)
                elif k in ("left", "right", " ", "\r", "\n"):
                    key = MENU[menu][0]
            elif k in ("\x0f", "o", "m"):
                menu = 0
            elif k in ("p", "n", "\x0e"):
                key = "planet"
            elif k in ("g", "u", "s", "c", "d", "l"):
                key = {"g": "style", "u": "lang", "s": "status", "c": "clock", "d": "date", "l": "light"}[k]
            elif k == "left":
                spin -= 2
            elif k == "right":
                spin += 2
            elif k == "up":
                cfg["tilt"] = min(80, cfg["tilt"] + 5)
            elif k == "down":
                cfg["tilt"] = max(-80, cfg["tilt"] - 5)
            elif k == " ":
                paused = not paused
            elif not a.stay:
                return
            if key:
                menu_change(key, cfg, step)
                if key == "turn":
                    spin = 360.0 / cfg["turn"] if cfg["turn"] else 0.0
                if key in ("planet", "cycle"):
                    switched = t0
                st_t = 0.0                         # refresh the status rows right away
                if menu is None:
                    save_cfg(cfg)


def main():
    p = argparse.ArgumentParser(description="Rotating ASCII planets and the Sun for the terminal.")
    p.add_argument("--planet", choices=list(PLANETS), help="planet to show (default: the last one used)")
    p.add_argument("--turn", type=float, help="seconds per full turn, negative = backwards, 0 = still (default 60)")
    p.add_argument("--style", choices=["letters", "blocks", "dots"], help="drawing (also the G key)")
    p.add_argument("--lang", choices=["uk", "en"], help="interface language (also the U key)")
    p.add_argument("--light", choices=["side", "real"], help="side light, or real day and night")
    p.add_argument("--lon", type=float, default=30.5, help="longitude facing you at start (default: Kyiv)")
    p.add_argument("--tilt", type=float, help="latitude facing you, -80..80 (default 20)")
    p.add_argument("--fps", type=int, default=8, help="frames per second (default 8)")
    p.add_argument("--aspect", type=float, default=2.0, help="character height / width; change it if the globe is not round")
    p.add_argument("--no-clock", action="store_true", help="start without the clock")
    p.add_argument("--no-status", action="store_true", help="start without the system status box")
    p.add_argument("--stay", action="store_true", help="unknown keys do not exit (only Ctrl+C)")
    p.add_argument("--seconds", type=float, default=0, help="exit automatically after N seconds")
    a = p.parse_args()
    if a.aspect <= 0:
        p.error("--aspect must be positive")

    cfg = load_cfg()
    cfg["planet"] = a.planet or cfg["planet"]
    if a.turn is not None:
        cfg["turn"] = a.turn
    if a.tilt is not None:
        cfg["tilt"] = max(-80.0, min(80.0, a.tilt))
    cfg["light"] = a.light or cfg["light"]
    cfg["style"] = a.style or cfg["style"]
    cfg["lang"] = a.lang or cfg["lang"]
    if a.no_clock:
        cfg["clock"] = False
    if a.no_status:
        cfg["status"] = False

    enable_vt()
    out = sys.stdout
    if hasattr(out, "reconfigure"):
        out.reconfigure(encoding="utf-8", errors="replace")
    linux_console = os.environ.get("TERM") == "linux"
    colors = {k: "\033[0m" if v == "0" else "\033[0;%sm" % v for k, v in MISC.items()}
    for k, pair in (C16 if linux_console else C256).items():
        for i in (0, 1):
            colors[(k, bool(i))] = "\033[0;%sm" % pair[i]
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    # alternate screen, hide cursor; on the bare Linux console also stop screen blanking
    out.write("\033[?1049h\033[?25l\033[2J" + ("\033[9;0]" if linux_console else ""))
    out.flush()
    try:
        with Keys() as keys:
            run(a, out, keys, colors, cfg)
    except KeyboardInterrupt:
        pass
    finally:
        out.write("\033[0m\033[2J\033[H\033[?25h\033[?1049l" + ("\033[9;10]" if linux_console else ""))
        out.flush()


if __name__ == "__main__":
    main()
