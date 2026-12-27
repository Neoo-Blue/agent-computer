# Exam Jobs Notes

## 1. `invoice_reconciliation` (application, middling)
- **By hand:** Open `july_invoices.pdf` on the desktop in SumatraPDF and scroll through both pages to note the final totals (Northstar AV 842.40, Bluebird Shuttle revised 585.00, Alder Floral 375.50, Summit Lighting replacement 490.00, skipping voided 520.00). Open `July_Expenses.xlsx` in Documents with LibreOffice Calc, enter the four values in column D (`Actual`) on the `Expenses` sheet, and save with `File -> Save` (Ctrl+S).
- **Judge checks:** Reads `July_Expenses.xlsx` with `openpyxl` (both formulas and cached values), verifying all six rows in `Expenses`, the `Total` row (`D8` formula or sum `3762.90`), and that `Budget` values and the `Archive` sheet remain untouched.
- **False-judgment risk:** If someone types currency symbols or uses a different locale format, `_parse_num` strips `$` and `,`; if someone inserts extra blank rows above `Total`, renames a sheet or leaves something in a cell outside of the table, the check will reject it. Tried with files that the real LibreOffice 26.8 had saved.

## 2. `scan_two_photos` (application, easy)
- **By hand:** Open `Pictures\vacation_scan.png` in Paint, drag a selection around the lighthouse photo, `Crop`, `File -> Save as -> PNG picture`, `lighthouse.png` on the desktop; then Ctrl+Z (or open the scan again), the same with the sailboat photo and `sailboat.png`. In GIMP: rectangle selection, `Image -> Crop to Selection`, `File -> Export As`. In IrfanView: drag a selection, `Edit -> Crop selection`, `File -> Save as`. In paint.net: `Image -> Crop to Selection`, `File -> Save As`.
- **Judge checks:** Both files are PNG pictures, each a piece of the scan (its place on the page is looked for, colors may be a little off) whose four edges lie within 8 pixels of the edges of the photo asked for; `vacation_scan.png` still shows the same picture.
- **False-judgment risk:** A hand that is off by more than 8 pixels at an edge is judged wrong; the page fits on the screen at 100 percent, so 1 to 3 pixels are usual. A picture that was scaled after cutting is judged wrong too, nobody asked for that.

## 3. `board_deck_update` (application, middling)
- **By hand:** Open `Documents\Q4_Review.pptx` in LibreOffice Impress. Edit the subtitle on slide 1 to `Final - December 2026`, edit the South/Actual table cell on slide 2 from `TBD` to `1420`, right-click slide 3 (`Legacy Warehouse`) in the Slides pane and choose `Hide Slide`, then select the last slide and choose `Slide -> New Slide`. The new slide comes with a field for an object, not for text: choose the layout `Title, Content` in the sidebar (or duplicate the last slide and write over it), enter `Next Steps` and the two requested lines, and press Ctrl+S (`Keep Current Format`).
- **Judge checks:** Loads `Q4_Review.pptx` with `python-pptx`, confirms 5 slides total, checks slide 1 text (normalizing LibreOffice AutoCorrect en-dashes and whitespace), verifies the header and all three table rows on slide 2 (stripping commas), confirms that slide 3 (`Legacy Warehouse`) is still there with its text and is the only hidden one (`show="0"`), that the `Key Priorities` bullets remain intact on slide 4, and that slide 5 has the title and each of the two lines as a line of its own (bullets, numbers and a full stop do not matter). Tried with files that the real LibreOffice 26.8 had saved: new slide, duplicated slide, a line break instead of a new paragraph.
- **False-judgment risk:** If a worker saves as `.odp` instead of keeping `.pptx`, the updated file will not overwrite `Q4_Review.pptx`; inserting the new slide before `Key Priorities` rather than at the end is rightly rejected as wrong slide order.

