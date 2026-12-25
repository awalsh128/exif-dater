# Choose a model

EXIF Dater uses `claude-haiku-5-5` by default, the cheapest [Claude
model](https://platform.claude.com/docs/en/about-claude/models/overview). Its accuracy on real scans hasn't
been measured, so test it on at least 20 photos whose dates you know.

The steps below use the page that opens when you run the app on your photo folder, as in the
[Quick Start](../README.md#quick-start).

## 1. List the dates you know

Put them in `truth.csv` in the photo folder, with paths relative to that folder:

```csv
file,date
beach.jpg,1985-07
holidays/tree.jpg,1996
```

If dates are already right in Google Photos, a [Google Takeout](https://takeout.google.com) export can supply
them: on the app's page, **?** → **Make truth.csv from Google Photos** gives the command. Scans keep their
scan date there unless you corrected it.

Without `truth.csv`, the test uses your approved dates, which favors the model that proposed them.

## 2. Check them

On the page, open **Model quality** → **Check known dates**. Look at each photo and tick **Confirmed**, fix
its date or remove it. It points out likely mistakes: scan dates, January 1 placeholders, dates that
contradict the file name, and, after a test, dates no model agrees with.

Changes are saved to `truth.csv`; the first version is kept as `truth.csv.bak`. Don't change a date just to
agree with a model, which would make the test meaningless.

## 3. Run the test

Open **Model quality** on the page, or run:

```sh
npx github:awalsh128/exif-dater evaluate ~/Pictures/scans
```

It reports how close each model gets and what it costs, and recommends the cheapest one that meets your target
(by default, 80% of photos within 2 years). File names are hidden from the models. The test sends the photos
to each model, so it is billed too: about $0.67 for 20 photos on the three default models (Haiku, Sonnet and
Opus). The terminal shows the estimate and asks first.
