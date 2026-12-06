# watch-subagents

To install it, see `INSTALL.md` at the root of the repository.

When Claude hands work to helper agents running in the background, it used to wait for their answers. A helper stuck on a command that never ends, or trying the same thing again and again, never answers, and everything stopped there without anyone noticing.

Now Claude checks at a pace it picks itself: about half the time the helpers still need, between 2 and 15 minutes, and not at all when it is sure they finish within 2 minutes. A small script reads each helper's log and says, for each one, whether it is working, silent for more than 10 minutes, or repeating the same command. A helper flagged once gets a message telling it how to get out. Flagged a second time, it is stopped and a fresh helper takes over from where the first one was, with the list of files it had already written.

`/drive` uses it on its own for every run. `/watch` starts it by hand in any session; `/watch 10` checks every 10 minutes.

## What is in the folder

`SKILL.md` holds the rules. `scripts/watch.py` waits, then prints one line per helper; it reads the logs through the scripts of the stop-resume-agents skill. `tests` covers it. `commands/watch.md` is the `/watch` command.

## What was tested

Tests run on 4 December 2026:

- Unit tests of the script: recent activity reads as working, 10 minutes of silence reads as stuck with the command it is inside, a helper waiting on its own helper is left alone, the same command three times in a row reads as a loop, finished helpers are left out.
- The script run for real in a session with two helpers running in the background: it waited, then reported both finished and said not to start another check.
- Not tested: a real stuck helper getting the message and then being stopped and replaced, and a full `/drive` run using it.
