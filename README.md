<p align="center">
  <img src="exif_dater/web/icon.svg" alt="EXIF Dater logo" width="128" height="128">
</p>

<h1 align="center">EXIF Dater</h1>

<p align="center">
  Date a folder of scanned photos in batch, with help from <a href="https://platform.claude.com/docs/en/api/overview">Claude</a>
</p>

<p align="center">
  <a href="https://github.com/awalsh128/exif-dater/actions/workflows/ci.yml?query=branch%3Amain"><img src="https://github.com/awalsh128/exif-dater/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI status on main"></a>
</p>

EXIF Dater is for anyone with a folder of scanned prints that all carry the scan date. It proposes when each
photo was taken, you approve the dates on a page in your browser, and it writes them into copies of the photos
as [EXIF](https://en.wikipedia.org/wiki/Exif) data with [ExifTool](https://exiftool.org).

- 🗂️ **Works in batch:** photos from the same event are grouped, so you approve one date for all of them.
- ✅ **You decide:** no date is written until you approve it.
- 🔒 **Originals stay unchanged:** dated copies go to a `dated/` folder, each linked to its original.
- 💸 **Costs little:** dates in file or folder names are free, and the default model costs about $0.06 per 100
  photos.
- 🎯 **Testable:** compare models on photos whose dates you know, and use the cheapest one that is accurate
  enough.

<p align="center">
  <a href="https://github.com/sponsors/awalsh128"><img src="https://img.shields.io/badge/Sponsor-%E2%9D%A4-db61a2?style=for-the-badge&logo=githubsponsors&logoColor=white" alt="Sponsor awalsh128"></a>
</p>

<p align="center">
  Free and open source, and kept up by one person.<br />
  If it saves you time, <a href="https://github.com/sponsors/awalsh128">sponsor it monthly</a> or
  <a href="https://github.com/sponsors/awalsh128?frequency=one-time">leave a small one-time tip</a>. Every bit
  helps.
</p>

> [!IMPORTANT]
> Photos that can't be dated from their file or folder name are sent to the Claude API, which bills your
> account. The app asks before it sends any. See [Get API credit](#get-api-credit).

## Quick Start

Install [Node.js](https://nodejs.org/en/download) 20 or later and [Git](https://git-scm.com/downloads). There
is nothing to clone. Run the setup wizard once, and press Enter when `npx` asks to install the app. It
installs with `apt-get`; on other systems, see [What setup does](#what-setup-does) first.

```sh
npx github:awalsh128/exif-dater setup
```

Then open your photo folder. If your photos weren't taken in the `-08:00` time zone, add `--tz`, for example
`--tz -05:00`:

```sh
npx github:awalsh128/exif-dater ~/Pictures/scans
```

> [!NOTE]
> Keep the `github:awalsh128/` part of the command. The app isn't published to npm, so a bare
> `npx exif-dater` asks the public registry for that name.

## What setup does

The wizard asks before each step. It installs what's missing ([ImageMagick](https://imagemagick.org), ExifTool
and [uv](https://docs.astral.sh/uv/)), walks you through your Claude API account and billing, signs you in and
checks the result. Run it again any time; it keeps what already works.

To sign in, choose your browser (it installs Anthropic's
[`ant` CLI](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart)) or paste an API key. A
pasted key is saved as plain text in `~/.config/exif-dater/env`, readable only by you, and the app loads it.
An `ANTHROPIC_API_KEY` set in your shell takes priority over the saved key and the browser sign-in.

The wizard needs Bash and installs with `apt-get`. On other systems, install ImageMagick, ExifTool and uv
yourself, plus the `ant` CLI if you sign in with your browser, then run it.

## How it works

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

The app handles `.jpg`, `.jpeg`, `.png`, `.tif`, `.tiff`, `.webp` and `.heic` files, including those in
subfolders. On the page that opens:

1. Choose **Analyze new photos**. It shows the estimated cost and waits for you to choose **Send** before any
   photo goes to the API. Each photo is sent with its path inside the folder.
2. Check the gallery of groups, least certain first. Fix a date (`YYYY`, `YYYY-MM` or `YYYY-MM-DD`), add a
   description if you like, and tick **Approve**. **Split** separates a photo that doesn't belong. The arrow
   keys move between pages of the gallery. Click a photo to zoom in, then choose **Approve and next** to go on.
3. Choose **Write approved photos**. Dated copies appear in `dated/` inside your photo folder, in the
   same subfolders.

Press Ctrl+C in the terminal when you're done. Progress is saved in `.exif-dater.json` in the photo folder,
so you can stop and come back.

### Get better dates for less

- **Name what you know.** A file or folder name starting with a date, such as `1987 beach` or `1987-06-14`,
  dates its photos without sending them to the API. Dates within the last year are ignored as likely scan
  dates.
- **Add notes.** Put facts that help, such as birth years, moves or trips, in a text file and pass it with
  `--notes notes.txt`. The notes are sent to the API with your photos.

### If something fails

Choose **?** in the upper right. It checks the tools, the photo folder, your sign-in, your API credit and the
last run, and offers the fix: sign in again, open the billing page, test the credit, copy an install command
or retry. The credit test sends one tiny paid request, which costs under a cent.

A rejected sign-in or a billing problem stops a run at once. Finished photos are kept, so run it again after
fixing it.

## What gets written

The copies get the date at noon, one second apart within a group to keep their order. A missing month or day
becomes the first one, and only those photos get the keyword `date-estimated`. The time zone offset is
`-08:00` unless you pass `--tz`, for example `--tz -05:00`.

Each copy also records its original in the standard
[XMP](https://en.wikipedia.org/wiki/Extensible_Metadata_Platform) `DerivedFrom` field: the path relative to
the photo folder and the SHA-256 of the file. Read them with the first command; if the original was renamed or
moved, search for its hash with the second:

```sh
exiftool -DerivedFromFilePath -DerivedFromInstanceID copy.jpg
find <photo dir> -type f -exec sha256sum {} + | grep <hash after "sha256:">
```

To get the new dates into Google Photos, upload the copies from `dated/`. Its API can't change the date of
photos already there, so remove the old uploads yourself.

## Get API credit

The API is billed apart from a Claude subscription. Max, Ultra and Team plans include monthly API credit,
which you [claim](https://platform.claude.com/docs/en/about-claude/api-credits-for-subscribers) after 7 days
on the plan: on claude.ai, open **Settings → Billing** and link the Console organization you signed in to.
Otherwise, buy credit on the [Console billing page](https://platform.claude.com/settings/billing).

## Choose a model

The default is `claude-haiku-5-5`, the cheapest. Its accuracy on real scans hasn't been measured, so
[test it on photos whose dates you know](docs/choose-a-model.md), under **Model quality** on the page.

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
```

`analyze` proposes dates and `evaluate` tests models. Both ask before sending photos. To review and write the
dates, open the page.

### Options

"Page" is the command without `analyze` or `evaluate`. Add `--help` after either one for its full list.

| Option            | Works with              | What it does                                         | Default                                      |
| ----------------- | ----------------------- | ---------------------------------------------------- | -------------------------------------------- |
| `--notes <file>`  | page, analyze, evaluate | Sends a text file of helpful facts with the photos   | none                                         |
| `--tz <offset>`   | page                    | Sets the time zone offset to write                   | `-08:00`                                     |
| `--no-open`       | page                    | Starts the page without opening a browser            | opens it                                     |
| `--model <name>`  | analyze, evaluate       | Picks the model; repeat it in `evaluate` for several | Haiku; `evaluate` tests Haiku, Sonnet, Opus  |
| `--yes`           | analyze, evaluate       | Sends photos without asking first                    | asks                                         |
| `--truth <file>`  | evaluate                | Reads known dates from this CSV                      | `truth.csv`, else approved dates             |
| `--within <n>`    | evaluate                | Years of error that still count as correct           | `2`                                          |
| `--target <n>`    | evaluate                | Percent of photos a model must get within that       | `80`                                         |
| `--report <file>` | evaluate                | Also writes every answer to this JSON file           | none                                         |

## Develop

In a clone of this repository, `npx . <photo dir>` runs your working copy and `./setup.sh` starts the wizard.
See [AGENTS.md](AGENTS.md) for the layout, test commands and design rules.
