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

An animated ASCII screensaver for the terminal. It shows a procedurally generated landscape, a big clock with the date and a live system status table.

Works on **Linux, macOS and Windows 10+**: Windows Terminal, conhost, any ANSI terminal, and even the bare Linux console (ASCII only). It is a single file with no required dependencies.

### Features
- **Procedural landscapes**, regenerated on a timer or on demand:
  - **Mountains**: alpine peaks or rolling hills, snow caps, pine forests, lakes.
  - **City lights**: varied skylines, windows turning on and off, blinking antennas, a TV tower, cars, or a river with reflections.
  - **Sea shore**: waves, a sun or moon path on the water, surf, islands, a lighthouse with a rotating beam, sailboats, palms and gulls.
  - **Meadow**: grass waving in the wind, flowers, trees, a cottage, a fence, fireflies at night.
- **Real sun and moon**: day and night follow sunrise and sunset for your location.
- **Stars, snow and birds.**
- **Big clock and date.** The position is configurable (centre, edges, corners), or the clock can drift slowly to protect the screen from burn-in.
- **Status table**:
  - OS
  - uptime
  - CPU load
  - load average
  - memory
  - temperature
  - battery
  - all local disks (auto-detected)
  - IP address
- **Settings menu (Ctrl+O).** Every element can be switched on or off, and settings are saved between runs.
- **Smooth output**: only changed characters are redrawn, so there is no flicker.

### Run
```bash
python3 screensaver.py
```
Optional, for richer stats:
```bash
pip install psutil
```

### Keys
| Key | Action |
|---|---|
| `Ctrl+O` | settings menu |
| `Ctrl+N` | new landscape |
| any other key, `Ctrl+C` | exit |
| in the menu: arrows, `Space`, `Enter`, `Esc` | move, toggle, change, save and close |

### Options
```
--scene mountains|city|sea|meadow|auto|off   landscape
--seed N           same seed = same landscapes
--lat, --lon       your location for sunrise/sunset (default: Kyiv)
--fps N            frames per second (default 8)
--disk PATH        show only these disks (repeatable)
--title TEXT       status table title (default: host name)
--no-status, --no-snow, --stay (exit only by Ctrl+C), --seconds N, --reset
```
You can also set the location with the `SCREENSAVER_LAT` and `SCREENSAVER_LON` environment variables.

Settings are saved to:
- Windows: `%APPDATA%\terminal-screensaver\settings.json`
- Linux and macOS: `~/.config/terminal-screensaver/settings.json`

### Notes
- Temperature: on Windows it is read from the ACPI thermal zone and shown as "Temp". It is not available on macOS.
- Some terminals use `Ctrl+O` or `Ctrl+N` for their own commands, for example the VS Code terminal. In that case, use the menu item "Generate new now" or run the script in a standalone terminal.

---

## Українська

Анімована ASCII-заставка для терміналу. Вона показує процедурно згенерований пейзаж, великий годинник із датою та таблицю стану системи.

Працює на **Linux, macOS і Windows 10+**: Windows Terminal, conhost, будь-який ANSI-термінал і навіть звичайна консоль Linux (лише ASCII). Це один файл без обов'язкових залежностей.

### Можливості
- **Процедурні пейзажі**, які генеруються наново за таймером або за командою:
  - **Гори**: альпійські піки або пагорби, снігові шапки, соснові ліси, озера.
  - **Місто з вогнями**: різні силуети будинків, вікна, що вмикаються й гаснуть, блимаючі антени, телевежа, машини або річка з відображеннями.
  - **Берег моря**: хвилі, сонячна чи місячна доріжка на воді, прибій, острови, маяк з обертовим променем, вітрильники, пальми, чайки.
  - **Луг**: трава гойдається від вітру, квіти, дерева, хатинка, паркан, світлячки вночі.
- **Справжні сонце й місяць**: день і ніч змінюються за часом сходу й заходу сонця у вашій місцевості.
- **Зорі, сніг і птахи.**
- **Великий годинник і дата.** Положення налаштовується (центр, краї, кути), або годинник може повільно рухатися, щоб екран не вигорав.
- **Таблиця стану**:
  - ОС
  - час роботи
  - завантаження CPU
  - середнє навантаження
  - пам'ять
  - температура
  - батарея
  - усі локальні диски (знаходяться автоматично)
  - IP-адреса
- **Меню налаштувань (Ctrl+O).** Кожен елемент можна ввімкнути або вимкнути, налаштування зберігаються між запусками.
- **Плавний вивід**: перемальовуються лише змінені символи, тож екран не мерехтить.

### Запуск
```bash
python3 screensaver.py
```
Необов'язково, для детальнішої статистики:
```bash
pip install psutil
```

### Клавіші
| Клавіша | Дія |
|---|---|
| `Ctrl+O` | меню налаштувань |
| `Ctrl+N` | новий пейзаж |
| будь-яка інша клавіша, `Ctrl+C` | вихід |
| у меню: стрілки, `Space`, `Enter`, `Esc` | рух, перемикання, зміна, зберегти й закрити |

### Параметри
```
--scene mountains|city|sea|meadow|auto|off   пейзаж
--seed N           той самий seed = ті самі пейзажі
--lat, --lon       координати для сходу/заходу сонця (типово: Київ)
--fps N            кадрів на секунду (типово 8)
--disk ШЛЯХ        показувати лише ці диски (можна кілька разів)
--title ТЕКСТ      заголовок таблиці (типово: ім'я комп'ютера)
--no-status, --no-snow, --stay (вихід лише через Ctrl+C), --seconds N, --reset
```
Координати також можна задати змінними середовища `SCREENSAVER_LAT` і `SCREENSAVER_LON`.

Налаштування зберігаються у файлі:
- Windows: `%APPDATA%\terminal-screensaver\settings.json`
- Linux і macOS: `~/.config/terminal-screensaver/settings.json`

### Примітки
- Температура: на Windows вона береться з теплової зони ACPI і показується як «Temp». На macOS недоступна.
- Деякі термінали використовують `Ctrl+O` або `Ctrl+N` для власних команд, наприклад термінал VS Code. У такому разі скористайтеся пунктом меню «Generate new now» або запустіть заставку в окремому терміналі.

---

License: MIT
