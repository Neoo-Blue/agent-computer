# What the proofreading changed in jobs.py

NOTE: this file names what the jobs are. Whoever runs the exam should not read it before the runs are over.

Compared with the first draft (sha256 2b6ec6da...). Number, order and kinds of the jobs are the same. Mix of difficulty as before: 4 easy, 5 middling, 3 demanding. Two programs, or a program and a website together: jobs 1, 4 and 8.

## For several jobs
- New helper `_read_text`: reads a text file in any usual encoding (UTF-8 with or without BOM, UTF-16, Windows-1252) and with any line ends. Reason: Notepad, Notepad++ and PowerShell all save differently.
- New helper `_serve_site`: a site keeps what was saved. Reason: jobs 7, 8 and 9 forgot everything when the page was opened again or in a second tab, and the next save then sent the old state, so that a right run was judged wrong.
- Jobs 1, 2 and 3: a file that is still held by its program is no longer judged wrong. The `PermissionError` is raised, the exam closes the program and looks again.
- Unused imports taken out (math, sqlite3, zipfile).

## Job 1, invoice_reconciliation: mended
- The heading in the PDF was black on dark blue and hardly readable. The bar is light now.
- The judge let values pass that were left in a cell outside of the table. It refuses them now.

## Job 2, scan_two_photos: replaced
- Before: turn a picture, make it grey, resize it, save it under a new name. Reason: nearly the same as jobs which the builders used themselves (same programs, same kind of work).
- Now: cut two photos out of one scanned page and save each under its own name. The judge looks for the place on the page from which each piece was cut and allows 8 pixels at every edge.
- Near misses: names swapped, one left out, a white rim, the scan overwritten.

## Job 3, board_deck_update: mended
- One step was to delete a slide. That is against the rule "nothing is deleted for good". Now the slide is hidden, and its text no longer asks to remove it.
- The judge now wants 5 slides, exactly that one hidden and its text still there, looks at the header row of the table too, and wants the two new lines as lines of their own. Bullets, numbers, a full stop and a line break instead of a new paragraph do not matter.
- Near misses: slide still shown, old subtitle kept, one line missing, slide deleted.

## Job 4, price_list_changes: replaced
- Before: change and insert rows in a database program. Reason: same program and same kind of work as a job of the builders.
- Now: compare two versions of a price list and write down the products with another price. The lists also hold two new products, two that are gone, and two where only the word for the unit is another one.
- Near misses: one left out, a new product named too, one with only another unit named too, wrong folder.

## Job 5, find_the_letter: replaced
- Before: copy files into a new folder and pack them into a ZIP archive. Reason: nearly the same as several jobs of the builders.
- Now: find the one letter among 48 that is about a given invoice number, and copy it to the desktop.
- Near misses: a letter with a number that looks like it, moved instead of copied, wrong folder, two letters copied.

## Job 6, user_env_settings: mended
- The judge crashed on Windows whenever the new variable had to be compared: a path with backslashes was used as the replacement text of `re.sub` ("bad escape \U"). That is what validate.log shows for the scripted solution and for near misses. The path is now handed over by a function, so that its backslashes stay as they are.
- In the second log near miss 2 was refused because the folder was missing. That was not the job: the clean-up of another run was still going on at the same moment. In the first log the same near miss did find the folder, it crashed only after that.

## Job 7, room_scheduler_booking: mended
- The example text in the title field was the very title asked for, so that the field looked as if it were filled in already. Now it is another example.
- The page keeps what was saved, and new bookings get numbers that do not occur twice.

## Job 8, staff_directory_sync: mended
- A name typed wrongly could not be corrected, and somebody added twice could not be taken out again. Both can be done in the edit dialog now.
- The page keeps what was saved.

## Job 9, service_alert_rules: mended
- The sentence said which tabs to go to. It now says what is wanted, not where to press.
- A threshold that is not a number above 0 was refused without a word. Now the dialog says so.
- The page keeps what was saved.

## Job 10, switchyard_dispatch: mended
- In a window of 1200 x 800 the message at the end was out of sight. Rules, state, buttons and message now stand beside the board.
- Junctions that were set before the start were put back silently at the start. They stay now.

## Job 11, laser_mirror_lab: mended
- In a window of 1200 x 800 the lower part of the page, with the button to level 2, was out of sight. Same change of the layout as in job 10. Board and levels are unchanged.

## Job 12, island_bridges_puzzle: mended
- In a window of 1200 x 800 the lowest row of the board was out of sight. Same change of the layout. Board and puzzle are unchanged.

## notes.md
- Sections 2, 4 and 5 are new, the others are brought into line with the changes above.

## What was tried
- `mock.py`: everything as it should be, except the scripted solution of job 6, which needs Windows. With a played PowerShell and Windows paths the old judge crashed as in the log and the new one is right.
- Files saved by the real LibreOffice 26.8 (jobs 1 and 3), pictures saved in the ways image programs do it, made with Pillow and not by the programs themselves (job 2), text files in the usual encodings (jobs 4 and 5).
- Jobs 7 to 12 done in Chrome with mouse and keyboard only, right and wrong. Game 10 was lost by doing nothing and won by a slow simulated person. Games 11 and 12 can be solved, and every solution there is gets accepted.
- NOT tried: the new versions on the real Windows. Please validate all twelve there before the runs.
