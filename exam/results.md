# Results

| | right | median time, all runs | median time, right runs | over 300 s |
|---|---|---|---|---|
| **old** | **60 of 60** | **30.6 s** | 30.6 s | 0 |
| **new** | **55 of 60** | **16.2 s** | 15.3 s | 0 |

The jobs are in `jobs.py`, how each is done by hand in `notes.md`, what the proofreading changed in `changes.md`. `results/results.jsonl` has every run, `results/said` what each way said in it, `results/pictures` the screen at the end of the runs that went wrong. The tables were made by `count.py`.

## What went wrong

The new way lost one job, **job 7, in all five rounds and always at the same place**. The job is to find a meeting room that fits, on a website, and to book it. Every time it found the one right room and filled in the form correctly within 6 to 10 seconds. Then it asked the person whether it may press "Confirm Booking". Nobody is there in a test. It waited 100 seconds for an answer, did not press, and said truthfully that the room was not booked yet and what was missing. The pictures show the form filled in and that one button left.

It asks because the new core has "confirm booking" on its own list of what needs a yes (`ALSO` in `pc_asks.py`). The released version does not have it on its list and pressed the button in all five rounds. So this is a rule and not a failure to find the way, but by the rule published beforehand it counts as wrong: the room was not booked.

The new way asked a person in no other run. Leaving out job 7, both ways have 55 of 55, with 31.0 s in the middle for the old one and 15.3 s for the new one.

## What else the numbers show

- **The new way is faster from the second time on, not the first.** In round 1, when neither had any memory, the median was 24.5 s the old way and 28.5 s the new way (of the 11 jobs that both got right in that round, the new way was the faster one in 8). In rounds 2 to 5 it was 31.5 s and 14.6 s. The jobs are the same in every round, so whoever remembers what was done can do it again: job 11, a puzzle, took the new way 14.6 s the first time and about 6 s in every later round. The old way keeps notes as well, but did not get faster by them.
- **Where the old way is faster**: jobs 2, 4 and 6, by about 2 to 3 seconds in the middle, all of them short.
- **Standing still**: the longest stretch of a run in which nothing moved on the screen was 11.0 s the old way and 3.0 s the new way, in the middle of all runs, as `test/task_run.py` measures it.
- **What they said of themselves** agreed with the judge in all 120 runs. Neither called a job done that was not.

## By round, kind and job

| round | old, right | old, median | new, right | new, median |
|---|---|---|---|---|
| 1 | 12 of 12 | 24.5 s | 11 of 12 | 28.5 s |
| 2 | 12 of 12 | 24.5 s | 11 of 12 | 14.4 s |
| 3 | 12 of 12 | 31.4 s | 11 of 12 | 14.9 s |
| 4 | 12 of 12 | 41.5 s | 11 of 12 | 15.9 s |
| 5 | 12 of 12 | 30.9 s | 11 of 12 | 14.4 s |

| kind | old, right | old, median | new, right | new, median |
|---|---|---|---|---|
| application | 15 of 15 | 34.3 s | 15 of 15 | 16.5 s |
| system | 15 of 15 | 11.7 s | 15 of 15 | 13.8 s |
| website | 15 of 15 | 32.6 s | 10 of 15 | 27.6 s |
| game | 15 of 15 | 41.1 s | 15 of 15 | 14.6 s |

| job | old, right | old, median | new, right | new, median |
|---|---|---|---|---|
| 1 | 5 of 5 | 53.3 s | 5 of 5 | 15.3 s |
| 2 | 5 of 5 | 11.2 s | 5 of 5 | 14.3 s |
| 3 | 5 of 5 | 34.3 s | 5 of 5 | 30.2 s |
| 4 | 5 of 5 | 14.6 s | 5 of 5 | 16.5 s |
| 5 | 5 of 5 | 11.5 s | 5 of 5 | 6.6 s |
| 6 | 5 of 5 | 11.1 s | 5 of 5 | 13.8 s |
| 7 | 5 of 5 | 26.8 s | 0 of 5 | 109.6 s |
| 8 | 5 of 5 | 49.5 s | 5 of 5 | 27.6 s |
| 9 | 5 of 5 | 31.7 s | 5 of 5 | 12.1 s |
| 10 | 5 of 5 | 100.6 s | 5 of 5 | 75.2 s |
| 11 | 5 of 5 | 32.8 s | 5 of 5 | 5.8 s |
| 12 | 5 of 5 | 30.2 s | 5 of 5 | 14.3 s |

The same job in the same round: both right 55, only old right 5, only new right 0, both wrong 0. Where both were right, the new one was the faster one 41 times.
Runs that do not count: 0.

## How it went

- 120 runs from 23:32 UTC on 2026-12-26 to 00:53 UTC on 2026-12-27. None was repeated, the line to the model never broke, no run went over the 300 seconds.
- The exam stopped once by itself, between run 12 and run 13, because a document was still held by the background of the released version. What was changed for that stands in `SEAL.txt`. No run was lost by it.
- Whoever ran the exam saw two things of the jobs before the last run was over: the name of a document, in the error message of that stop, and the beginning of the sentence of job 11, in a list of running programs. Neither way was changed while the exam ran.
