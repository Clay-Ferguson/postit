# Notes to AI Agents

## What this is

Postit is a PyQt6 desktop app that does exactly one thing: pop a dialog with a text area, and on **Save** write what you typed into a timestamped markdown file. (Or, after **Append**, rewrite the most recently created note instead.) There is no main window. The note dialog *is* the application, and the process exits as soon as the note is written. The only state is a small per-user config file holding two paths.

It's a rewrite of an older bash + zenity version (`../Postit--bash`), kept behavior-for-behavior identical except that the old version's desktop notification after saving was deliberately dropped.

The notes folder and the (optional) note template are **settings, read from `~/.config/postit/postit-config.yaml`** (keys `notes_dir` and `template`). Nothing is passed on the command line and installing asks nothing. That is what lets a system-wide package (a `.deb`) install Postit without knowing anything about the user. The template may be left empty, in which case a note is saved as exactly the text typed. At startup, if the file is missing or unparseable, the notes folder is unset or doesn't exist, or a template is set but doesn't exist, the **Settings dialog opens before the note dialog**, and cancelling it exits the app. The note dialog's **Options ▸ Settings** changes either path later.

The modules are heavily commented, and the comments record *why*. Read the comments at a site before "simplifying" it. See `docs/USER_GUIDE.md` for end-user documentation, including the template reference ("Customizing the Template"), and `docs/DEVELOPER_GUIDE.md` for the technical documentation.

## Running

```bash
./start.sh
./lint.sh
```

`start.sh` runs through `uv`; `pyproject.toml` sets `package = false`, so there is no install step and edits are live. There is deliberately no automated test suite; `./lint.sh` (ruff, pyright, `bash -n`) must stay clean.

## Layout

Top level: `postit/` (the app), `docs/` (the User Guide with its screenshot, and the Developer Guide; shipped in the `.deb`, because the app shows the User Guide from there), `packaging/` (`build-deb.sh`, the `.desktop` template, and `icons/` with `source.png`, `make-icons.py` and the generated hicolor PNGs), `start.sh`, `lint.sh` and `build.sh` (runs `packaging/build-deb.sh`, then offers to install the result). Tool settings live in `ruff.toml` and `pyrightconfig.json`, so `pyproject.toml` stays the runtime dependency list. The package, split so that everything testable is free of Qt:

- `__init__.py` — `APP_NAME` and `UI_POINT_SIZE`, the size of the buttons and the Settings dialog's labels and fields.
- `note.py` — **the model, no Qt imports.** Timestamp formatting, template rendering, and the file write. Two details worth not "simplifying":
  - `format_date`/`format_time` build their strings by hand instead of using strftime's `%-m`/`%-I`, which are a glibc extension. The formats (`8/21/2026`, `1:05 PM`) are what the Timex Extension reads, and are deliberately different from the filename timestamp (`2026-08-21--01-05-07-PM`, built by `filename_stamp` without strftime's locale-dependent `%p`).
  - `write_note` walks `candidate_paths()` (the stamped name, then `-2`, `-3`, …) and opens each in exclusive-create (`"x"`) mode, so a note is never silently overwritten — not even by one written in the same instant. An empty template path means no template (the note is just the content). It does **not** create the notes folder; see "Deliberate behavior".
  - `latest_note` picks Append's note by **birth time** (from `birthtime.py`), never mtime or filename, among `.md` regular files directly in the folder. `rewrite_note` truncates and rewrites **in place** rather than temp-file + `os.replace`, because a replacement is a new inode with a new birth time — don't make it "atomic".
- `birthtime.py` — **no Qt imports.** A file's creation time. `os.stat` has no `st_birthtime` on Linux, so it calls glibc's `statx()` through ctypes (fixed kernel struct layout, `stx_btime` at byte 80). When the platform or filesystem has no birth time it raises `BirthTimeUnavailable` (an `OSError`) rather than falling back to mtime/ctime — opening the wrong note is worse than refusing.
- `config.py` — **the settings, no Qt imports.** The same YAML-config approach as the sibling `sonar` project. Its pieces:
  - `Settings` (two absolute paths; `""` means not set, which is valid for `template`).
  - `load_settings()`, which returns the settings plus an error message instead of raising. A missing file is no error; an unreadable or malformed one is, because the Settings dialog opened over it will replace the file on Save and needs to say so.
  - `save_settings()`, atomic (temp file + `os.replace`, symlinks followed), so a failed write leaves the old file whole.
  - `problem()`: the **single validity rule** (the folder is an existing directory; the template is empty or an existing file), shared by the startup check and the dialog's Save button. Don't let the two drift apart.
  - `DATA_DIR` (`postit/data/`) and `BUNDLED_TEMPLATE`, the shipped `data/note-template.md`. It is only where the template chooser starts when the field is empty, and never used unless chosen — the dialog does not pre-fill it, because empty is a real choice.
