# Terminal Screensaver

[English](#english) | [Українська](#українська)

```
                         ######        ##                ######    ##########
                       ##      ##    ####        ##    ##      ##          ##
                           ####        ##              ##      ##        ##
                         ##            ##        ##    ##      ##      ##
                       ##########    ######              ######        ##
        ^                                              /\
     /_____\        *     .        /_______\          /..\___      .
  /__.......__\_____     /____\___/.........\________/.......\_____
 ...................................................................
 ##########^^#######A#A##A###########################A##A###########
```

---

## English

Three animated screensavers for the terminal, all with a big clock, the date and a live system status table:

- `screensaver.py` - procedurally generated landscapes;
- `planet.py` - rotating planets and the Sun;
- `newyear.py` - eight New Year scenes: tree, village, countdown, fireworks, snow globe, fireplace, northern lights, gift train (run `newyear.bat`; needs `screensaver.py` next to it).

They work on **Linux, macOS, Windows 10+, Termux (Android) and iSH (iOS)** (Windows Terminal, conhost, any ANSI terminal). Each script is a single file with no required dependencies.

### Landscapes (screensaver.py)
- **Mountains**, **city lights**, **sea shore** and **meadow**, regenerated on a timer or on demand.
- Real sun and moon for your location, stars, snow and birds.

### Planets (planet.py)
- **Earth** (coastlines, clouds, city lights, the Moon), **Mars**, **Venus**, **Jupiter** with four moons, **Saturn** with rings and the **Sun**.
- Side light, or real day and night on Earth and Mars.

### Both scripts
- **Drawing:** letters, block characters or braille dots.
- **Interface language:** Ukrainian (default) or English.
- **Automatic switching** of the landscape or planet every 1, 5, 15 or 60 minutes (off by default).
- **Settings menu:** every element can be configured, and settings are saved between runs.
- **Status table:** OS, uptime, CPU, load, memory, temperature, battery, local disks, IP address.

### Run
```bash
python3 screensaver.py
python3 planet.py
```
Optional, for richer stats:
```bash
pip install psutil
```
On Windows, `screensaver-fullscreen.bat` and `screensaver-planet.bat` start them in full screen.

### Linux, Termux, iOS
`run.sh` asks which screensaver to start. You can also name it and add options:
```bash
sh run.sh
sh run.sh newyear --scene tree
sh run.sh planet --planet saturn --stay
```
**Linux** (Debian/Ubuntu; use your package manager elsewhere):
```bash
sudo apt install python3 git python3-psutil
git clone https://github.com/GomerZp/terminal-screensaver
cd terminal-screensaver
sh run.sh
```
**Termux** (Android):
```bash
pkg install python git
git clone https://github.com/GomerZp/terminal-screensaver
cd terminal-screensaver
sh run.sh
```
While it runs, `run.sh` holds a Termux wake lock. To keep the display on, long-press the terminal and pick "Keep screen on".

**iOS** ([iSH](https://ish.app) from the App Store):
```bash
apk add python3 git
git clone https://github.com/GomerZp/terminal-screensaver
cd terminal-screensaver
sh run.sh
```
iSH is slow, so `run.sh` limits it to 4 frames per second; change it with `--fps`. To keep the display on, set Auto-Lock to Never in the iOS settings.

On a phone, turn it sideways and make the font smaller to fit more. For a narrow screen add `--no-status`. Exit with any key.

### Keys
The letter keys also work in the Russian and Ukrainian keyboard layouts.

| Key | Action |
|---|---|
| `O`, `M`, `Ctrl+O` | settings menu |
| `P` | next landscape / planet |
| `G` | letters / blocks / braille dots |
| `U` | language |
| `S`, `C`, `D` | status table, time, date on/off |
| `Space` | pause |
| any other key, `Ctrl+C` | exit |
| in the menu: arrows, `Space`, `Enter`, `Esc` | move, change, save and close |

Only in `screensaver.py`: `N` or `Ctrl+N` - new landscape, left/right - previous/next landscape.

Only in `planet.py`: `N` - next planet, `L` - light, left/right - spin speed, up/down - tilt.

### Options
Both scripts:
```
--style letters|blocks|dots    drawing
--lang uk|en                   language
--fps N                        frames per second (default 8)
--no-status, --stay (exit only by Ctrl+C), --seconds N
```
`screensaver.py`:
```
--scene mountains|city|sea|meadow|auto|off
--seed N           same seed = same landscapes
--lat, --lon       your location for sunrise/sunset (default: Kyiv)
--disk PATH        show only these disks (repeatable)
--title TEXT       status table title (default: host name)
--no-snow, --reset
```
`planet.py`:
```
--planet earth|mars|venus|jupiter|saturn|sun
--turn SECONDS     one full turn (negative = backwards, 0 = still)
--light side|real
--lon, --tilt      the point facing you
--aspect N         change it if the globe is not round
--no-clock
```

Settings are saved to `%APPDATA%\terminal-screensaver\` on Windows and `~/.config/terminal-screensaver/` on Linux and macOS (`settings.json` and `planet.json`).

### Notes
- Block characters and braille dots need a font that has them. On the bare Linux console use `--style letters`, and `--lang en` if the console font has no Cyrillic.
- Temperature on Windows is read from the ACPI thermal zone and shown as "Temp". It is not available on macOS.
- Some terminals (for example the one in VS Code) use `Ctrl+O` or `Ctrl+N` themselves; use `O` and `N` instead.
- Earth coastlines: Natural Earth (public domain).

---

## Українська

Три анімовані заставки для терміналу, усі з великим годинником, датою й таблицею стану системи:

- `screensaver.py` - процедурно згенеровані пейзажі;
- `planet.py` - планети, що обертаються, та Сонце;
- `newyear.py` - вісім новорічних сцен: ялинка, зимове село, відлік, салют, снігова куля, камін, північне сяйво, поїзд із подарунками (запуск `newyear.bat`; потрібен `screensaver.py` поруч).

Працюють на **Linux, macOS, Windows 10+, Termux (Android) та iSH (iOS)** (Windows Terminal, conhost, будь-який ANSI-термінал). Кожен скрипт - один файл без обов'язкових залежностей.

### Пейзажі (screensaver.py)
- **Гори**, **вогні міста**, **берег моря** та **луг**, які генеруються наново за таймером або за командою.
- Справжні сонце й місяць для вашої місцевості, зорі, сніг і птахи.

### Планети (planet.py)
- **Земля** (берегові лінії, хмари, вогні міст, Місяць), **Марс**, **Венера**, **Юпітер** із чотирма супутниками, **Сатурн** з кільцями та **Сонце**.
- Світло збоку або справжні день і ніч на Землі й Марсі.

### Обидва скрипти
- **Малюнок:** літери, блоки або крапки Брайля.
- **Мова інтерфейсу:** українська (типово) або англійська.
- **Автоматична зміна** пейзажу чи планети кожні 1, 5, 15 або 60 хвилин (типово вимкнено).
- **Меню налаштувань:** кожен елемент налаштовується, вибір зберігається між запусками.
- **Таблиця стану:** ОС, час роботи, процесор, навантаження, пам'ять, температура, батарея, локальні диски, IP-адреса.

### Запуск
```bash
python3 screensaver.py
python3 planet.py
```
Необов'язково, для детальнішої статистики:
```bash
pip install psutil
```
На Windows `screensaver-fullscreen.bat` і `screensaver-planet.bat` запускають їх на весь екран.

### Linux, Termux, iOS
`run.sh` запитує, яку заставку запустити. Можна одразу назвати її та додати параметри:
```bash
sh run.sh
sh run.sh newyear --scene tree
sh run.sh planet --planet saturn --stay
```
**Linux** (Debian/Ubuntu; в інших системах - свій менеджер пакетів):
```bash
sudo apt install python3 git python3-psutil
git clone https://github.com/GomerZp/terminal-screensaver
cd terminal-screensaver
sh run.sh
```
**Termux** (Android):
```bash
pkg install python git
git clone https://github.com/GomerZp/terminal-screensaver
cd terminal-screensaver
sh run.sh
```
Поки заставка працює, `run.sh` тримає wake lock Termux. Щоб екран не гас, затисніть термінал і виберіть «Keep screen on».

**iOS** ([iSH](https://ish.app) з App Store):
```bash
apk add python3 git
git clone https://github.com/GomerZp/terminal-screensaver
cd terminal-screensaver
sh run.sh
```
iSH повільний, тому `run.sh` обмежує його 4 кадрами на секунду; змінити можна через `--fps`. Щоб екран не гас, у налаштуваннях iOS виберіть «Автоблокування: ніколи».

На телефоні поверніть екран горизонтально та зменште шрифт - поміститься більше. На вузькому екрані додайте `--no-status`. Вихід - будь-яка клавіша.

### Клавіші
Літерні клавіші працюють також в українській та російській розкладках.

| Клавіша | Дія |
|---|---|
| `O`, `M`, `Ctrl+O` | меню налаштувань |
| `P` | наступний пейзаж / планета |
| `G` | літери / блоки / крапки Брайля |
| `U` | мова |
| `S`, `C`, `D` | увімкнути чи вимкнути таблицю стану, час, дату |
| `Space` | пауза |
| будь-яка інша клавіша, `Ctrl+C` | вихід |
| у меню: стрілки, `Space`, `Enter`, `Esc` | рух, зміна, зберегти й закрити |

Лише в `screensaver.py`: `N` або `Ctrl+N` - новий пейзаж, стрілки вліво/вправо - попередній/наступний.

Лише в `planet.py`: `N` - наступна планета, `L` - світло, вліво/вправо - швидкість обертання, вгору/вниз - нахил.

### Параметри
Обидва скрипти:
```
--style letters|blocks|dots    малюнок
--lang uk|en                   мова
--fps N                        кадрів на секунду (типово 8)
--no-status, --stay (вихід лише через Ctrl+C), --seconds N
```
`screensaver.py`:
```
--scene mountains|city|sea|meadow|auto|off
--seed N           той самий seed = ті самі пейзажі
--lat, --lon       координати для сходу/заходу сонця (типово: Київ)
--disk ШЛЯХ        показувати лише ці диски (можна кілька разів)
--title ТЕКСТ      заголовок таблиці (типово: ім'я комп'ютера)
--no-snow, --reset
```
`planet.py`:
```
--planet earth|mars|venus|jupiter|saturn|sun
--turn СЕКУНДИ     один повний оберт (від'ємне = назад, 0 = стоїть)
--light side|real
--lon, --tilt      точка, повернута до вас
--aspect N         змініть, якщо куля не кругла
--no-clock
```

Налаштування зберігаються в `%APPDATA%\terminal-screensaver\` на Windows і `~/.config/terminal-screensaver/` на Linux та macOS (`settings.json` і `planet.json`).

### Примітки
- Для блоків і крапок Брайля потрібен шрифт із цими символами. У звичайній консолі Linux використовуйте `--style letters`, а якщо шрифт не має кирилиці, то й `--lang en`.
- Температура на Windows береться з теплової зони ACPI і показується як «Температура». На macOS недоступна.
- Деякі термінали (наприклад, у VS Code) самі використовують `Ctrl+O` або `Ctrl+N`; натискайте `O` та `N`.
- Берегові лінії Землі: Natural Earth (суспільне надбання).

---

License: MIT
