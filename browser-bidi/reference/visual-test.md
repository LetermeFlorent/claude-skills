# /browser-bidi and image measures

`$S` = `<skill dir>/scripts`, written out in full. Inside clm-box both scripts stay in box, headless only.

## /browser-bidi

`/browser-bidi <url or local folder> [widths]`.

1. `python -I "$S/visual_test.py" "<target>" 390,1440`. Widths default 390,1440, height 720 (`--height`),
   `--visible` and `--browser firefox` only if user wrote them. Local folder or file served on 127.0.0.1
   during run.
2. Output to `<project>/.ia/browser-bidi/<date-time>/` (`shot-<width>.png`, `images.json`), `.ia/` added to
   `.git/info/exclude`. Project = git root of target, or of current folder for a url; with none,
   `<temp>/claude-skills/browser-bidi/`.
3. Read each shot and flagged image lines: `blurry` (file narrower than box times dpr; dpr 3 at widths up to
   480, 2 above), `heavy` (over twice needed width), `not loaded`.
4. Answer in few lines: what breaks at which width, images to resize, folder. Script already closed browser;
   check its `browser closed` line ends with `nothing left` (SKILL.md Procedure step 5), else stop listed
   pids there.

## Image measures alone

```bash
python -I "$S/measure_images.py" --url "<url or folder>" --widths 390,1440 --out "<file.json>"
```

Per image and width: `width`, `dpr` (3 up to 480 px, else 2), `src`, `kind` (`img` or `background`), `box`
(content box for `<img>`, padding box for a background, CSS px), `natural`, `fit`, `selector`. Empty boxes
skipped; lazy images made eager and awaited up to 5 s.
