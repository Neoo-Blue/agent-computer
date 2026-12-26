# The old way and the new core, compared by jobs that neither builder has seen

This page and the seal below were published before the first run that counts. The results stand in `results.md` once all runs are over.

## What is compared

| | |
|---|---|
| **old** | the released pc 0.3.0, put in place by its own installer, used by a fresh agent (Claude Code) that has its guide |
| **new** | `pc task` of [pull request 12](https://github.com/Neoo-Blue/agent-computer/pull/12) at the commit `e1b26ff7e64d4b6e16b473d15c9ad159f3e2a11f`, unchanged |

Both are started by the program that came with the pull request for this purpose, `test/task_run.py`, with the same sentence, the same model and the same effort.

## The jobs

- Twelve: three in large programs, three with Windows itself and small tools, three on websites, three games. The websites and the games were written for this and exist nowhere else.
- Written by a language model of another maker than the one both ways think with. It was given `BRIEF.md` and nothing else: not this repository, not its tests. It knew that two programs are to be compared, not which.
- Then proofread by a fresh agent with no part in either way, of the same family of models as the one both ways think with. It mended nine of them (a sentence that told where to press, a judge that was too lax, things that did not fit into a smaller window), won the three games once in a real browser with mouse and keyboard, and **wrote jobs 2, 4 and 5 anew**, because the first versions came too close to jobs the builders use themselves.
- Whoever runs the exam has not read them, and does not until the last run is over. What is seen before that is numbers: job 7, right or wrong, seconds.
- They are sealed: the SHA-256 of the file stands in `SEAL.txt`. The file itself is published with the results.
- Every checker was tried on this same machine first: untouched it has to say wrong, after a script that does the job properly right, and after two to four likely mistakes wrong again.

## The runs

- 12 jobs, 5 rounds, both ways: 120 runs. In each round the order of the jobs is drawn anew with the seed 20261226, and both ways do the same job right after one another. Which one goes first alternates.
- **Right** is what the checker finds afterwards: the file, the setting, what the page has reported. What either way says of itself counts for nothing.
- The limit is 300 seconds for both. Over it is wrong, whatever is there.
- Time is what `test/task_run.py` measures: from the start of the command to its end. Both have been woken in the background before, as they would be on a computer in use.
- Before every run all programs are closed, the folders of the user are emptied, the settings of the programs are put back to how they were after their installation, and recycle bin and clipboard are emptied.
- Both begin without any memory, and both keep what they learn over the five rounds. The first round is therefore told apart as well.
- A run is repeated only when the line to the model broke during it, whichever way it was. Every run, also such a one, stands in `results.jsonl`.
- All runs are reported.

## The computer

A clean Windows Server 2025 of GitHub, 1920 x 1080, four cores, no graphics card, with the free programs named in `BRIEF.md`. That differs from a computer somebody works at: it is slower to draw, and nothing of a person is on it.

Nobody is signed in on it. The model is asked over a line to a computer where somebody is: `claude` on the machine is a stand-in (`standin.py`) that hands on the question and gives back the answer. That costs both ways about a tenth of a second for each question. For the old way the agent itself runs at the other end, and each of its commands is carried out on the Windows machine.

In favour of the old way: it reads the guide as it stands on the machine at that moment, with what the released pc has written into it from earlier runs, and it is told in advance that only commands beginning with `pc` are allowed and that its file tools do not reach that computer. Without this it lost time and jobs in trials with things that have nothing to do with pc.
