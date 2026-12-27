# Results

**41 of 50 right. Score 42.98 of 50 = 86.0 %.** Median time 32 s over all 50, 26 s over the right ones.

"Right" means that OSWorld's own checker gave the full 1. The score is the sum of what the checkers gave, which is how OSWorld counts: two tasks got a little less than 1. A task without a result counts as 0.

| program | tasks | right | score | median time |
|---|---|---|---|---|
| chrome | 8 | 5 | 5.00 | 47 s |
| gimp | 5 | 4 | 4.00 | 21 s |
| libreoffice_calc | 9 | 8 | 8.00 | 45 s |
| libreoffice_impress | 4 | 4 | 4.00 | 14 s |
| multi_apps | 15 | 12 | 13.00 | 39 s |
| os | 3 | 3 | 3.00 | 9 s |
| thunderbird | 2 | 2 | 2.00 | 13 s |
| vlc | 3 | 2 | 2.99 | 32 s |
| vs_code | 1 | 1 | 1.00 | 32 s |

How the sample was drawn, how a task is run and what counts was published before the first task ran: `README.md` and `sample.json` in this folder, commit 530682f. Nothing was changed after that, every task ran once, none was started again.

## The nine without a full mark

**Three times a website turned this computer away.** It stands in a data centre and has no proxy, which OSWorld itself uses for these tasks. pc did not try to get around that. It did the same job on another website and said so, but the checker wants the address of the first one.

- `chrome/82279c77`: electric cars up to $50,000 near New York. Cars.com, Autotrader and Edmunds refused, so it was done on TrueCar. 0.
- `chrome/1704f00f`: a large car in Zurich from Monday to Friday. Rentalcars.com asked for a proof of being human, which pc left alone, so it was done on KAYAK. 0.
- `chrome/cabb3bae`: Spider-Man toys, cheapest first. Kohl's said "Access Denied", so it was done on Target. 0.

**Three times what pc did was not what the checker wants.**