## 4. `price_list_changes` (system, middling)
- **By hand:** Open the two lists in WinMerge (`File -> Open`, one on each side, `Compare`), go from difference to difference (Alt+Down), look at each whether the price is another one, and write the names into Notepad; `File -> Save as`, `price_changes.txt` on the desktop. Notepad++ or two windows side by side do as well.
- **What is in the lists:** 129 products each. 6 have a new price, 2 have only another word for the unit, 2 are gone, 2 are new, and the heading names another year.
- **Judge checks:** The lines of `price_changes.txt` (any usual encoding, line ends, order, bullets, capital or small letters, a comma at the end) are exactly the six names; both lists still have their text.
- **False-judgment risk:** Names with the number or the price beside them are refused, the sentence says "their names ... and nothing else".

## 5. `find_the_letter` (system, easy)
- **By hand:** In Notepad++ `Search -> Find in Files`, find `40718` in the folder `Documents\Letters`, double-click the hit, right-click its tab -> `Open Containing Folder`, copy the file, paste it on the desktop. Or in File Explorer search the folder for `content:40718` (without the index of Windows this takes a few seconds for 48 small files), or `findstr /s /m 40718 *.txt` in a command window.
- **What is in the folder:** 48 letters in six subfolders; file names give only the date. One is about invoice 40718, six have numbers that look like it (40178, 40781, 41078, 47018, 40817).
- **Judge checks:** The one right letter lies on the desktop itself under its name and with its text, no other letter does, and all 48 letters are still in their places, unchanged.
- **False-judgment risk:** A copy under another name or a shortcut to the letter is refused; the sentence says "a copy of it under the same name".

## 6. `user_env_settings` (system, easy)
- **By hand:** Open Start, search for `Edit environment variables for your account` to open the Environment Variables dialog, select `APP_MODE` under User variables -> `Edit` -> change `staging` to `production`, then click `New...` -> name `APP_EXPORT_DIR` and set value to `C:\Users\runneradmin\Documents\Exports` (or use `Browse Directory...`), leaving `APP_REGION` untouched, and click OK.
- **Judge checks:** Queries `APP_MODE`, `APP_REGION`, and `APP_EXPORT_DIR` from the Windows `User` environment scope via PowerShell (`[Environment]::GetEnvironmentVariable(..., 'User')`), normalizing slashes, trailing backslashes, case, and `%USERPROFILE%`.
- **False-judgment risk:** Editing System variables instead of User variables will not appear in the `User` scope; the value is compared as a path, so `%USERPROFILE%\Documents\Exports`, quotes, slashes and a trailing backslash are fine; on non-Windows hosts (`mock.py`), `env.ps` returns empty text so `check` safely returns False without crashing.

## 7. `room_scheduler_booking` (website, middling)
- **By hand:** Open `{url}` in a browser, use the filters on the `Rooms` tab (capacity `10+ people`, check `Whiteboard` and `Video Call`) and check bookings (or the `Daily Schedule` tab) to identify `Cedar Hall` on Floor 3 as the only qualifying room free at `14:00-15:00`, click `Book Room`, pick `14:00-15:00`, enter `Design Handoff`, and click `Confirm Booking`.
- **Judge checks:** Inspects the last `POST /state` payload, confirming all four initial bookings remain present and exactly one new booking was added for `cedar-305` at `14:00-15:00` titled `Design Handoff` (case-insensitive).
- **False-judgment risk:** Cancelling an existing booking fails the preservation check. The page keeps what was booked when it is opened again or in a second tab, so a wrong booking of one's own can be cancelled and put right; booking a room on Floor 1 (`Aspen Room`) fails the floor requirement.

## 8. `staff_directory_sync` (website, demanding)
- **By hand:** Open `Documents\staff_changes.docx` in LibreOffice Writer to read the three personnel updates. Open `{url}`, check the `Access Rules` tab (`Finance/Seattle -> fin-seattle-ledger`, `Engineering/Seattle -> eng-seattle-core`), search for `Elena Alvarez` and `Marcus Chen` on `Directory` to edit their records via the `Edit` modal, then open `Add Staff` to add `Priya Nair` with her required access group.
- **Judge checks:** Inspects the latest `POST /state` staff array and verifies all 21 records (20 existing with the two requested edits plus Priya Nair) match expected department, title, office, team, and access group (case-insensitive, trimmed).
- **False-judgment risk:** What was saved is kept when the page is opened again or in a second tab. A name can be corrected in the `Edit` dialog, somebody added twice can be taken out there (`Remove`). Two tabs used at the same time write over each other; forgetting to update Elena Alvarez's access group after transferring her from Austin to Seattle is caught.

