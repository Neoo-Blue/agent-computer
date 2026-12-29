# A random sample of the original OSWorld, through `pc task`

The first part was written and published before anything was run. The second part was added after the set-up had been tried with tasks that are not in the sample, and before the first task of the sample ran.

## The sample

- The tasks: the original public ones, `evaluation_examples/test_all.json` of [xlang-ai/OSWorld](https://github.com/xlang-ai/OSWorld) at the commit named in `sample.json`: 368. Not the gated files of OSWorld 2.1.
- Left out: the 8 tasks that sign in to a Google account and work in Google Drive. They are named in `sample.json`. The other 360 are the same as OSWorld's own list `test_nogdrive.json`.
- The sample: 50 of these 360, drawn by `draw.py` with the seed 20261226 (`random.Random(seed).sample` of the sorted names). The order in `sample.json` is the order of the draw.
- Every task of the sample is reported, failures included. None is taken out afterwards or drawn anew.
- Judged by OSWorld's own checkers (`env.evaluate()`), on OSWorld's own machine image.
- To get the set-up to work, only tasks that are not in the sample are used.

## How a task is run

- **The machine**: OSWorld's own image of Ubuntu 22.04, started by OSWorld's own Docker provider, four cores and 4 GB of memory as it says there, on a Linux computer of GitHub. `bake.py` installs pc in it beforehand with its own `install.sh`, as its user would. Every task begins on a fresh copy of that machine, prepared by OSWorld (`env.reset`), then waits 60 seconds as OSWorld's own runner does.
- **What is tried**: `pc task` as it stands in this branch. It is not released: pull request 12 (the new core, made on Windows) together with pull request 9 (Linux and Mac) and what the new core needed to run on Linux. It has no memory: whatever it learns in one task is gone in the next one.
- **What it is told**: the sentence of the task, word for word, and behind it the one sentence about the computer's password that OSWorld tells its own agents. Nothing else, and nothing about OSWorld.
- **The model**: Claude Code with the model and the effort that `pc task` uses by itself. Nobody is signed in on that machine: `claude` is a stand-in there (`standin.py`) that hands the question on to a computer where somebody is, over a line that costs about a tenth of a second each time.
- **What is not ordered**: pc tells the model before it pays, sends or deletes what the job does not speak of. That is switched off here (`pc yolo on`).
- **Time**: the limit of `pc task` itself, 900 seconds. OSWorld has none, it counts steps.
- **The end**: pc says that it is done: OSWorld is told `DONE`. The model gives up because the job cannot be done: `FAIL`, which is the right answer to OSWorld's tasks that cannot be done, and counts as wrong in all others. The time is over or pc ended for another reason: neither, and what is there is judged. Then pc is stopped, 20 seconds go by as in OSWorld's own runner, and `env.evaluate()` gives the result.
- **One question before the job** (added on 27 December 2026, after the results of 530682f): OSWorld's own server in the machine is asked once what stands in the terminal (`/terminal`), the question with which its checker begins later. OSWorld's own runner looks at the machine at the same moment (`_get_obs`), and by default it asks all programs for their accessibility tree then. Without it a few finished jobs got no score: LibreOffice 7.3 of Ubuntu 22.04 crashed at the first question of a program that had never asked it before, when one of its dialogs had been used meanwhile. Its accessibility library (at-spi2-atk 2.38) keeps an entry for a control that is gone, and falls over it. The same job with the same orders, repeated: 5 of 10 times without a score before, 0 of 12 with the question.
- **Once**: each task runs one time. It is started again only when the machine or OSWorld's preparation fails before pc has begun, three times at most.
- **Beforehand**: every task of the sample was prepared and judged once on that machine without pc (`run.py untouched`), to see that preparation and checker work there, and which tasks a checker calls right although nobody has done anything. That result stands beside the real one. Nothing in pc was changed because of it.
- **The internet**: as GitHub's computer has it. OSWorld would send some tasks through a paid proxy, because websites turn away computers in data centres. There is none here, those tasks run without it.

No score of Skydive is published for the original OSWorld, so this says nothing about being better or worse than Skydive.

## Results

- **530682f**, the state for which these rules were written: 41 of 50 right, 32 seconds a task in the middle. [Every task, with what `pc` said at its end](https://github.com/Neoo-Blue/agent-computer/blob/osworld-results/osworld/results.md).
- **0.4.0**, beside the older state on another computer, and with fifty further tasks that nobody had opened before: 86 of 100 right, 17 seconds a task in the middle. [The page about it](../docs/osworld.md).