- `style.py` — the shared look: `BUTTON_STYLE` and, for Save, `PRIMARY_BUTTON_STYLE` (windowchrome's button look at the app's text size, `../windowchrome/README.md` §16; `messages.py` puts the same look on every message box), `SCROLLBAR_HANDLE` (`#777777`, the GTK theme's scroll-bar gray, as in Start Menu), and `field_background()`, the note field's fill, derived from the live `QPalette` at build time because no theme is attached until `QApplication` exists. Imports nothing from the package except `UI_POINT_SIZE`, so either dialog can use it without importing the other.
- `note_dialog.py` — `NoteDialog`.
  - **Layout.** The text area and the button row sit directly on the `QDialog` in a single layout with one 10px margin — no inner frame, no second level of padding; windowchrome's 2px frame border is the only border the app has. The button row is an explicit `QHBoxLayout`, with Append at the left and the Save/Cancel `QDialogButtonBox` at the right, so its position doesn't depend on the box's per-platform button ordering.
  - **Menus.** `_build_menus()`, the same pattern as Crenel's: File ▸ Exit (the same as Cancel), Options ▸ Settings and Options ▸ User Guide. A `QDialog` has no `menuBar()`, so the bar goes in with `layout.setMenuBar()`. The look is `windowchrome.apply_menus()` (§14); don't add a menu stylesheet here.
  - **`done()`** closes the User Guide window. Not `closeEvent()`: Save, Cancel and Escape hide a `QDialog` without one.
  - **Save.** `_save()` writes the note itself and accepts the dialog **only if the write succeeded**; a failure is a `messages.critical()` box over the dialog (a bare stderr traceback is invisible when launched from a desktop icon), with the typed note still there. Don't move the write back to after the dialog has closed: any failure then loses the note. Settings are **read again on every Save**, so a change made under Options ▸ Settings applies to the note being saved. When `note_path()` is set (Append), the config is skipped and `rewrite_note` writes the text back as typed, with no template.
  - **Append.** Loads `latest_note()` into the editor (asking first if text was typed), records it for `note_path()`, puts it in the window title, and disables itself. It validates only the folder, via `problem(settings._replace(template=""))`, since the template plays no part in a rewrite.
  - **Font.** The note is set in the desktop's fixed-width face at `NOTE_POINT_SIZE`, larger than `UI_POINT_SIZE`. The family is asked for through `QFontDatabase.systemFont(FixedFont)` rather than named, so don't replace it with a hardcoded "Monospace"/"DejaVu Sans Mono" that may not be installed. Wrapping stays at the widget edge — monospace here is for a steadier, more legible note, not for lining up columns — so there is still no horizontal scrollbar.
  - **Field look.** `windowchrome.apply_text_fields()` (§15), as on the Settings dialog's fields, but with `base=field_background()`: the note area is deliberately darker than the shared fill on a dark theme. Don't change it to the library's default.
  - **Scroll bar.** The vertical scroll bar is drawn at twice the desktop's own thickness through `windowchrome.apply_scrollbars()` — a shared decision, not a Postit-local one, so change it in the library or not at all (`../windowchrome/README.md` §9). It is handed `field_background()` explicitly, because the field is *not* painted in the palette's `Base` the library would otherwise assume, and the groove would read as a darker stripe against it, and `handle=SCROLLBAR_HANDLE` to match the other apps.
  - **Frame.** `apply_frame(self, minimize=True, maximize=True)`: this `QDialog` is the app's main window, so it keeps the minimize and maximize buttons a dialog would otherwise lose. The title bar is inside the window, as is the menu bar, so both heights are added to `DIALOG_HEIGHT` to give the note its full room.
- `help.py` — the User Guide window: `docs/USER_GUIDE.md` through `windowchrome.show_markdown(..., shared_look=True)`, as in Crenel. It must be parented to the note dialog, which is modal: an unparented window would take no clicks. `docs/` is therefore runtime content, and relative links in it must stay inside `docs/`.
- `settings_dialog.py` — `SettingsDialog`: two path fields, each with a Browse… button (`QFileDialog.getExistingDirectory` / `getOpenFileName`, the pickers `sonar` uses). The fields get `windowchrome.apply_text_fields()` (§15), and their font through `setFont()`, because a field with a stylesheet doesn't inherit the dialog's size. Framed with the default close button only.
  - Save is disabled while `problem()` has something to say, and a hint label under the fields shows that message.
  - `_save()` closes the dialog only if the write succeeded.
- `messages.py` — framed drop-in replacements for the static `QMessageBox.critical()`/`warning()`/`information()`/`question()`, same arguments and results (copied from Start Menu's). Every message box goes through it; see "Things that will bite you".
- `__main__.py` — argparse (no arguments; kept for `--help`), `QApplication`, the `sys.excepthook` that turns an exception escaping a slot into a dialog instead of a process abort (which would lose the typed note), `ensure_settings()`, and run the note dialog, which does the saving.
- `data/` — `note-template.md` (the bundled template) and `postit.png` (the window icon, which a checkout run needs because no desktop entry supplies one). Found through `config.DATA_DIR`.

## Things that will bite you

- **The window frame and the wide scroll bar live in `windowchrome`, not here — read `../windowchrome/README.md` §13 and §9 before touching either.** `windowchrome` is a sibling library (`[tool.uv.sources]` in `pyproject.toml` points at `../windowchrome`, editable, so an edit there is live here with no reinstall; the checkout has to *be* a sibling or `uv run` fails outright). Postit takes six things from it: `apply_frame()` (§13) on every window; `apply_scrollbars()` (§9) on the note field, with `handle=SCROLLBAR_HANDLE`; the text field look (§15), `apply_text_fields()`, on every text field; the button look (§16), as `button_style()` in `style.py` and `apply_buttons()` in `messages.py`; the menu look (§14), `apply_menus()`; and the markdown viewer (§5) for the User Guide. None has a setup call around `QApplication`. Don't edit `windowchrome` from here: every app shares it.

- **Don't set `applicationDisplayName`.** Qt appends it to every window title that isn't exactly it, which doubled "Postit — could not save" into "Postit — could not save — Postit". Each window spells out its own full title (`"Settings — Postit"`, `"Postit — internal error"`, …).

- **Every window Postit opens is framed through `windowchrome.apply_frame()`, which replaces the system title bar with its own navy one and a 2px gray border.** `apply_frame(self)` goes in each dialog's constructor, before the first `show()`/`exec()`. Message boxes never use the static `QMessageBox.critical()` and friends, which build and run the box in one call and leave nothing to frame — they go through `messages.py`; a box built by hand gets `apply_frame(box)` before `exec()`. The `QFileDialog` pickers stay native: GNOME's chooser belongs to another process and can't be framed, and that is accepted — don't switch to `DontUseNativeDialog` to frame them. Rules that come with it (§13):
  - The frame owns each window's contents margins. Never call `setContentsMargins()` on a framed window; margins go on its layout.
  - Use the default `FrameColors()`, and set nothing application-wide (palette, stylesheet, event filter) for it.
  - Don't subclass `TitleBar`/`WindowFrame` or connect frame buttons to window slots: a reference from the frame back to its window crashed on collection.
  - Don't nest a dialog's content in a bordered frame: the frame's border is the only one the design wants.
  - The old approach — coloring the *system* title bar through Qt's `bradient` decoration plugin and the application palette — was removed as too fragile; don't bring it back.

- **The `.deb` is built by `packaging/build-deb.sh`.** It copies the whole `postit/` (including `data/`), `windowchrome/` and `docs/` trees, installs the hicolor icons, then smoke-tests the stage before packing: every intra-package import resolves to a staged file, the data files exist, the bundled template renders with every placeholder substituted, every relative link in `docs/` resolves, and the modules import (only the Qt-free ones when the system python3 has no PyQt6). Regenerate icons with `uv run --no-project --with pillow packaging/icons/make-icons.py`.
  - PyQt6 and PyYAML come from apt (`python3-pyqt6`, `python3-yaml`) and are not bundled. A new third-party dependency needs a Debian package, and must be added to the script's `Depends:` as well as to `pyproject.toml`.
  - The launcher runs `python3 -I`, so neither `PYTHONPATH` nor pip user installs can shadow the system packages.
  - `__main__` calls `setDesktopFileName("postit")` to tie the window to `postit.desktop`, so renaming either one breaks the icon in the dock.

## Deliberate behavior

- **No Ctrl+Enter save accelerator.** This is a free-form note, so Enter always means a newline. Don't add one.
- **No desktop notification** on save. The bash version had one; it was explicitly removed in this rewrite.
- Save is disabled while the text is blank or whitespace-only, mirroring the bash version's `[ -n "$NOTE_CONTENT" ]` check.
- **Cancel in the Settings dialog means two different things.** At startup it exits the app (the user reruns Postit to try again). From the note dialog's Options ▸ Settings it only closes Settings and returns to the note.
- **Settings' Save requires the notes folder (and the template, if one is entered) to already exist, and the notes folder is never created on demand** — not by Settings, not by `write_note`. The folder picker can create one.
- **No command-line notes folder.** The config file is the only source of truth, so there is never a question of which folder is in effect.

## Working in this repo

* Do not commit changes to 'git' repository, or offer to. Only the Human developer will do commits.
