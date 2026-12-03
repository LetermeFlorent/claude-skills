# Worker: page proof, sign-in, hidden tests

Rules of `worker-brief.md` for chains with a page proof, a sign-in box, or a test that opens a window or plays
sound.

- Page proof with nothing to click: `python -I <repo>/browser-bidi/scripts/visual_test.py "<url>" 390,1440`,
  read each screenshot, then browser-bidi Procedure step 5 for the port it released. launch.py and bidi.py
  only to click, type, wait for a selector or sign in. Headless always. Visual proof pastes command,
  screenshot path and a text or value read showing the change.
- The user never hears or sees a test: sound muted or sent to a dummy device (`SDL_AUDIODRIVER=dummy`,
  `--mute-audio`, null sink), windows hidden (headless mode, `QT_QPA_PLATFORM=offscreen`,
  `xvfb-run`, an off-screen desktop). No hidden way for that program: `skipped:` names the test and why,
  never run it in the open.
- Sign-in window (`--login`): only when your box is that sign-in. Use signed-in port Answers give; none:
  `done: no`, sign-in under findings.
