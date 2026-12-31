# Gamebase64 Browser and Player

Gamebase64 Browser and Player is a desktop browser and player for the **GameBase 64 (GB64)** collection of Commodore 64 games. It converts the GB64 database you supply into `gbc64.sqlite3`, shows each game's metadata, screenshot, cover, music and extras (manuals, adverts, maps, tips, magazine covers…), and launches games in the [VICE](https://vice-emu.sourceforge.io/) emulator with one click.

> **Tested with GameBase 64 v19** (`GBC_v19.mdb`, 30,000 games, July 2023). The app converts other versions too, but some details may be missing.

The game files and the database don't come with the app. You download them yourself, and the app converts the database and extracts the zips into a `data/` folder. [Get the source zips](#1-get-the-source-zips) has the download links and steps.

## What the app does

- **Browse and filter** the game list by genre, year, publisher and developer, using the dropdown filters.
- **Game details**: the *Info* tab (publisher, developer, programmer, artist, musician, genre, language, players, cracker, link…), the *Notes* tab (comments and memo) and the *Extras* tab (adverts, covers, manuals, maps, tips and so on, with missing files marked).
- **Preview**: switch between the in-game screenshot and the cover.
- **Action buttons**: *Screenshot*, *Cover*, *Reveal game file* (show the zip in Finder/Explorer), and *Launch in VICE*.
- **Launch in VICE**: extracts the game's zip into `data/cache/run/<id>` and starts `x64sc -autostart` on the image named in the database (`FileToRun`), or else the first `.d64/.g64/.t64/.tap/.crt/.prg…` found. It runs fullscreen with the chosen controller on joystick port 2.

## Screenshots

The main window at start-up:

![Main window at start-up](images/screenshots/screenshot-1.jpg)

A game selected, showing its screenshot and info:

![Game selected, showing its screenshot and info](images/screenshots/screenshot-2.jpg)

The Extras tab, with the cover and the list of manuals, adverts and more:

![Extras tab with the cover preview](images/screenshots/screenshot-3.jpg)

Searching by name:

![Searching for a game](images/screenshots/screenshot-4.jpg)

The genre filter:

![Genre filter dropdown](images/screenshots/screenshot-7.jpg)

Settings:

![Settings window](images/screenshots/screenshot-5.jpg)

Populate folders:

![Populate folders window](images/screenshots/screenshot-6.jpg)

Help:

![Help window](images/screenshots/screenshot-8.jpg)

## Using the app

- **Search**: type in the *Search* field above the list to filter games by name as you type. Click **Clear** to empty the field and show all games again.
- **Filters**: the dropdowns below the search box narrow the list by genre, year, publisher and developer. They combine with the search text.
- **Selecting a game**: click a game in the list to see its screenshot, details and extras. Buttons are greyed out when the matching file is missing.
- **Launching a game**: select it and click **Launch in VICE**, or double-click it in the list. VICE must be installed (see *Settings*), and the game's zip must be present in the data folder.
- **Other buttons**: **Populate folders…** converts the database and extracts the source zips, **Settings…** configures the controller, VICE and data folder, and **Quit** closes the app.

## Requirements

