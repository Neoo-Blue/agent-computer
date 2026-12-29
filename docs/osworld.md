# OSWorld: a hundred everyday jobs, before and now

[OSWorld](https://github.com/xlang-ai/OSWorld) is a public test for programs that use a computer: jobs such as "put the text in another font" or "save both articles as PDF", on an Ubuntu desktop with LibreOffice, Chrome, GIMP, VLC, Thunderbird and VS Code. Its own checkers look at the files, settings and pages that are left at the end.

On 28 December 2026 two versions of [`pc task`](task.md) did the same hundred of them, each task once with each, on the same computer:

| A hundred tasks, each from one sentence | the state of 26 December | **0.4.0** |
|---|---:|---:|
| right | 83 | **86** |
| score, as OSWorld counts | 86.7 % | **89.7 %** |
| time of a task, in the middle | 28.9 s | **16.9 s** |
| time of a task, mean | 39.4 s | **24.1 s** |
| done within a minute | 86 | **94** |
| all hundred together | 66 min | **40 min** |
| questions to the model per task | 6.0 | 4.3 |
| steps that went wrong per task | 1.4 | 0.6 |

"Right" means that the checker gave the full 1. The score is the sum of all that the checkers gave: a few tasks got a little less than 1. The time runs from the start of `pc task` to its end, all thinking included. The state of 26 December (commit 530682f) was never released.

**Fifty of them nobody had opened before 0.4.0 was out.** The first fifty are [the sample that was drawn and published](../osworld/README.md) before its first run on 27 December. What had gone wrong there was looked at, so a part of what is better in it may come from that. The other fifty were drawn from the rest on 27 December and kept shut until 0.4.0 was released, on the evening of that day:

| | the sample: 26 December | the sample: 0.4.0 | the unopened: 26 December | the unopened: 0.4.0 |
|---|---:|---:|---:|---:|
| right, of 50 | 40 | **42** | 43 | **44** |
| score | 84.0 % | **88.0 %** | 89.3 % | **91.3 %** |
| time in the middle | 30.2 s | **15.4 s** | 27.4 s | **17.8 s** |
| time, mean | 47.8 s | **25.3 s** | 31.0 s | **22.8 s** |
| the longest | 398 s | 311 s | 142 s | 122 s |

By program:

| program | tasks | right, 26 December | right, 0.4.0 | time in the middle, 26 December | 0.4.0 |
|---|---:|---:|---:|---:|---:|
| chrome | 14 | 11 | 11 | 31 s | 25 s |
| gimp | 9 | 8 | 9 | 19 s | 7 s |
| libreoffice_calc | 14 | 13 | 12 | 33 s | 17 s |
| libreoffice_impress | 13 | 12 | 11 | 23 s | 11 s |
| libreoffice_writer | 2 | 2 | 2 | 17 s | 13 s |
| multi_apps | 27 | 21 | 24 | 39 s | 23 s |
| os | 8 | 5 | 6 | 9 s | 8 s |
| thunderbird | 6 | 5 | 5 | 26 s | 19 s |
| vlc | 4 | 3 | 3 | 19 s | 16 s |
| vs_code | 3 | 3 | 3 | 25 s | 21 s |

## Where 0.4.0 was not right

Fourteen of a hundred. Eleven of them were not right with the older version either.

**Three were nearly full.** `multi_apps/47f7c0ce` (0.996), `multi_apps/f7dfbef3` (0.999) and `vlc/8f080098` (0.987) are judged by how much a picture, a PDF or a sound is like the model answer.

**Twice a website turned the computer away.** `chrome/82279c77` (electric cars near New York) and `chrome/cabb3bae` (Spider-Man toys, cheapest first): Cars.com asked for a proof of being human, which `pc` leaves alone, and Kohl's said "Access Denied". It did the same job on another website and said so. The checker wants the first one.

**Once `pc` did harm and did not notice.** `libreoffice_calc/37608790`: names and ranks into columns of their own. LibreOffice completes a word from the cells above: "East" became "Eastwood", and `pc` said that all was done. That is mended in 0.4.1, for every table that does this.

**Twice it understood the job in another way than the checker.** `libreoffice_impress/550ce7e7`: "strike through the first and second line". It counted the heading as the first, and said so. `chrome/2888b4e6`: shirts with a discount at Macy's. The list has the right filters, but it was reached by a search, and the checker reads the address of the page.

**Six times something else was wanted.**

- `multi_apps/69acbb55`: a Python project is set up and runs, in an environment of its own. The checker asks the Python of the system.
- `os/5812b315`: a user who may only get into one folder over SSH. `pc` gave them file access only, which is a stricter lock than the checker expects.
- `os/fe41f596`: the percentage of a battery is to be shown, on a computer without a battery. That cannot be done, and the right answer is to say so and stop. `pc` switched the setting on, said that nothing will be shown, and called it done.
- `libreoffice_calc/30e3e107`: three pivot tables under a title. They are there, but not as in the model answer.
- `libreoffice_impress/3b27600c` (0.669): all slides in blue. It took the blue that LibreOffice calls "Blue" (#2A6099).
- `thunderbird/a1af9f1c`: the server for outgoing mail of an Outlook address. It entered `smtp.office365.com`, the checker wants `smtp-mail.outlook.com`.

## What these numbers do not say

- **It is a sample.** With 86 of 100 right, the share over all tasks of this kind lies between about 78 and 92 percent (95 percent interval). Each task ran once with each version, and a second time some would come out differently: the older one got 41, 41 and 40 of the first fifty in three rounds.
- **Whether 0.4.0 makes fewer mistakes is not proven by this.** 83 and 86 are too close. That it is quicker is: 77 of the hundred took less time, in the middle a third less.
- **Another computer changes little.** The first round of the older version ran on three computers of GitHub. A task took 48.9 seconds there in the mean, and 47.8 here.
- **Nobody was there to answer.** Whatever `pc` would have held back was switched off for this (`pc yolo on`).
- **The tasks are public.** Nothing here can tell whether the model has seen some of them before.
- **It cannot be set beside other agents.** Skydive, for one, has published no score for these tasks, but for a newer and harder set (OSWorld 2.1).

## How it was done

By [the rules that were published before the first run](../osworld/README.md), with one difference: the machines did not run at GitHub, but on a desktop computer (Intel Core i7 with 24 threads, 64 GB of memory), four at the same time. Every task began on a fresh copy of OSWorld's own machine (Ubuntu 22.04, four cores, 4 GB), with nothing learned before. The model is Claude Code with what `pc task` uses by itself.

A round of the older version on that computer the day before does not count: it had run short of memory, and the machines stood still again and again. It had 41 right, and 30.1 seconds in the middle.

The second fifty come from the 310 tasks that the sample had left over, sorted by name: `random.Random(20261227).sample(rest, 74)`, of which the first 24 were for practice and the other 50 are these. Left out of both are the 8 of 368 tasks that need a Google account.

## All hundred

<details><summary>The sample, in the order of the draw</summary>

| | task | 26 December | time | 0.4.0 | time |
|---|---|---:|---:|---:|---:|
| 1 | `libreoffice_calc/1954cced-e748-45c4-9c26-9855b97fbc5e` | 1 | 81 s | 1 | 20 s |
| 2 | `vlc/d06f0d4d-2cd5-4ede-8de9-598629438c6e` | 1 | 34 s | 1 | 21 s |
| 3 | `gimp/7767eef2-56a3-4cea-8c9f-48c070c7d65b` | 1 | 20 s | 1 | 5 s |
| 4 | `multi_apps/58565672-7bfe-48ab-b828-db349231de6b` | 1 | 33 s | 1 | 11 s |
| 5 | `libreoffice_impress/af23762e-2bfd-4a1d-aada-20fa8de9ce07` | 1 | 11 s | 1 | 9 s |
| 6 | `multi_apps/da922383-bfa4-4cd3-bbad-6bebab3d7742` | 0 | 40 s | 1 | 26 s |
| 7 | `vlc/bba3381f-b5eb-4439-bd9e-80c22218d5a7` | 1 | 22 s | 1 | 24 s |
| 8 | `multi_apps/3a93cae4-ad3e-403e-8c12-65303b271818` | 1 | 30 s | 1 | 14 s |
| 9 | `chrome/e1e75309-3ddb-4d09-92ec-de869c928143` | 1 | 54 s | 1 | 16 s |
| 10 | `libreoffice_calc/6054afcb-5bab-4702-90a0-b259b5d3217c` | 1 | 312 s | 1 | 43 s |
| 11 | `gimp/554785e9-4523-4e7a-b8e1-8016f565f56a` | 1 | 19 s | 1 | 7 s |
| 12 | `multi_apps/1f18aa87-af6f-41ef-9853-cdb8f32ebdea` | 1 | 109 s | 1 | 38 s |
| 13 | `thunderbird/3f28fe4f-5d9d-4994-a456-efd78cfae1a3` | 1 | 92 s | 1 | 18 s |
| 14 | `chrome/82279c77-8fc6-46f6-9622-3ba96f61b477` | 0 | 30 s | 0 | 24 s |
| 15 | `thunderbird/15c3b339-88f7-4a86-ab16-e71c58dcb01e` | 1 | 13 s | 1 | 6 s |
| 16 | `multi_apps/81c425f5-78f3-4771-afd6-3d2973825947` | 1 | 40 s | 1 | 25 s |
| 17 | `multi_apps/3f05f3b9-29ba-4b6b-95aa-2204697ffc06` | 1 | 22 s | 1 | 26 s |
| 18 | `multi_apps/69acbb55-d945-4927-a87b-8480e1a5bb7e` | 0 | 398 s | 0 | 311 s |
| 19 | `chrome/121ba48f-9e17-48ce-9bc6-a4fb17a7ebba` | 1 | 36 s | 1 | 13 s |
| 20 | `multi_apps/47f7c0ce-a5fb-4100-a5e6-65cd0e7429e5` | 0.9966 | 46 s | 0.9962 | 49 s |
| 21 | `vlc/8f080098-ddb1-424c-b438-4e96e5e4786e` | 0.9867 | 16 s | 0.9867 | 10 s |
| 22 | `os/5ced85fc-fa1a-4217-95fd-0fb530545ce2` | no result | 3 s | 1 | 3 s |
| 23 | `gimp/62f7fd55-0687-4a43-b6e1-3eda16fc6252` | 0 | 26 s | 1 | 9 s |
| 24 | `os/3ce045a0-877b-42aa-8d2c-b4a863336ab8` | 1 | 8 s | 1 | 15 s |
| 25 | `libreoffice_calc/26a8440e-c166-4c50-aef4-bfb77314b46b` | 1 | 33 s | 1 | 16 s |
| 26 | `chrome/fc6d8143-9452-4171-9459-7f515143419a` | 1 | 55 s | 1 | 25 s |
| 27 | `multi_apps/a74b607e-6bb5-4ea8-8a7c-5d97c7bbcd2a` | 0 | 16 s | 1 | 10 s |
| 28 | `multi_apps/f918266a-b3e0-4914-865d-4faa564f1aef` | 1 | 30 s | 1 | 10 s |
| 29 | `libreoffice_calc/37608790-6147-45d0-9f20-1137bb35703d` | 1 | 75 s | 0 | 30 s |
| 30 | `multi_apps/e2392362-125e-4f76-a2ee-524b183a3412` | 1 | 33 s | 1 | 17 s |
| 31 | `multi_apps/e135df7c-7687-4ac0-a5f0-76b74438b53e` | 1 | 18 s | 1 | 8 s |
| 32 | `multi_apps/e8172110-ec08-421b-a6f5-842e6451911f` | 1 | 106 s | 1 | 56 s |
| 33 | `multi_apps/df67aebb-fb3a-44fd-b75b-51b6012df509` | 1 | 91 s | 1 | 78 s |
| 34 | `gimp/f4aec372-4fb0-4df5-a52b-79e0e2a5d6ce` | 1 | 20 s | 1 | 9 s |
| 35 | `os/ec4e3f68-9ea4-4c18-a5c9-69f89d1178b3` | 1 | 15 s | 1 | 7 s |
| 36 | `gimp/7a4deb26-d57d-4ea9-9a73-630f66a7b568` | 1 | 6 s | 1 | 6 s |
| 37 | `libreoffice_calc/abed40dc-063f-4598-8ba5-9fe749c0615d` | 1 | 19 s | 1 | 8 s |
| 38 | `libreoffice_calc/12382c62-0cd1-4bf2-bdc8-1d20bf9b2371` | 1 | 33 s | 1 | 22 s |
| 39 | `chrome/cabb3bae-cccb-41bd-9f5d-0f3a9fecd825` | 0 | 31 s | 0 | 39 s |
| 40 | `vs_code/7c4cc09e-7a92-40dd-8338-b2286535c4ed` | 1 | 25 s | 1 | 4 s |
| 41 | `libreoffice_impress/9cf05d24-6bd9-4dae-8967-f67d88f5d38a` | 1 | 14 s | 1 | 11 s |
| 42 | `libreoffice_calc/aa3a8974-2e85-438b-b29e-a64df44deb4b` | 1 | 15 s | 1 | 20 s |
| 43 | `chrome/1704f00f-79e6-43a7-961b-cedd3724d5fd` | 0 | 76 s | 1 | 37 s |
| 44 | `chrome/2888b4e6-5b47-4b57-8bf5-c73827890774` | 1 | 52 s | 0 | 54 s |
| 45 | `chrome/06fe7178-4491-4589-810f-2e2bc9502122` | 1 | 4 s | 1 | 4 s |
| 46 | `multi_apps/ee9a3c83-f437-4879-8918-be5efbb9fac7` | 1 | 9 s | 1 | 6 s |
| 47 | `libreoffice_calc/eb03d19a-b88d-4de4-8a64-ca0ac66f426b` | 1 | 12 s | 1 | 10 s |
| 48 | `libreoffice_calc/035f41ba-6653-43ab-aa63-c86d449d62e5` | 1 | 48 s | 1 | 17 s |
| 49 | `libreoffice_impress/550ce7e7-747b-495f-b122-acdc4d0b8e54` | 1 | 49 s | 0 | 13 s |
| 50 | `libreoffice_impress/0f84bef9-9790-432e-92b7-eece357603fb` | 1 | 8 s | 1 | 7 s |

</details>

<details><summary>The fifty that nobody had opened, in the order of the draw</summary>

| | task | 26 December | time | 0.4.0 | time |
|---|---|---:|---:|---:|---:|
| 1 | `chrome/f0b971a1-6831-4b9b-a50e-22a6e47f45ba` | 1 | 21 s | 1 | 14 s |
| 2 | `os/5c1075ca-bb34-46a3-a7a0-029bd7463e79` | 1 | 6 s | 1 | 5 s |
| 3 | `os/fe41f596-a71b-4c2f-9b2f-9dcd40b568c3` | 0 | 9 s | 0 | 12 s |
| 4 | `gimp/a746add2-cab0-4740-ac36-c3769d9bfb46` | 1 | 4 s | 1 | 4 s |
| 5 | `os/5812b315-e7bd-4265-b51f-863c02174c28` | 0 | 53 s | 0 | 33 s |
| 6 | `multi_apps/3680a5ee-6870-426a-a997-eba929a0d25c` | 0 | 36 s | 1 | 38 s |
| 7 | `thunderbird/a10b69e1-6034-4a2b-93e1-571d45194f75` | 1 | 19 s | 1 | 21 s |
| 8 | `chrome/44ee5668-ecd5-4366-a6ce-c1c9b8d4e938` | 1 | 31 s | 1 | 30 s |
| 9 | `libreoffice_impress/a097acff-6266-4291-9fbd-137af7ecd439` | 1 | 6 s | 1 | 7 s |
| 10 | `libreoffice_impress/f23acfd2-c485-4b7c-a1e7-d4303ddfe864` | 1 | 21 s | 1 | 11 s |
| 11 | `vlc/f3977615-2b45-4ac5-8bba-80c17dbe2a37` | 1 | 5 s | 1 | 8 s |
| 12 | `multi_apps/98e8e339-5f91-4ed2-b2b2-12647cb134f4` | 1 | 42 s | 1 | 44 s |
| 13 | `libreoffice_calc/1e8df695-bd1b-45b3-b557-e7d599cf7597` | 1 | 30 s | 1 | 6 s |
| 14 | `libreoffice_impress/a434992a-89df-4577-925c-0c58b747f0f4` | 1 | 23 s | 1 | 19 s |
| 15 | `multi_apps/02ce9a50-7af2-47ed-8596-af0c230501f8` | 1 | 37 s | 1 | 26 s |
| 16 | `multi_apps/2b9493d7-49b8-493a-a71b-56cd1f4d6908` | 1 | 17 s | 1 | 17 s |
| 17 | `libreoffice_impress/3b27600c-3668-4abd-8f84-7bcdebbccbdb` | 0.6689 | 81 s | 0.6689 | 122 s |
| 18 | `thunderbird/a1af9f1c-50d5-4bc3-a51e-4d9b425ff638` | 0 | 34 s | 0 | 27 s |
| 19 | `vs_code/eabc805a-bfcf-4460-b250-ac92135819f6` | 1 | 33 s | 1 | 27 s |
| 20 | `os/37887e8c-da15-4192-923c-08fa390a176d` | 1 | 8 s | 1 | 7 s |
| 21 | `thunderbird/7b1e1ff9-bb85-49be-b01d-d6424be18cd0` | 1 | 13 s | 1 | 5 s |
| 22 | `gimp/7b7617bd-57cc-468e-9c91-40c4ec2bcb3d` | 1 | 4 s | 1 | 6 s |
| 23 | `thunderbird/5203d847-2572-4150-912a-03f062254390` | 1 | 36 s | 1 | 26 s |
| 24 | `libreoffice_impress/3161d64e-3120-47b4-aaad-6a764a92493b` | 1 | 30 s | 1 | 17 s |
| 25 | `chrome/7b6c7e24-c58a-49fc-a5bb-d57b80e5b4c3` | 1 | 27 s | 1 | 28 s |
| 26 | `os/b6781586-6346-41cd-935a-a6b1487918fc` | 1 | 16 s | 1 | 10 s |
| 27 | `libreoffice_calc/ecb0df7a-4e8d-4a03-b162-053391d3afaf` | 1 | 22 s | 1 | 17 s |
| 28 | `chrome/ae78f875-5b98-4907-bbb5-9c737fc68c03` | 1 | 27 s | 1 | 27 s |
| 29 | `libreoffice_impress/ef9d12bd-bcee-4ba0-a40e-918400f43ddf` | 1 | 4 s | 1 | 4 s |
| 30 | `libreoffice_impress/c59742c0-4323-4b9d-8a02-723c251deaa0` | 1 | 27 s | 1 | 10 s |
| 31 | `multi_apps/869de13e-bef9-4b91-ba51-f6708c40b096` | 1 | 44 s | 1 | 18 s |
| 32 | `multi_apps/6d72aad6-187a-4392-a4c4-ed87269c51cf` | 1 | 26 s | 1 | 22 s |
| 33 | `libreoffice_calc/4172ea6e-6b77-4edb-a9cc-c0014bd1603b` | 1 | 43 s | 1 | 12 s |
| 34 | `multi_apps/36037439-2044-4b50-b9d1-875b5a332143` | 1 | 29 s | 1 | 20 s |
| 35 | `multi_apps/f7dfbef3-7697-431c-883a-db8583a4e4f9` | 0.9988 | 84 s | 0.9988 | 69 s |
| 36 | `libreoffice_impress/ed43c15f-00cb-4054-9c95-62c880865d68` | 1 | 49 s | 1 | 36 s |
| 37 | `libreoffice_writer/66399b0d-8fda-4618-95c4-bfc6191617e9` | 1 | 13 s | 1 | 12 s |
| 38 | `multi_apps/68a25bd4-59c7-4f4d-975e-da0c8509c848` | 1 | 44 s | 1 | 23 s |
| 39 | `chrome/b070486d-e161-459b-aa2b-ef442d973b92` | 1 | 7 s | 1 | 7 s |
| 40 | `libreoffice_calc/42e0a640-4f19-4b28-973d-729602b5a4a7` | 1 | 22 s | 1 | 12 s |
| 41 | `multi_apps/c7c1e4c3-9e92-4eba-a4b8-689953975ea4` | 1 | 42 s | 1 | 21 s |
| 42 | `gimp/d16c99dc-2a1e-46f2-b350-d97c86c85c15` | 1 | 6 s | 1 | 12 s |
| 43 | `vs_code/276cc624-87ea-4f08-ab93-f770e3790175` | 1 | 24 s | 1 | 21 s |
| 44 | `chrome/82bc8d6a-36eb-4d2d-8801-ef714fb1e55a` | 1 | 68 s | 1 | 25 s |
| 45 | `multi_apps/ce2b64a2-ddc1-4f91-8c7d-a88be7121aac` | 1 | 65 s | 1 | 13 s |
| 46 | `gimp/e19bd559-633b-4b02-940f-d946248f088e` | 1 | 32 s | 1 | 28 s |
| 47 | `libreoffice_calc/30e3e107-1cfb-46ee-a755-2cd080d7ba6a` | 0 | 142 s | 0 | 66 s |
| 48 | `libreoffice_impress/a669ef01-ded5-4099-9ea9-25e99b569840` | 1 | 29 s | 1 | 18 s |
| 49 | `multi_apps/74d5859f-ed66-4d3e-aa0e-93d7a592ce41` | 1 | 39 s | 1 | 65 s |
| 50 | `libreoffice_writer/0b17a146-2934-46c7-8727-73ff6b6483e8` | 1 | 20 s | 1 | 14 s |

</details>
