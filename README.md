# Postit

A one-dialog utility for taking a quick note: the software equivalent of a sticky note. Launch it, type, click **Save**, and what you typed is in a file of its own, named after the moment you wrote it.

There is no main window. The note box is the whole application, and it's gone as soon as the note is saved. Notes are ordinary markdown files in a folder you choose, so you can read, search and edit them with whatever you already use.

![The Postit note box, with a short note typed into it](docs/img/postit-screenshot.png)

## Features

- **Ready to type at once.** The note box opens with the cursor in it, and `Enter` always just starts a new line.
- **One file per note,** named after the date and time, such as `2026-08-21--01-05-07-PM.md`. A new note never overwrites an earlier one.
- **Append** opens the note you created last, so that you can add to it or change it.
- **Optional template.** Every note can start out with the same tags, dates or other text. Without a template, a note is just what you typed.
- **Quiet.** Saving shows no confirmation and no notification. You only hear from Postit when something went wrong.
- **A built-in User Guide,** under **Options ▸ User Guide**.
- **Nothing to manage.** It remembers only two things: where your notes go, and which template they're built from, if any.

## Installing

Postit installs as a package on Ubuntu and other Debian-based distributions that offer PyQt6 and Python 3.11 or newer. If you have the `.deb` file, run this in the folder that holds it:

```bash
sudo apt install ./postit_0.1.0_all.deb
```

To build the package from this project instead, first put a copy of [windowchrome](https://github.com/Clay-Ferguson/windowchrome) in a folder beside this one, named `windowchrome`. Then run the following, which builds the package and offers to install it:

```bash
./build.sh
```

Afterwards, "Postit" appears in your application launcher. Pin it to your dock to keep it one click away.

`apt` may end with a notice that the download was "performed unsandboxed as root". It's harmless, and Postit is installed normally.

To remove it, run `sudo apt remove postit`. Your notes and your settings are untouched.

## Using it

The first time you open Postit, it asks for the folder to save your notes in, and optionally for a template. After that, the note box opens straight away:

| Action | Result |
|---|---|
| **Save** | Saves the note and closes Postit. It's greyed out until you've typed something. |
| **Cancel** or `Esc` | Closes Postit without saving, and without asking first. |
| **Append** | Opens the note file created last, with the cursor at the end. **Save** then updates that file instead of creating a new one. If you've already typed something, Postit asks before replacing it. |
| **File ▸ Exit** | The same as **Cancel**. |
| **Options ▸ Settings** | Changes the notes folder or the template. What you've typed is kept, and the change applies to the note you're about to save. |

If your notes folder or your template goes missing later, Postit asks for it again the next time you open it.

## Learning more

The [User Guide](docs/USER_GUIDE.md) walks through everything, including [how notes are named](docs/USER_GUIDE.md#filenames), [making your own template](docs/USER_GUIDE.md#customizing-the-template), and [what to do when something goes wrong](docs/USER_GUIDE.md#when-something-goes-wrong). The app shows the same guide under **Options ▸ User Guide**.

## Architecture

Postit is a native Linux desktop application written in **Python**, with a user interface built from **PyQt6** (Qt 6) widgets. It isn't a web or Electron app, and it has no server and no database.

| Part | Technology |
|---|---|
| Language | Python 3.11 or newer |
| User interface | PyQt6 widgets, with [windowchrome](https://github.com/Clay-Ferguson/windowchrome), a small shared library for window frames and styling |
| Notes | Plain UTF-8 markdown files, one per note |
| Settings | One YAML file, read with PyYAML |
| Development tools | `uv` for the environment, `ruff` and `pyright` for static checks |
| Packaging | A Debian package that uses the distribution's own Python, PyQt6 and PyYAML |

It runs as one short-lived process: it checks the settings, shows the note dialog, writes the file and exits. The code that builds and writes notes and reads the settings doesn't depend on Qt, so it is separate from the dialogs and can be run without a display.

The [Developer Guide](docs/DEVELOPER_GUIDE.md) covers the rest: running from source, the code layout, how notes are written, the design decisions and packaging.
