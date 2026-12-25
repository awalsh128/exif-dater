# EXIF Dater

Date a folder of scanned photos in batch: it proposes dates, you approve them, and it writes them into
copies of the photos. Your originals are never changed.

## First-time setup

Install [Node.js](https://nodejs.org/en/download) 20 or later and [Git](https://git-scm.com/downloads), then
run the setup wizard. There is nothing to clone:

```sh
npx github:awalsh128/exif-dater setup
```

Press Enter when `npx` asks to install the app. The wizard asks before each step, installs what's missing
([ImageMagick](https://imagemagick.org), [ExifTool](https://exiftool.org) and
[uv](https://docs.astral.sh/uv/)), walks you through your
[Claude API](https://platform.claude.com/docs/en/api/overview) account and billing, signs you in and checks the
result. Run it again any time; it keeps what already works.

To sign in, choose your browser (it installs Anthropic's
[`ant` CLI](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart)) or paste an API key. A
pasted key is saved as plain text in `~/.config/exif-dater/env`, readable only by you, and the app loads it.
An `ANTHROPIC_API_KEY` set in your shell takes priority over both.

The wizard needs Bash and installs with `apt-get`. On other systems, install the tools it lists yourself and
run it again.

> [!IMPORTANT]
> Keep the `github:awalsh128/` part of the command. The app isn't published to npm, so a bare
> `npx exif-dater` asks the public registry for that name.

## How it works

Photos whose file or folder name starts with a date skip the Claude API, and nothing is written until you
approve it.

```mermaid
flowchart TD
    start["Start the app with your photo folder"] --> page["Choose <b>Analyze new photos</b> on the page that opens"]
    page --> named{"File or folder name starts with a date?"}
    named -->|"Yes: free"| byname["Use that date and group photos that share it"]
    named -->|"No: paid"| send["See the estimated cost and choose <b>Send</b>"]
    send --> observe["Claude estimates a date for each photo, one request each"]
    signin["API key in your shell, else saved API key, else browser sign-in"] -.->|signs in| observe
    observe --> group["One more request groups photos from the same event under one date"]
    byname --> review["Check each group in the gallery, fix or split it, and tick <b>Approve</b>"]
    group --> review
    review --> write["Choose <b>Write approved photos</b>"]
    write --> copies["Dated copies appear in <b>dated/</b> and originals stay unchanged"]
```

## Date your photos

```sh
npx github:awalsh128/exif-dater ~/Pictures/scans
```

This opens a page in your browser. It handles `.jpg`, `.jpeg`, `.png`, `.tif`, `.tiff`, `.webp` and `.heic`
files, including those in subfolders.

1. Choose **Analyze new photos**. It shows the estimated cost and waits for you to choose **Send** before any
   photo goes to the API. Each photo is sent with its path inside the folder.
2. Check the gallery of groups, least certain first. Fix a date (`YYYY`, `YYYY-MM` or `YYYY-MM-DD`), add a
   description if you like, and tick **Approve**. **Split** separates a photo that doesn't belong. The arrow
   keys change the page. Click a photo for a closer look, where you can zoom in and **Approve and next**.
3. Choose **Write approved photos**. Dated copies appear in `dated/` inside your photo folder.

If something fails, choose **?** in the upper right. It checks the tools, the photo folder, your sign-in, your
API credit and the last run, and offers the fix: sign in again, open the billing page, test the credit, copy
an install command or retry. The credit test sends one tiny paid request, which costs under a cent.

A rejected sign-in or a billing problem stops a run at once. Finished photos are kept, so run it again after
fixing it.

Press Ctrl+C in the terminal when you're done. Progress is saved in `.exif-dater.json` in the photo folder,
so you can stop and come back.

## Get better dates for less

- **Name what you know.** A file or folder name starting with a date, such as `1987 beach` or `1987-06-14`,
  dates its photos without sending them to the API. Dates within the last year are ignored as likely scan
  dates.
- **Add notes.** Put facts that help, such as birth years, moves or trips, in a text file and pass it with
  `--notes notes.txt`. The notes are sent to the API with your photos.

## What gets written

The copies get the date at noon, one second apart within a group to keep their order. A missing month or day
becomes the first one, and the photo gets the keyword `date-estimated`. The time zone offset is `-08:00`
unless you pass `--tz`, for example `--tz -05:00`.

Each copy also records its original in the standard XMP `DerivedFrom` field: the path relative to the photo
folder and the SHA-256 of the file. Read them with the first command; if the original was renamed or moved,
search for its hash with the second:

```sh
exiftool -DerivedFromFilePath -DerivedFromInstanceID copy.jpg
find <photo dir> -type f -exec sha256sum {} + | grep <hash after "sha256:">
```

To get the new dates into Google Photos, upload the copies from `dated/`. Its API can't change the date of
photos already there, so remove the old uploads yourself.

## Get API credit

The API is billed apart from a Claude subscription. Max, Ultra and Team plans include monthly API credit, which
you [claim](https://platform.claude.com/docs/en/about-claude/api-credits-for-subscribers) after 7 days on the
plan: on claude.ai, open **Settings → Billing** and link the Console organization you signed in to. Otherwise,
buy credit on the [Console billing page](https://platform.claude.com/settings/billing).

## Choose a model

The default is `claude-haiku-5-5`, the cheapest. Its accuracy on real scans hasn't been measured, so test it
on at least 20 photos whose dates you know. List them in `truth.csv` in the photo folder, with paths relative
to that folder:

```csv
file,date
beach.jpg,1985-07
holidays/tree.jpg,1996
```

If dates are already right in Google Photos, a [Google Takeout](https://takeout.google.com) export can supply
them: **?** → **Make truth.csv from Google Photos** gives the command. Scans keep their scan date there unless
you corrected it.

Under **Model quality** → **Check known dates**, look at each photo and tick **Confirmed**, fix its date or
remove it. It points out likely mistakes: scan dates, January 1 placeholders, dates that contradict the file
name, and, after a test, dates no model agrees with. Changes are saved to `truth.csv`; the first version is
kept as `truth.csv.bak`. Don't change a date just to agree with a model, which would make the test meaningless.

Then open **Model quality** on the page, or run:

```sh
npx github:awalsh128/exif-dater evaluate ~/Pictures/scans
```

It reports how close each model gets and what it costs, and recommends the cheapest one that meets your target
(by default, 80% of photos within 2 years). File names are hidden from the models. Without `truth.csv`, your
approved dates are used, which favors the model that proposed them.

Rough API cost per 100 photos, from prices as of 2026-11-03 (grouping them adds a little):

| Model               | Estimate |
| ------------------- | -------- |
| `claude-haiku-5-5`  | $0.06    |
| `claude-sonnet-5-5` | $1.10    |
| `claude-opus-5-5`   | $2.20    |
| `claude-fable-5-2`  | $4.40    |

## Use the terminal

```sh
npx github:awalsh128/exif-dater analyze ~/Pictures/scans --model claude-sonnet-5-5
npx github:awalsh128/exif-dater evaluate ~/Pictures/scans --report report.json
npx github:awalsh128/exif-dater analyze --help
```

`analyze` and `evaluate` ask before sending photos; `--yes` skips the question. Add `--no-open` to start the
page without opening a browser.

## Develop

In a clone of this repository, `npx . <photo dir>` runs your working copy and `./setup.sh` starts the wizard.
See [AGENTS.md](AGENTS.md) for the layout, test commands and design rules.