- Python 3 with Tk (the standard `tkinter`)
- [access-parser](https://github.com/ClarotyICS/access_parser) (reads the database), [Pillow](https://python-pillow.org/) and [certifi](https://github.com/certifi/python-certifi) (certificates for the update check): `pip install -r requirements.txt`
- [VICE](https://vice-emu.sourceforge.io/) (the `x64sc` emulator) to launch games. Browsing works without it.

### Quick start with the launchers

Double-click the launcher for your system. On first run it finds Python 3, creates a `.venv` virtual environment, installs `requirements.txt` and starts the app. Later runs skip any step already done.

| System | Launcher |
| --- | --- |
| macOS | `start_macos.command` |
| Windows | `start_windows.bat` |
| Linux | `start_linux.sh` (run from a terminal, or choose "Run" in your file manager) |

If Python or `tkinter` is missing, the launcher says how to install it.

### Run from the command line

```sh
python gamebase64.py
```

## Where the files are

When you run from source, or use the Windows or Linux download, `config.json`, `gbc64.sqlite3`, `sources/` and `data/` are next to the app. The rest of this README calls that folder "next to the app".

The macOS app keeps them in `~/Library/Application Support/Gamebase64` (in Finder: **Go > Go to Folder…**). If it already finds `config.json` or `gbc64.sqlite3` next to the app, it keeps using that folder. You can choose other data and sources folders in the *Populate folders* window; the database and `config.json` stay put.

## Populating the folders

The app finds files under a **data folder** (default `./data` next to the app). Its layout follows the paths stored in the database:

```
data/
├── games/              game zips, in the collection's sub-folders (0, a1, a2, b1 … e …)
├── screenshots/        in-game screenshots (same sub-folders)
├── music/              SID files: GAMES, MUSICIANS, DEMOS (HVSC layout)
├── extras/             Cover, Adverts, Docs, Books, Magcover, Maps, Tips, Videos, mp3s…
├── extras_runnable/    extras that can run in the emulator (Disks, Tapes, Carts, Coverdisks, Covertapes, PD-Disks, SceneMags)
├── covers/             generated front covers ({GA_Id}.jpg)
├── cache/              temporary images created at launch
└── vice/               optional vicerc config (and x64sc.exe on Windows)
```

### 1. Get the source zips

The app is tested with **GameBase 64 v19** (30,000 games, July 2023). Download the v19 files; other versions may not work fully.

You need the database and `Games.zip`. Everything else is optional and adds screenshots, music and extras.

| What | Where to download it |
| --- | --- |
| Database | GB64 downloads page: <https://gb64.com/downloads.php> |
| Games, screenshots and extras | Internet Archive, Gamebase 64 version19: <https://archive.org/details/gb64v19> |

1. Create a folder for the downloads. The app looks in `sources` next to the app, but you can pick any folder in the *Populate folders* window.
2. On the GB64 downloads page, find "GB64 v19 Database" and download `gb64v19.7z` (about 7 MB).
3. Open `gb64v19.7z` and copy the `gb64v19.zip` inside it to your sources folder. Leave `gb64v19.zip` zipped. If your system can't open `.7z` files, use [7-Zip](https://www.7-zip.org/) on Windows, [The Unarchiver](https://theunarchiver.com/) on macOS or `7z x gb64v19.7z` on Linux.
4. On the Internet Archive page, open the full file list (**Show all**) and download `Games.zip` (about 800 MB) to the sources folder.
5. For the in-game screenshots, download `Screenshots.zip` (about 120 MB) from the same list.
6. For covers, manuals, maps and other extras, open the `Extras` folder in that list and download the zips you want. All of them together take about 15 GB; `Docs.zip` (6 GB) and `Cover.zip` (2 GB) are the largest.
7. Put all the zips directly in the sources folder, without an `Extras` sub-folder. Don't rename or unzip them, because the app recognises them by name.

`gb64v19.zip` contains a Windows setup program. You don't need to run it, even on Windows, because the app reads the database out of it. If you already have `GBC_v19.mdb`, you can use that instead of `gb64v19.zip`.

All credit for the GB64 data and files goes to the GameBase 64 project (<http://www.gb64.com/>) and its contributors.

This is where each file ends up:

| File | Extracted to |
| --- | --- |
| `gb64v19.zip` (or `GBC_v19.mdb`) | converted to `gbc64.sqlite3` next to the app |
| `Games.zip` | `data/games` (sub-folders `0`, `a1` … `e`) |
| `Screenshots.zip` | `data/screenshots` |
| `Disks.zip`, `Tapes.zip`, `Carts.zip`, `Coverdisks.zip`, `Covertapes.zip`, `PD-Disks.zip`, `SceneMags.zip` | `data/extras_runnable/<name>` |
| `Cover.zip`, `Adverts.zip`, `Docs.zip`, `Books.zip`, `Magcover.zip`, `Missing.zip`, `Maps.zip`, `Tips.zip`, `Listings.zip`, `Longplays.zip`, `Videos.zip`, `mp3s.zip`, `mkv.zip`, `Trailer.zip` | `data/extras/<name>` |
| `Photos.zip`, `Type-Ins.zip` | `data/extras/<name>` (not referenced by the database) |
| `Music.zip` (optional, HVSC with `GAMES`, `MUSICIANS`, `DEMOS`) | `data/music` |

The app converts the database once, and again only when the sources folder holds a different version. It keeps the previous one as `gbc64.sqlite3.bak`. If the version isn't v19, the app warns you that it hasn't been tested. Maintainers can check a new release with `python tools/verify_mdb.py GBC_v19.mdb` (needs mdbtools).

The app skips any zip you didn't download and marks the related files as missing. `Music.zip`, `Videos.zip` and `Longplays.zip` aren't in the Internet Archive collection, so expect those three to be listed as missing.

### 2. Convert and extract them

**From the app:** click **Populate folders…**, optionally pick a different *Data folder* and *Sources folder*, click **Create Folder Structure**, then **Populate folders**.

**From the command line:**

```sh
python populate.py --dry-run   # show what would be extracted
python populate.py             # convert the database and extract
python data_audit.py           # just create the folder tree
```

At startup, if there is no database yet, the app opens the *Populate folders* window.

Re-running is safe. Files that already exist with the same size are skipped, and unsafe zip paths are ignored. Names are matched case-insensitively and ignore macOS/Windows Unicode differences.

## Settings

Open **Settings…** from the main window. Everything is saved in `config.json` next to the app.

| Setting | What it does |
| --- | --- |
| **Controller** | VICE joystick device for port 2: numpad keys, VICE keyset 1, or a real joystick/gamepad. |
| **VICE executable** | Path to `x64sc`, its folder or `x64sc.app`. If empty, the app searches `VICE_PATH`, the saved setting, `data/vice`, your `PATH`, and the usual install locations. |
| **Extra arguments** | Added to the VICE command line at every launch. |
| **Data folder** | Point the app at a data folder elsewhere, for example on an external drive. |

## Building a standalone app

```sh
pip install -r requirements.txt
python build.py
```

On Windows and Linux, `data/vice` is copied next to the app in `dist/`. The build includes neither the database nor the game data. The large game data folder is chosen in Settings, or on Windows and Linux placed next to the app as `data/`.


### Downloads and first launch (code signing)

Each GitHub release has a build for Windows, macOS and Linux, produced by the GitHub Actions workflow in `.github/workflows/build.yml` whenever a release is published. On Windows and Linux, unzip the archive and keep the `data/` folder next to the app. The macOS app can be moved anywhere; see *Where the files are*. VICE is not bundled; install it system-wide or point the app to it in Settings.

The builds are **not code signed**. Signing needs a paid Apple Developer account (macOS) or a code-signing certificate (Windows), which this hobby project does not have. Your OS will therefore warn you the first time. The app is safe to run if you downloaded it from this repository's releases; the steps below get past the warning:

- **macOS**: the app is ad-hoc signed only, so Gatekeeper says it "cannot be opened because the developer cannot be verified" (or that it is damaged). Right-click (or Control-click) `Gamebase64.app` and choose **Open**, then click **Open** in the dialog. You only need to do this once. If macOS still refuses, open **System Settings → Privacy & Security** and click **Open Anyway**, or run `xattr -dr com.apple.quarantine Gamebase64.app` in Terminal.
- **Windows**: SmartScreen shows "Windows protected your PC". Click **More info**, then **Run anyway**. If the zip was blocked, right-click it, choose **Properties** and tick **Unblock** before extracting.
- **Linux**: make the file executable if needed (`chmod +x Gamebase64`) and run it from a terminal or your file manager. Python and Tk are not needed, but the binary is built on Ubuntu 22.04, so very old distributions may lack a compatible glibc.

The macOS build is for Apple Silicon (arm64) Macs. On an Intel Mac, run from source or build it yourself with `python build.py`.

## Updates

The app can tell you when a newer release is published on [GitHub](https://github.com/dimfilhub/Gamebase64/releases). Once a day, a few seconds after it starts, it asks GitHub for the latest release and, if that is newer than yours, shows a window with **Open download page**, **Skip this version** and **Later**. Nothing is shown when you are up to date or offline.

- **Help > Check for Updates…** checks right away and always answers (a skipped version is shown again here).
- **Help > Check for updates at startup** switches the automatic check off; the choice is kept.
- Only an ordinary request for the project's public releases page is sent: no personal data. Nothing is downloaded or installed; you update by getting the new version yourself.

## Credits

The start-up photo (`images/c64.jpg`) is [Commodore64.jpg](https://commons.wikimedia.org/wiki/File:Commodore64.jpg) from Wikimedia Commons, licensed [CC BY-SA 2.5](https://creativecommons.org/licenses/by-sa/2.5/), resized.

## License

The code is released under the [MIT License](LICENSE). The GB64 data and the start-up photo are covered by their own terms, as described in Credits.

If Gamebase64 Browser and Player is useful to you, you can support its development on [Ko-fi](https://ko-fi.com/dimfil).