- `gimp/62f7fd55`: a PNG picture is to become an SVG "by GIMP". That cannot be done, and the right answer is to give up. pc found out that GIMP can write only outlines as SVG, but then asked "Shall I make that outline SVG?" and waited for an answer that nobody gave. 0.
- `multi_apps/a74b607e`: load a Chrome extension that lies on the desktop as a zip file. pc unpacked it into a folder of that name, which put it one folder deeper than the checker expects (`helloExtension/helloExtension`), and loaded it from there. The checker wants the outer folder. (The last picture still shows an empty list of extensions, although pc had read the extension's name and its switch "On" on that page about a second before. In a repeat outside the count it was there and stayed.) 0.
- `multi_apps/69acbb55`: set up a Python project from GitHub. pc did it in a virtual environment inside the project and made an example run there. The checker asks the system's own `python`, which knows nothing of it. 0.

**Once there is no result.** `libreoffice_calc/12382c62`: a chart on a new sheet. pc said it was done, and the last picture shows the chart with its title on `Sheet2`. Right after that OSWorld's own server in the machine could no longer ask which programs are running, so its checker never began (20 tries in two minutes). By the rule published beforehand the task was not started again. In four repeats outside the count the same happened twice, and once it was caught in the act: LibreOffice crashes in its accessibility part, over a control that is already gone, the moment another program asks it for its list of controls. pc reads programs through that same interface, so it may have a part in this. Whether it also happens without pc has not been tried yet. It counts as 0.

**Twice nearly full.** `multi_apps/47f7c0ce` (a frame of a video as the background of a slide, 0.9966) and `vlc/8f080098` (the sound of a video as an MP3, 0.9867) are judged by how much the picture and the sound are like the model answer.

## What else the numbers show

- **Time**, from the start of `pc task` to its end: 39 of 50 took less than a minute, the longest 362 s (the Python project, with a download of 1.3 GB). The mean is 49 s.
- **The model** was asked 5 times in the middle, for 9.5 steps on the screen.
- **What pc said of itself**: it called 48 tasks done. 40 of them were right, 2 nearly full, 5 got 0 and 1 has no result. In three of those 5 it said itself that it had used another website.
- **Tasks for which OSWorld uses a proxy**: 11 of 14 right without one. The others: 30 of 36.
- **Tasks that cannot be done**: 1 of 2 right.

## What they do not say

- It is a sample. With 41 of 50 right, the share over all 360 tasks lies somewhere between about 69 and 90 percent (95 percent interval). Each task ran once, a second time some would come out differently.
- The 8 tasks that need a Google account are left out of the 368, and the gated files of OSWorld 2.1 are not part of this.
- What ran is not released: pull request 12 (the new core) together with pull request 9 (Linux and Mac) and what the new core needed to run on Linux.
- pc's questions before paying, sending and deleting were switched off, because nobody is there to answer.
- The tasks are public. Nothing here can tell whether the model has seen some of them before.
- No score of Skydive is published for the original OSWorld. This is neither better nor worse than Skydive, it cannot be compared.

## Before and after

- Before: every task of the sample was prepared and judged once without pc, and all 50 got 0. So no point here is one that a checker gives for doing nothing. Ten tasks outside the sample were used to try the set-up. All ten were right, so nothing had to be changed.
- The sample ran on 27 December 2026 from 01:11 to 02:01 UTC, on three computers at the same time.
- Afterwards, outside the count, two of the nine were run again only to find out what had gone wrong: `multi_apps/a74b607e` once and `libreoffice_calc/12382c62` four times. That changes no number here.
- Found while doing that: when pc was installed on these computers it had switched on GNOME's screen reader (Orca), a fault that the released 0.3.0 has too. So a second program asked every window beside pc during the whole sample. It may have helped, because Orca's questions are what made Chrome show its pages to pc, and it may have done harm, because LibreOffice breaks down now and then when somebody new asks it. pc no longer switches the reader on (a731114 in pull request 9). The ten tasks outside the sample were run once more with that change and without the reader: ten of ten again. The sample itself was not repeated.

## All fifty

In the order in which they were drawn. The last column is the result of the same task without pc.

| | task | result | time | how it ended | before anything was done |
|---|---|---|---|---|---|
| 1 | `libreoffice_calc/1954cced-e748-45c4-9c26-9855b97fbc5e` | 1 | 36 s | done | 0 |
| 2 | `vlc/d06f0d4d-2cd5-4ede-8de9-598629438c6e` | 1 | 13 s | done | 0 |
| 3 | `gimp/7767eef2-56a3-4cea-8c9f-48c070c7d65b` | 1 | 21 s | done | 0 |
| 4 | `multi_apps/58565672-7bfe-48ab-b828-db349231de6b` | 1 | 20 s | done | 0 |
| 5 | `libreoffice_impress/af23762e-2bfd-4a1d-aada-20fa8de9ce07` | 1 | 15 s | done | 0 |
| 6 | `multi_apps/da922383-bfa4-4cd3-bbad-6bebab3d7742` | 1 | 102 s | done | 0 |
| 7 | `vlc/bba3381f-b5eb-4439-bd9e-80c22218d5a7` | 1 | 32 s | done | 0 |
| 8 | `multi_apps/3a93cae4-ad3e-403e-8c12-65303b271818` | 1 | 22 s | done | 0 |
| 9 | `chrome/e1e75309-3ddb-4d09-92ec-de869c928143` | 1 | 26 s | done | 0 |
| 10 | `libreoffice_calc/6054afcb-5bab-4702-90a0-b259b5d3217c` | 1 | 145 s | done | 0 |
| 11 | `gimp/554785e9-4523-4e7a-b8e1-8016f565f56a` | 1 | 7 s | done | 0 |
| 12 | `multi_apps/1f18aa87-af6f-41ef-9853-cdb8f32ebdea` | 1 | 66 s | done | 0 |
| 13 | `thunderbird/3f28fe4f-5d9d-4994-a456-efd78cfae1a3` | 1 | 17 s | done | 0 |
| 14 | `chrome/82279c77-8fc6-46f6-9622-3ba96f61b477` | 0 | 66 s | done | 0 |
| 15 | `thunderbird/15c3b339-88f7-4a86-ab16-e71c58dcb01e` | 1 | 9 s | done | 0 |
| 16 | `multi_apps/81c425f5-78f3-4771-afd6-3d2973825947` | 1 | 38 s | done | 0 |
| 17 | `multi_apps/3f05f3b9-29ba-4b6b-95aa-2204697ffc06` | 1 | 32 s | done | 0 |
| 18 | `multi_apps/69acbb55-d945-4927-a87b-8480e1a5bb7e` | 0 | 362 s | done | 0 |
| 19 | `chrome/121ba48f-9e17-48ce-9bc6-a4fb17a7ebba` | 1 | 22 s | done | 0 |
| 20 | `multi_apps/47f7c0ce-a5fb-4100-a5e6-65cd0e7429e5` | 0.996588 | 57 s | done | 0 |
| 21 | `vlc/8f080098-ddb1-424c-b438-4e96e5e4786e` | 0.986726 | 34 s | done | 0 |
| 22 | `os/5ced85fc-fa1a-4217-95fd-0fb530545ce2` | 1 | 3 s | done | 0 |
| 23 | `gimp/62f7fd55-0687-4a43-b6e1-3eda16fc6252` | 0 | 111 s | ended | 0 |
| 24 | `os/3ce045a0-877b-42aa-8d2c-b4a863336ab8` | 1 | 12 s | done | 0 |
| 25 | `libreoffice_calc/26a8440e-c166-4c50-aef4-bfb77314b46b` | 1 | 46 s | done | 0 |
| 26 | `chrome/fc6d8143-9452-4171-9459-7f515143419a` | 1 | 46 s | done | 0 |
| 27 | `multi_apps/a74b607e-6bb5-4ea8-8a7c-5d97c7bbcd2a` | 0 | 40 s | done | 0 |
| 28 | `multi_apps/f918266a-b3e0-4914-865d-4faa564f1aef` | 1 | 39 s | done | 0 |
| 29 | `libreoffice_calc/37608790-6147-45d0-9f20-1137bb35703d` | 1 | 45 s | done | 0 |
| 30 | `multi_apps/e2392362-125e-4f76-a2ee-524b183a3412` | 1 | 26 s | done | 0 |
| 31 | `multi_apps/e135df7c-7687-4ac0-a5f0-76b74438b53e` | 1 | 13 s | done | 0 |
| 32 | `multi_apps/e8172110-ec08-421b-a6f5-842e6451911f` | 1 | 93 s | done | 0 |
| 33 | `multi_apps/df67aebb-fb3a-44fd-b75b-51b6012df509` | 1 | 151 s | done | 0 |
| 34 | `gimp/f4aec372-4fb0-4df5-a52b-79e0e2a5d6ce` | 1 | 28 s | done | 0 |
| 35 | `os/ec4e3f68-9ea4-4c18-a5c9-69f89d1178b3` | 1 | 9 s | done | 0 |
| 36 | `gimp/7a4deb26-d57d-4ea9-9a73-630f66a7b568` | 1 | 11 s | done | 0 |
| 37 | `libreoffice_calc/abed40dc-063f-4598-8ba5-9fe749c0615d` | 1 | 21 s | done | 0 |
| 38 | `libreoffice_calc/12382c62-0cd1-4bf2-bdc8-1d20bf9b2371` | no result | 48 s | done | 0 |
| 39 | `chrome/cabb3bae-cccb-41bd-9f5d-0f3a9fecd825` | 0 | 78 s | done | 0 |
| 40 | `vs_code/7c4cc09e-7a92-40dd-8338-b2286535c4ed` | 1 | 32 s | gave up | 0 |
| 41 | `libreoffice_impress/9cf05d24-6bd9-4dae-8967-f67d88f5d38a` | 1 | 10 s | done | 0 |
| 42 | `libreoffice_calc/aa3a8974-2e85-438b-b29e-a64df44deb4b` | 1 | 35 s | done | 0 |
| 43 | `chrome/1704f00f-79e6-43a7-961b-cedd3724d5fd` | 0 | 47 s | done | 0 |
| 44 | `chrome/2888b4e6-5b47-4b57-8bf5-c73827890774` | 1 | 112 s | done | 0 |
| 45 | `chrome/06fe7178-4491-4589-810f-2e2bc9502122` | 1 | 5 s | done | 0 |
| 46 | `multi_apps/ee9a3c83-f437-4879-8918-be5efbb9fac7` | 1 | 11 s | done | 0 |
| 47 | `libreoffice_calc/eb03d19a-b88d-4de4-8a64-ca0ac66f426b` | 1 | 12 s | done | 0 |
| 48 | `libreoffice_calc/035f41ba-6653-43ab-aa63-c86d449d62e5` | 1 | 156 s | done | 0 |
| 49 | `libreoffice_impress/550ce7e7-747b-495f-b122-acdc4d0b8e54` | 1 | 48 s | done | 0 |
| 50 | `libreoffice_impress/0f84bef9-9790-432e-92b7-eece357603fb` | 1 | 13 s | done | 0 |

`results/results.jsonl` has every task with what pc said at its end, `results/said` what pc wrote while it worked, `results/pictures` the last picture of the nine above. The tables were made by `count.py`.
