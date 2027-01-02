# Postit Developer Guide

This guide is for people who want to work on Postit: run it from source, change it, check it and package it. For what the app does, see `README.md` at the top of the project. For how to use it, see the [User Guide](USER_GUIDE.md).

- [The central idea](#the-central-idea)
- [Getting started](#getting-started)
- [Project layout](#project-layout)
- [How the app fits together](#how-the-app-fits-together)
- [Writing a note](#writing-a-note)
- [Append](#append)
- [Settings](#settings)
- [The user interface](#the-user-interface)
- [Errors](#errors)
- [Static checks](#static-checks)
- [Packaging](#packaging)
- [Rules for changes](#rules-for-changes)

## The central idea

Postit does one thing: it shows a dialog with a text area, and on **Save** writes the text to a timestamped markdown file. There is no main window. The note dialog *is* the application, and the process exits as soon as the note is written. The only state is a small config file that holds two paths.

It is a PyQt6 rewrite of an earlier bash + zenity version, meant to keep the same file format and date handling. The old version's "Note saved" desktop notification was deliberately dropped, so saving is silent. Some comments in the code refer to "the bash version"; this is the one they mean.

The modules are heavily commented, and the comments record *why* something is done the way it is. Read them before simplifying anything. `AGENTS.md`, at the top of the project, covers much of the same ground in the form of notes for AI agents.

## Getting started

### What you need

- Linux
- Python 3.11 or newer
- [uv](https://docs.astral.sh/uv/) on your `PATH`
- The `windowchrome` project, checked out beside this one (see below)

`uv` creates and refreshes the virtualenv from `pyproject.toml` on every run. There is no install step and nothing to activate, and edits to the code take effect at the next start. If you don't have `uv`:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

`.python-version` asks `uv` for Python 3.12. The code has to keep working on 3.11, which is the minimum in `pyproject.toml` and the version `ruff` and `pyright` check against. The installed package runs on the distribution's own Python and PyQt6 rather than the versions pinned in `uv.lock`.

### The `windowchrome` sibling project

The title bar and window border, the menus, the wide scroll bar, the look of the buttons and the User Guide window come from **[windowchrome](https://github.com/Clay-Ferguson/windowchrome)**, a small reusable PyQt6 library kept in its own repository so that several apps can share the same look. It is not on PyPI. `pyproject.toml` finds it by path, in a folder that must sit beside this one:

```bash
cd ..                      # the folder that holds Postit/
git clone https://github.com/Clay-Ferguson/windowchrome.git
```

giving:

```
projects/
├── Postit/
└── windowchrome/          <- must be a sibling, and named this
```

If it is missing, `./start.sh` fails immediately with an unresolved path dependency. It is installed as *editable*, so there is nothing to build, and a change made there also shows up here at the next start. Other apps use it too, so don't change it just to suit Postit.

### Running and checking

```bash
./start.sh     # run from the checkout
./lint.sh      # ruff, pyright and a syntax check of the shell scripts
```

`start.sh` runs `python -m postit` through `uv`. It first unsets `VIRTUAL_ENV`, because `uv` warns when another environment is active, as in VS Code's integrated terminal.

Postit takes no arguments apart from `--help`. The argument parser is kept so that an old launcher that still passes a notes folder fails with an error instead of being quietly ignored.

`./start.sh` uses the same `~/.config/postit` as the installed app, and so the same notes folder. To keep them apart, give it a home folder of its own:

```bash
mkdir -p /tmp/postit-dev && UV_CACHE_DIR="$HOME/.cache/uv" HOME=/tmp/postit-dev ./start.sh
```

Postit then behaves as on a first run and opens Settings.

## Project layout

| Path | What it is |
|---|---|
| `postit/__main__.py` | Entry point: the startup settings check, `QApplication`, saving the note, and error dialogs. |
| `postit/__init__.py` | `APP_NAME`, and `UI_POINT_SIZE`, the text size of the buttons and the Settings dialog. |
| `postit/note.py` | Timestamps, template rendering, the file write, and finding and rewriting the latest note for Append. No Qt. |
| `postit/birthtime.py` | A file's creation time, through `statx(2)` on Linux, where `os.stat` doesn't report it. No Qt. |
| `postit/config.py` | The config file: load, save, and the one validity rule. No Qt. |
| `postit/note_dialog.py` | `NoteDialog`: the menu bar, the text area and its buttons. |
| `postit/help.py` | The User Guide window. |
| `postit/settings_dialog.py` | `SettingsDialog`: the notes folder and template, with Browse… buttons. |
| `postit/messages.py` | Message boxes in `windowchrome`'s frame: drop-in replacements for the static `QMessageBox` calls. |
| `postit/style.py` | The look the dialogs share: button styles and scroll-bar handle color. |
| `postit/data/` | `note-template.md` (the bundled template) and `postit.png` (the window icon). |
| `docs/` | The User Guide with its screenshot, and this guide. The whole folder is shipped in the package, because the app shows the User Guide from there. |
| `start.sh` | Runs the app from the checkout, through `uv`. |
| `lint.sh` | The static checks. |
| `build.sh` | Runs `packaging/build-deb.sh`, then offers to `sudo apt install` the result. |
| `packaging/build-deb.sh` | Builds the `.deb` into `dist/`. |
| `packaging/postit.desktop` | Desktop entry template. `build-deb.sh` rewrites `Exec=` and `Icon=`. |
| `packaging/icons/` | `source.png` (the artwork), the generated PNGs under `hicolor/`, and `make-icons.py`, which regenerates them. |
| `pyproject.toml`, `uv.lock` | The version and the runtime dependencies. `package = false` there means that Postit itself is never installed into the virtualenv. |
| `ruff.toml`, `pyrightconfig.json` | Settings for the static checks, kept out of `pyproject.toml` so that it stays the list of runtime dependencies. |

The modules marked "No Qt" must stay free of Qt imports, so that they can be run without a display. `style.py` imports nothing from the package except `UI_POINT_SIZE`, so that either dialog can use it without importing the other.

## How the app fits together

`main()` in `__main__.py` is the whole life of the process:

1. **Read the command line,** which accepts only `--help`.
2. **Create the `QApplication`,** install the exception hook (see [Errors](#errors)), and set the application name, desktop file name and window icon.
3. **Check the settings** in `ensure_settings()`. If they can't be used, the Settings dialog opens before the note dialog, so that nobody types a note that has nowhere to go. Cancelling it ends the app.
4. **Run `NoteDialog`.** Cancel or `Esc` ends the app with nothing written.
5. **Write the file.** The Save button does this itself, in `NoteDialog._save()`, and closes the dialog only if it worked. There are two kinds of save:
   - A new note. The settings are read *again*, because **Options ▸ Settings** may have changed them while the note was being typed, and `note.write_note()` creates the file.
   - A note that Append opened. `note.rewrite_note()` writes the text back to it, and neither the settings nor the template plays a part.

The exit status is 0 after saving or cancelling. The outcome is also printed to the terminal, for example `Note saved to: …`.

## Writing a note

### The filename

`filename_stamp()` builds `YYYY-MM-DD--HH-MM-SS-AM` (or `-PM`), with a 12-hour clock, and `.md` is added: `2026-08-21--01-05-07-PM.md`. There are no slashes, spaces or colons, so the names are painless to type at a shell. Because the clock is 12-hour, names sort by date, but not by time within one day.

The AM/PM part is built by hand, because strftime's `%p` follows the locale and could come out as something else, or as nothing.

### Never overwriting

`write_note()` tries the names from `candidate_paths()` in order: the plain timestamp, then `-2`, `-3` and so on (`2026-08-21--01-05-07-PM-2.md`). Each is opened in exclusive-create mode (`"x"`), so checking that a name is free and taking it are a single step. A note can't land on top of another one, even one written in the same instant.

The notes folder is never created here. If it's missing, the write fails.

### The template

`render()` replaces three placeholders in the template:

| Placeholder | Replaced with | Example |
|---|---|---|
| `{date}` | Today's date, month and day unpadded | `8/21/2026` |
| `{time}` | The current time, 12-hour, hour unpadded | `1:05 PM` |
| `{content}` | What was typed | |

- **The formats are for the Timex Extension,** which reads them. That's why they differ from the filename's timestamp.
- **They are built by hand,** in `format_date()` and `format_time()`, because strftime's `%-m` and `%-I` are a glibc extension.
- **Substitution is literal,** with `str.replace`, so `&` and backslashes in a note are written as they are.
- **`{content}` is replaced last,** so a note that happens to contain `{date}` keeps it.
- **The template is read on every save,** so edits to it take effect without a restart. It has to be UTF-8. One in another encoding is reported like a missing one, as a note that couldn't be saved.
- **An empty template path means no template.** The note is then just the text.

`NoteDialog.text()` drops whitespace at the end of the note, and the file always ends with a newline. Otherwise the text is written as typed.

The bundled template, `postit/data/note-template.md`, contains only `{content}`, so it gives the same result as no template. It is a starting point for the template chooser, and is never used unless the user picks it. The User Guide has [an example with frontmatter](USER_GUIDE.md#customizing-the-template).

## Append

**Append** loads the most recently created note into the editor. **Save** then rewrites that file. `NoteDialog._open_latest()` does the work:

1. Read the settings, so that a change made under **Options ▸ Settings** counts. Only the notes folder has to be valid, since the template plays no part.
2. Find the note with `note.latest_note()`.
3. If something has been typed already, ask before replacing it.
4. Load the file, put the cursor at the end and the filename in the window title, and disable the button. Pressing it again could only reopen the same file and lose the edits.

### Which note is the latest

`latest_note()` goes by each file's **creation time** (birth time), not its modification time or its name. It looks at every `.md` file directly in the folder, whether or not Postit wrote it, and ignores subfolders.

Python's `os.stat` doesn't report the creation time on Linux, so `birthtime.py` calls glibc's `statx()` through `ctypes`. It reads `stx_btime` at byte 80 of a structure whose layout is fixed by the kernel. `st_ctime` is no substitute: on Linux it is the time of the last change to the file or its attributes.

If the system or the filesystem keeps no creation time, `BirthTimeUnavailable` is raised and Append reports it. It deliberately doesn't fall back to the modification time, because opening the wrong note would be worse than opening none.

### Rewriting in place

`rewrite_note()` truncates the file and writes it again. **Don't make this atomic** with a temporary file and `os.replace`. The replacement would be a new file with a new creation time, which is both the record of when the note was written and the thing Append goes by. The cost is that a write that fails halfway leaves the note cut short.

If the file was deleted while it was open, it is written again at the same path.

## Settings

The config file is `~/.config/postit/postit-config.yaml`:

```yaml
# Postit configuration. Edit here or under Options > Settings.
notes_dir: /home/you/Documents/notes
template: /home/you/Documents/my-template.md
```

- `notes_dir` is the folder notes are written to. It is required.
- `template` is the file each note is built from. It is optional, and empty means no template.

`~` is accepted in both, in the file and in the dialog's fields, and `normalize()` turns each into an absolute path.

This file is the only place the settings come from. There is no command-line option for the notes folder, so there is never a question of which one is in effect. It also means that installing asks nothing, and a system-wide package doesn't need to know anything about the user.

### The one validity rule

`config.problem()` decides whether settings can be used, and returns the reason if not: the notes folder must be an existing folder, and the template must be empty or an existing file. The startup check, the Settings dialog's Save button, Append and the final save all go through it. Don't add a second check that could disagree with it.

The notes folder is never created on demand, neither by Settings nor by `write_note()`, because a missing one may be a typo. The folder chooser can create one.

### Loading and saving

`load_settings()` returns the settings and an error message, and doesn't raise for a file that can't be opened or parsed. A missing or empty file isn't an error. A malformed one is, and the Settings dialog shows the message above its fields, because Save will *replace* the file, and whoever edited it by hand should know that first.

`save_settings()` writes a temporary file beside the config and then replaces the config with it, so a failed write leaves the old one whole. If the config is a symbolic link, the link stays and its target is replaced.

### When Settings opens

At startup, the dialog opens by itself if:

- the config file is missing or can't be read;
- the notes folder isn't set, or doesn't exist;
- a template is set, but doesn't exist.

**Cancel means two different things.** At startup it ends the app, and running Postit again is how to retry. When Settings was opened from the note dialog, Cancel only returns to the note.

### The dialog

Each field has a **Browse…** button that opens the desktop's own chooser, near the path already in the field. If the template field is empty, its chooser starts at the bundled template. The field itself isn't filled in with that path, because empty is a real choice, and filling it in would undo that choice every time the dialog opened.

Save is disabled while `problem()` has something to say, and a line under the fields shows what. The dialog closes only if the file was written.

## The user interface

### Window frames

`windowchrome.apply_frame()` replaces the system's title bar with a navy one and a 2px gray border, because on a dark GNOME desktop the system's bar is as dark as the window. Every window Postit opens goes through it once, before it is first shown. Its README explains it in section 13; read that before changing anything here.

- **The note dialog** has minimize, maximize and close buttons, since it is the app's main window. **Settings and message boxes** have close only.
- The title bar and the menu bar are inside the window, so their heights are added to `DIALOG_HEIGHT` and the note keeps its room.
- **Message boxes go through `messages.py`,** never the static `QMessageBox.critical()` and friends. Those build and run the box in one call and leave nothing to frame.
- **The file choosers keep the system's title bar.** They belong to the desktop and can't be framed. Don't switch to Qt's own chooser for the sake of the frame.
- GNOME's window menu isn't available by right-clicking the title bar, only with **Alt+Space**.

Rules that come with the frame:

- Never call `setContentsMargins()` on a framed window, because the frame owns those margins. Put margins on the window's layout.
- Use the default `FrameColors()`, and set no application-wide palette, stylesheet or event filter for the frame.
- Don't subclass `TitleBar` or `WindowFrame`, or connect the frame's buttons to the window's own methods. A reference from the frame back to its window caused a crash.
- Don't put the content in another bordered frame. This border is the only one the design wants.
- Don't go back to coloring the *system* title bar through Qt's `bradient` plugin. That was removed because it was too fragile.

### Menus

`NoteDialog._build_menus()` builds the menu bar: **File** with Exit, and **Options** with Settings and User Guide. Its look comes from `windowchrome.apply_menus()` (section 14 of its README), at this app's text size, so there is no menu stylesheet here. The note dialog is a `QDialog`, which has no `menuBar()` of its own, so the bar is handed to the layout with `setMenuBar()`. That puts it at the full width of the window, outside the layout's margins.

Exit does the same as Cancel.

### The User Guide window

`help.py` shows `docs/USER_GUIDE.md` with windowchrome's markdown viewer (section 5 of its README).

- **It must be a child of the note dialog.** That dialog is modal, and a window that isn't its child would take no clicks.
- **It closes with the note dialog,** in `NoteDialog.done()`. Save, Cancel and `Esc` hide the dialog without a close event, so `closeEvent()` would miss them.
- **`docs/` is part of the app.** The guide is found beside the package, both in the checkout and under `/usr/lib/postit`. Links between files in `docs/` must stay inside it, because the rest of the project isn't installed.

### The text area

- **Font:** the desktop's fixed-width font, at `NOTE_POINT_SIZE`. It is asked for through `QFontDatabase.systemFont()`, not by name, since a named font may not be installed. Lines wrap at the edge, so there is no horizontal scroll bar.
- **Colors:** `windowchrome.apply_text_fields()` sets the fill and the edge, here and on the Settings dialog's fields (section 15 of its README), so text fields look the same in every app. On a dark theme it makes a multi-line field, such as the note, a little darker than a single-line one, on purpose. The background of the dialogs is shared too (section 18), and `apply_frame()` sets it. The colors follow light and dark themes, and are computed when the dialog is built, because the theme isn't known before `QApplication` exists.
- **Scroll bar:** `windowchrome.apply_scrollbars()` draws it at twice the desktop's thickness (section 9 of its README). It is given the field's own background, or the groove would show as a darker stripe, and a handle color that matches the other apps.

### Buttons

The button look is `windowchrome`'s too (section 16 of its README), at this app's text size: `PRIMARY_BUTTON_STYLE` for Save, and `BUTTON_STYLE` for the rest.

Append sits at the left in a layout of its own, apart from the Save/Cancel button box. Where a button box places an extra button depends on the platform.

### Deliberate behavior

- **There is no keyboard shortcut for saving.** This is a free-form note, so Enter always means a new line. Don't add Ctrl+Enter.
- **There is no notification** after saving.
- **Save is disabled while the text is blank** or only whitespace, so an empty note can't be written.

### Titles and the dock icon

- **Don't set `applicationDisplayName`.** Qt appends it to every window title that isn't exactly the same, which gave "Postit — could not save — Postit". Each window spells out its whole title instead.
- **`setDesktopFileName("postit")` and `postit.desktop` belong together.** Renaming either one breaks the icon in the dock.
- **The window icon** is `postit/data/postit.png`. A run from the checkout has only that one, because the menu entry and its icons come with the package.

## Errors

An icon launch has no terminal, so a message on stderr alone would never be seen. Failures are therefore shown in a message box.

- **A note that can't be saved** is reported over the note dialog, which stays open with the text in it. The user can fix the cause, under **Options ▸ Settings** for example, and save again. `write_note()` removes a file it couldn't finish, so trying again doesn't leave a partial note beside the real one.
- **An exception in a button's code** would normally make PyQt6 abort the process, and the typed note with it. `_report_unhandled()`, installed as `sys.excepthook`, shows the end of the traceback in a box instead, and the note dialog stays open.
- **Append's failures** leave what was typed untouched.

## Static checks

There is deliberately no automated test suite. `./lint.sh` must stay clean. It runs:

- `ruff` over the project (see `ruff.toml`);
- `pyright` over the app package (see `pyrightconfig.json`);
- `bash -n`, a syntax check, over the shell scripts.

`uv` fetches `ruff` and `pyright` on demand, so they aren't listed in `pyproject.toml`.

The package build has a [smoke test](#checks-before-packing) of its own.

## Packaging

The package is the only way to install Postit. To run it from the checkout, use `./start.sh`.

### Building and installing

```bash
packaging/build-deb.sh
sudo apt install --reinstall ./dist/postit_0.1.0_all.deb
```

Or run `./build.sh`, which does both: it builds the package, then asks whether to install it (default no). Without a terminal it only builds.

`--reinstall` matters when installing over an earlier build. A rebuild keeps the version from `pyproject.toml`, and apt skips a `.deb` whose version is already installed ("postit is already the newest version") without looking at its contents.

Building needs `dpkg-deb`, which every Debian-based system has, `/usr/bin/python3` with PyYAML for the smoke test, and the `windowchrome` checkout, whose source is copied into the package. `uv` isn't needed.

The package's Maintainer field comes from your `git config user.name` and `user.email`. Without git, or to override it, set it yourself:

```bash
POSTIT_MAINTAINER="Name <email>" packaging/build-deb.sh
```

When installing from inside your home folder, `apt` may end with this notice:

```
N: Download is performed unsandboxed as root as file '.../postit_0.1.0_all.deb' couldn't be accessed by user '_apt'. - pkgAcquire::Run (13: Permission denied)
```

It's harmless, and the package still installs normally. `apt` usually reads package files as its unprivileged `_apt` user, and Ubuntu home folders are private by default, so it read the file as root instead. To avoid the notice, copy the `.deb` to a folder everyone can read, such as `/tmp`, and install it from there.

The script also points out a leftover `~/.local/share/applications/postit.desktop`, if there is one. It comes from an old install script, hides the package's menu entry, and would keep launching the checkout.

`sudo apt remove postit` removes the package. Notes and `~/.config/postit` are untouched.

### What gets installed

| Path | What it is |
|---|---|
| `/usr/bin/postit` | The launcher. |
| `/usr/lib/postit/` | The `postit` package, including its `data/`, a copy of `windowchrome`, and `docs/`, which **Options ▸ User Guide** opens. |
| `/usr/share/applications/postit.desktop` | The application-menu entry. |
| `/usr/share/icons/hicolor/*/apps/postit.png` | The menu and dock icon, at every size. |
| `/usr/share/doc/postit/copyright` | The license. |

- **It installs on any Debian-based distribution** whose repositories carry `python3-pyqt6` and Python 3.11 or newer.
- **PyQt6 and PyYAML aren't bundled.** The package depends on the distribution's own `python3-pyqt6` and `python3-yaml`, which `apt` installs along with it. It also recommends `qt6-wayland`.
- **The launcher runs `python3 -I`,** so that neither `PYTHONPATH` nor packages installed with pip in the home folder can replace the system's.
- **The whole `postit/` and `docs/` folders are copied,** so a new module, data file or image is included without changing the script.
- **The install scripts** compile the Python files, since a user can't write the compiled ones under `/usr/lib`, and refresh the icon and menu caches.

### Checks before packing

A file that the copy missed would install cleanly and fail at the first launch. So the script checks the staged files first, and packs nothing if a check fails:

- every import between modules resolves to a file that was copied;
- the bundled template and the window icon are there;
- the bundled template renders with no placeholder left over;
- the User Guide is there, and every relative link in `docs/` leads to a file in the package;
- the modules import (only the Qt-free ones if the build machine's `/usr/bin/python3` has no PyQt6).

### Icons

The icons are checked in at every size. If `packaging/icons/source.png` changes, regenerate them, along with the window icon in `postit/data/`:

```bash
uv run --no-project --with pillow packaging/icons/make-icons.py
```

## Rules for changes

- **Add no dependency without agreement.** The set is PyQt6, PyYAML and windowchrome. A new one also needs a Debian package, and an entry in `Depends:` in `packaging/build-deb.sh` as well as in `pyproject.toml`.
- **Keep Qt out of** `note.py`, `birthtime.py` and `config.py`.
- **Keep `./lint.sh` clean.**
- **Update the User Guide** when something changes for users, since the app shows it.
- **Connect code to documentation** with comments that name the markdown file in parentheses, such as `# See: (docs/DEVELOPER_GUIDE.md#append)`.
