# A random sample of the original OSWorld, through `pc task`

Written before anything was run.

- The tasks: the original public ones, `evaluation_examples/test_all.json` of [xlang-ai/OSWorld](https://github.com/xlang-ai/OSWorld) at the commit named in `sample.json`: 368. Not the gated files of OSWorld 2.1.
- Left out: the 8 tasks that sign in to a Google account and work in Google Drive. They are named in `sample.json`. The other 360 are the same as OSWorld's own list `test_nogdrive.json`.
- The sample: 50 of these 360, drawn by `draw.py` with the seed 20261226 (`random.Random(seed).sample` of the sorted names). The order in `sample.json` is the order of the draw.
- Every task of the sample is reported, failures included. None is taken out afterwards or drawn anew.
- Judged by OSWorld's own checkers (`env.evaluate()`), on OSWorld's own machine image.
- To get the set-up to work, only tasks that are not in the sample are used.
