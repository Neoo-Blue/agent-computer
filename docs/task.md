# A whole job: `pc task`

```
pc task "Write a list with milk, bread and eggs in Notepad and save it as C:\Users\me\list.txt"
```

`pc` takes the whole job. It looks, thinks and acts by itself until the job is done, says each step when it is done, and at the end how quick it was. The agent that calls it needs one command and no guide.

> **A first sample.** The way it was done before (an agent that calls `pc` step by step) is untouched and stays the usual one until this has won against it.

## How it works

Two halves work at the same time.

| | the slow half | the quick half |
|---|---|---|
| what it is | a language model | code on this computer |
| what it does | plans, and puts right what went wrong | presses, types, looks, waits, repeats what got lost, deals with what comes up |
| how long it needs | a second or more for each answer | thousandths to tenths of a second |

1. **The model writes while the hands work.** It answers with orders, one on a line, as far ahead as it can foresee. Each line is carried out the moment it is written. A program that the job calls by its name is opened before the model has said a word.
2. **Every step says what must be seen after it.** `click "Save" => no window "Save as", file "C:\list.txt"`. That is looked for at once: a window, words, what a field holds, a box that is ticked, a file.
3. **Only the step that went wrong is put right.** The model hears which one it was and what is there instead. It writes what is missing and then `go on`: the steps behind it are done as they were written.
4. **What gets in the way is dealt with on the spot**, by rules that hold for every program: windows that nag are put off with "later"; a program that pushes itself in front goes behind again; what lies out of sight is brought into sight; a letter that a busy program has swallowed is typed again. A shortcut or a turn of the wheel of which nothing came is done once more, a click or a whole text never: a server that answers after two seconds shows nothing in the first one.
5. **When the screen becomes another one while the model thinks**, it is told at once and thinks anew.
6. **The work goes on in one window.** What is typed never goes into another one that happens to lie in front, nor to where the cursor is after you have used the mouse yourself.
7. **What moves by itself** (a game, a machine to watch) is too quick for single orders. There the model writes a small program that runs on every picture, 20 to 60 times a second, and makes it better while it runs. It knows colours, places, speeds and keys, and nothing else: no files, no network, no other code.
8. **What was learned is what happened**: in this window, this step, that came of it. The next time the model gets to read it before it begins, also what did *not* work, and every step is checked again.

No program, no website and no kind of game stands in this code by name. [A test](../test/test_names.py) looks for that.

| File | What is in it |
|---|---|
| [pc_task.py](../pc_task.py) | the loop: orders, checks, repairs, the talk with the model, the stopwatch |
| [pc_orders.py](../pc_orders.py) | the small language of the orders, and how it is told to the model |
| [pc_think.py](../pc_think.py) | the model |
| [pc_react.py](../pc_react.py) | the small programs for what moves by itself |
| [pc_ways.py](../pc_ways.py) | what is remembered |
| [pc_world.py](../pc_world.py) | the real screen: eyes, hands and camera of `pc` |
| [pc_asks.py](../pc_asks.py) | what you are asked before it is done |

## What asks you

Paying, buying, deleting, sending and publishing, by the [rules](../README.md#safety) that `pc` has had all along. New here:

- whatever grants a right or installs something ("Allow", "Install", "Run anyway"), also a bare "Yes" below such a question
- a program or a script that is not installed here and that the job does not name
- a command in a terminal that deletes, sends or installs something. Other commands are given without a question, as before

It counts what is pressed, whichever way: by its name, by a place in the picture, with the return key beside a button that sends, with alt and a letter. The small programs for games press nothing of the kind, they end there. What you have said no to, or not answered, is not done; it is not asked again, and the job ends with what is ready.

Move the mouse and it stops until you have let go. Esc in your agent, or ctrl+c, ends it.

## What it costs

It thinks with the Claude Code that is installed here, unchanged, with your own sign-in. That counts towards your plan like any other use of it. Keys that are billed by use are kept away from it, and if it ever says that it is billed all the same, `pc` stops before the first step and says so.

## How quick it is

`pc` measures itself, at every job:

- **the first movement**: from the request until something is opened, pressed or typed
- **between two movements**: the pause in the middle of all
- **the longest standstill**: the longest time in which nothing was done, thinking and waiting included

Every job leaves a file with all its steps and times in `~/.pc/tasks`. It stays on this computer. A password is not in it.

@@TABLE@@

## Try it, or compare it

Nothing has to be installed for that. In this folder, with the Python that `pc` has brought along:

```
~\.pc\py\Scripts\python.exe test\task_run.py "sentence"            the new way
~\.pc\py\Scripts\python.exe test\task_run.py "sentence" --old      a fresh agent with the installed pc, as before
~\.pc\py\Scripts\python.exe test\task_run.py --forget              the new way forgets what it has learned
```

The last line is the same for both: seconds, and what a [watch](../test/task_watch.py) saw that looks at the screen from the outside. The new way keeps what it learns in a home of its own, `~/.pc-new`.

## What it cannot do yet

- Only Windows has been tried. Mac and Linux have the same eyes and hands, but no job has run there.
- Games that need more than colours, places and speeds: a view in three dimensions, long planning.
- It needs Claude Code on the computer, signed in.
