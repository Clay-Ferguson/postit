# Postit User Guide

## Contents

- [What Postit Is](#what-postit-is)
- [Installing](#installing)
  - [Running from the Postit folder instead](#running-from-the-postit-folder-instead)
- [First Launch](#first-launch)
- [Launching](#launching)
- [Writing a Note](#writing-a-note)
  - [Saving](#saving)
  - [Cancelling](#cancelling)
- [Adding to Your Last Note](#adding-to-your-last-note)
- [Changing Settings](#changing-settings)
- [What Gets Saved](#what-gets-saved)
  - [Filenames](#filenames)
  - [Why the dates inside look different from the filename](#why-the-dates-inside-look-different-from-the-filename)
- [Customizing the Template](#customizing-the-template)
- [When Something Goes Wrong](#when-something-goes-wrong)

## What Postit Is

Postit is for the thought you need to get out of your head in the next five seconds — a phone number, a thing to look up later, a task you don't want to lose. You click the icon, a box appears, you type, you click **Save**, and it's gone from your screen and safely in a file.

That's the entire application. There's no window that stays open and no list of past notes to browse. Every note becomes a separate markdown file in one folder, named after the moment you wrote it, and you read them back with whatever you already use for markdown files.

![](img/postit-screenshot.png)

## Installing

The easiest way is the Debian package. If you have a `postit_…_all.deb` file, install it with:

```bash
sudo apt install ./postit_0.1.0_all.deb
```

`apt` fetches everything Postit needs along with it. To build the package yourself, put a copy of [windowchrome](https://github.com/Clay-Ferguson/windowchrome) in a folder beside the Postit folder, then run `./build.sh` in the Postit folder; the file lands in `dist/`, and the script offers to install it for you.

Afterwards, "Postit" appears in your application launcher. Search for it in Activities, then right-click the icon and pin it to your dock — the whole point of the app is being one click away.

To remove it, run `sudo apt remove postit`. Your notes and your settings are untouched.

### Running from the Postit folder instead

The package is the only way to install Postit. If you'd rather run it straight from its folder — to work on it, say — there's nothing to install: you just need Python 3.11 or newer, [uv](https://docs.astral.sh/uv/), and the same copy of windowchrome beside the Postit folder. The [Developer Guide](DEVELOPER_GUIDE.md#getting-started) has the details. If you don't have `uv`:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then, from the Postit folder:

```bash
./start.sh
```

Run that way, Postit won't appear in your application launcher — that entry comes with the package.

## First Launch

The first time you open Postit, it shows its **Settings** window instead of the note box, because it needs to know where your notes go:

1. **Notes folder** — where your notes go. Click **Browse…** to pick one. The folder chooser has a button for creating a new folder, if you want a fresh one.
2. **Note template** *(optional)* — a file each note is built from. Leave it empty and each note holds just what you typed. To use the template that comes with Postit, click **Browse…**; the chooser opens right on it (see [Customizing the Template](#customizing-the-template)).

You can also type a path into either field, and `~` stands for your home folder.

**Save** stays greyed out until the notes folder exists (and the template, if you entered one), and a line under the fields tells you what's still missing. Click **Save** and the note box opens, ready for your first note.

Postit won't ask again unless one of those stops working. If you later move or delete your notes folder, for example, Settings reappears the next time you launch.

If you click **Cancel** instead, Postit simply closes. Launch it again when you're ready to choose.

## Launching

Click the Postit icon. There's no splash screen and no main window — the note box comes straight up, focused and ready for typing.

You can also run it from a terminal: type `postit` if you installed the package, or run `./start.sh` from the Postit folder.

When running from the folder, the first launch takes a couple of seconds longer while `uv` builds the virtual environment. Every launch after that is immediate.

## Writing a Note

The dialog is a text area with **Append** at the bottom left and **Save** and **Cancel** at the bottom right.

Across the top is Postit's own navy title bar:

- **Drag the title bar** to move the window, and **double-click** it to maximize or restore.
- **Drag any edge or corner** to resize.
- The buttons at the right minimize, maximize and close the note box. Closing it is the same as **Cancel**.
- The **Settings** window and Postit's messages are dialogs, so they have a close button only.
- To reach GNOME's window menu — for **Always on Top**, say — press **Alt+Space**. Right-clicking the title bar doesn't open it.
- The folder and file pickers behind **Browse…** are your desktop's own, and keep its usual title bar.

Below the title bar is the menu bar:

- **File ▸ Exit** closes Postit without saving, the same as **Cancel**.
- **Options ▸ Settings** changes where notes go and which template they use (see [Changing Settings](#changing-settings)).
- **Options ▸ User Guide** opens this guide in a window of its own. You can keep typing your note while it's open, and it closes along with the note box.

Type anything you like — it's a plain text box, so multiple lines, blank lines, indentation and pasted text all work. Notes are saved as markdown, so if you write markdown (a `- ` list, a `**bold**` word, a `# heading`) it will render as markdown wherever you read your notes later. If you don't, it's just text.

**Enter always inserts a newline.** There's no keyboard shortcut for saving, deliberately — in a note box, Enter needs to mean "new line" every single time, without you having to think about it.

### Saving

Click **Save**. The note is written and the dialog closes. Nothing else happens — no confirmation popup and no desktop notification. If the dialog went away, the note was saved.

**Save is greyed out until you've typed something.** Spaces and blank lines don't count, so you can't accidentally create an empty note by clicking Save on a box you didn't type in.

### Cancelling

Click **Cancel**, press `Esc`, or choose **File ▸ Exit**. The dialog closes and nothing is written — no file is created. There is no "are you sure?" prompt, so anything you'd typed is gone.

## Adding to Your Last Note

Remembered something that belongs with the note you just wrote? Click **Append**. The box fills with your most recent note, with the cursor at the very end, ready for you to keep typing — or to change anything already there. Click **Save** and that same note is updated; no new file is created. **Cancel** leaves it exactly as it was.

"Most recent" means the note *file created* most recently in your notes folder — the last one written, whatever it's called and whenever it was last edited. Only `.md` files count, and subfolders aren't searched.

- If you'd already typed something before clicking **Append**, Postit asks before replacing it. Click **No** to keep what you typed.
- Once a note is open, **Append** greys out, and the note's filename appears in the window title.
- The template is not applied again. What you see in the box is the whole file, and that is exactly what's saved.

## Changing Settings

Choose **Options ▸ Settings** in the note box to change the notes folder or the template at any time. Whatever you've typed stays put while you do:

- **Save** — the change applies straight away, including to the note you're writing now.
- **Cancel** — you're back at your note with nothing changed.

The settings are stored in `~/.config/postit/postit-config.yaml`, a small text file you can also edit by hand. If an edit leaves it unreadable, Settings opens the next time you launch and tells you so; saving there replaces the file.

## What Gets Saved

Say you've chosen the template shown under [Customizing the Template](#customizing-the-template), it's 1:05 PM on August 21st, 2026, and you type:

```
Call the dentist about rescheduling
Ask about the Thursday slot
```

You get a file called `2026-08-21--01-05-07-PM.md` containing:

```markdown
---
tags:
  - p3
  - todo
due: 8/21/2026
start: 1:05 PM
---
Call the dentist about rescheduling
Ask about the Thursday slot
```

The block between the `---` lines is YAML frontmatter — metadata that markdown tools read and usually don't display. The `p3`/`todo` tags and the `due`/`start` times are there so notes show up as tasks in tools that look for them. Without a template, the file holds only the two lines you typed.

### Filenames

`YYYY-MM-DD--HH-MM-SS-AM.md` (or `-PM`), using a 12-hour clock. There are no slashes, spaces or colons in the name, so it's easy to type at a terminal. The files sort by date in any file manager, but not by time within one day, because of the 12-hour clock.

Save two notes within the same second and the second one becomes `2026-08-21--01-05-07-PM-2.md`. Your first note is never overwritten.

### Why the dates inside look different from the filename

The filename uses `2026-08-21` because it sorts correctly by date. The `due:` and `start:` fields use `8/21/2026` and `1:05 PM` because that's the format the Timex Extension reads. They're describing the same moment in two formats, on purpose.

## Customizing the Template

If you choose a template file in Settings, every note is built from it; without one, a note is just what you typed. Postit comes with one, `note-template.md`, which holds just `{content}`, so it changes nothing until you make your own version of it. It's in `/usr/lib/postit/postit/data/` if you installed the package, or in `postit/data/` inside the Postit folder if you run from source.

A template that adds tags and dates looks like this:

```markdown
---
tags:
  - p3
  - todo
due: {date}
start: {time}
---
{content}
```

The three words in braces get replaced when a note is saved:

| Placeholder | Becomes |
|---|---|
| `{date}` | `8/21/2026` |
| `{time}` | `1:05 PM` |
| `{content}` | What you typed in the box |

Everything else is copied through exactly as written. So you can change the tags, add fields of your own, move `{content}` above the frontmatter, or delete the frontmatter entirely and leave just `{content}` for plain notes with no metadata.

To make your own, copy `note-template.md` somewhere you keep your own files, edit the copy, and choose it under **Note template** in Settings. Don't edit the bundled file in place. In a package install it belongs to the system and is replaced on every upgrade.

The template is read fresh every time you save, so edits take effect on your very next note — there's nothing to restart.

A couple of things worth knowing:

- You don't have to use all three placeholders. A template of just `{content}` is perfectly valid.
- Your note text is inserted literally. Characters like `&` and `\` come through exactly as typed, and if you literally type `{date}` in a note it stays as `{date}` rather than turning into today's date.

## When Something Goes Wrong

Postit tells you with an error dialog rather than failing silently. The things that can go wrong:

- **The notes folder or chosen template no longer exists** — it was moved, renamed or deleted while the note box was open. The note box stays open with your text in it: open **Options ▸ Settings**, choose again, and then click **Save**.
- **"The template is not UTF-8 text"** — the template file was saved in a different text encoding. Your note stays open here too: save the template as UTF-8, or choose another one under **Options ▸ Settings**, and then click **Save**.
- **A permissions error** — Postit couldn't write into the notes folder. Open **Options ▸ Settings** and choose a folder you own.
- **"Could not save settings"** (from the Settings window) — Postit couldn't write `~/.config/postit/postit-config.yaml`. The window stays open so nothing you entered is lost; check that the `.config` folder in your home folder is writable.
- **"No note to append to"** — **Append** found no `.md` files in your notes folder. Write a note first.
- **"This system does not record when files were created"** — **Append** relies on the creation time your filesystem keeps for each file. Most do (ext4, btrfs, xfs), but some network and older filesystems don't, and there **Append** can't work.
- **"Postit — internal error"** — a bug in Postit itself. The note box stays open with your text in it, so you can still save it; the details in the message are what to include if you report the bug.

A new note that couldn't be saved leaves no half-written file behind. A note you opened with **Append** is different: if saving it fails partway, because the disk is full for example, the file can be left cut short. The whole text is still in the note box, so don't close it. Fix the problem, then click **Save** again.