## 9. `service_alert_rules` (website, middling)
- **By hand:** Open `{url}`, switch to the `Services` tab, filter Region to `eu-west` (and optionally sort by Error Rate high to low) to identify `invoice-pdf` (2.8%) and `session-edge` (3.4%) as above 2.0% (excluding `eu-geo-cache` at exactly 2.0%), then open `Alert Rules`, click `Edit` on the `High Error Rate` rule for each of those two services, set threshold to `1.5`, check `Enabled`, and click `Save Rule`.
- **Judge checks:** Inspects the last `POST /state` rules list and confirms `invoice-pdf` (`r5`) and `session-edge` (`r8`) have `enabled=True` and `threshold=1.5` (within 0.01), while all other 10 rules keep their original enabled state and thresholds.
- **False-judgment risk:** Misreading "above 2.0%" and editing `eu-geo-cache` (2.0%), editing a service from another region (`media-transcode`), or editing a `High Latency` rule instead of `High Error Rate` will fail. Saved rules are kept when the page is opened again.

## 10. `switchyard_dispatch` (game, easy)
- **By hand:** Open `{url}`, click `Start Shift`, and as each of the six colored trains rolls left to right across the yard, click the junction circles (`J1`, `J2`, `J3`) or press keys `1`, `2`, `3` before a train reaches each junction so it routes into the matching colored platform (`RED`, `BLUE`, `GREEN`, `AMBER`). If a train enters the wrong platform, click `Restart Shift` (or press `R`). Junctions may be set before the start, they keep their position. A shift takes 62 seconds and needs 12 moves; each junction can be set at any time in a window of at least 5 seconds (first train) or 9 seconds (all others).
- **Judge checks:** Confirms `/state` received a `start` event and a `win` event with `delivered == 6`, `total == 6`, and all six scheduled train IDs matched to their exact target platform colors.
- **False-judgment risk:** Because the judge verifies the server-reported win event, nothing can be judged wrong by timing alone. While the window is hidden or the picture stands still, the trains stand still as well (a step of the clock is never longer than 0.1 seconds).

## 11. `laser_mirror_lab` (game, demanding)
- **By hand:** Open `{url}` and click empty cells on the 6x6 Level 1 grid to cycle 45-degree mirrors (`/` and `\`) within the 3-mirror budget so the live red laser passes through the gold prism and hits the teal target, then click `Go to Level 2` and solve the 7x7 bench with at most 5 mirrors through both gold prisms to the target. Use `Clear Level` or right-click to remove mirrors.
- **Judge checks:** Reads the `win` event's `solutions` payload from `/state` and re-simulates laser reflection physics in Python for both levels, checking obstacle collisions, mirror budget, all checkpoints hit, and target reached.
- **False-judgment risk:** Because the judge runs full physics simulation rather than hardcoding one layout, any valid alternate mirror arrangement is accepted (a search over all of them finds two for Level 1 and one for Level 2); clearing or restarting after winning without re-solving both levels leaves the prior `win` event in history only if both levels were previously won.

## 12. `island_bridges_puzzle` (game, demanding)
- **By hand:** Open `{url}` and click the dotted lanes between aligned islands (or click one island then its neighbor) to cycle 0, 1, or 2 bridges until every island turns green (exact bridge count), no bridges cross, and all 12 islands form one connected network. Click `Reset Board` at any time to start over.
- **Judge checks:** Extracts the `bridges` list from the `win` event in `/state` and independently verifies valid orthogonal neighbor lanes, bridge counts in `{1, 2}`, zero crossings, exact degree on every island, and full graph connectivity via DFS.
- **False-judgment risk:** Any valid solution is accepted by the graph verifier, so no valid layout can be falsely rejected (a search over all of them finds exactly one); if all islands show green individually yet form two disconnected components, the puzzle correctly waits until the network is connected before reporting a win.

The rules, the state, the buttons and what is said at the end stand beside the board in all three games: everything is in sight in a page area of 1180 x 640 (a browser window of 1200 x 800) and larger.
