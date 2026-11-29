## Orbital v1.5.0

Ten new missions, a level grid, editor undo, more ways to spend orbytes, and a backup button for your save.

### What's new in 1.5.0

- **10 new missions (51-60).** Missions 51-55 introduce **pulsing planets**, whose gravity blinks on and off on a timer - fly while it is dark. Missions 56-60 introduce **numbered cores**, which must be collected in order 1, 2, 3. Both blocks mix in the earlier mechanics: moving pads and docks, wormholes, repulsors, shaped planets, and fuel. The campaign is now 60 missions, 180 stars, 177 cores.
- **Level select grid.** The new **Levels** button opens a grid of every mission with its stars, so you can jump straight to any unlocked mission instead of paging through them.
- **Editor undo/redo.** **Ctrl+Z** undoes the last editor change, **Ctrl+Y** (or Ctrl+Shift+Z) redoes it.
- **More orbytes sinks.** The Rewards dialog has two new color shops: **trail colors** (50 orbytes each) and **particle colors** (25 orbytes each), in the same 8 colors as the probe.
- **Stats page.** The new **Stats** button shows your lifetime totals: flights, wins, crashes, cores, burns, and orbytes earned and spent.
- **Save backup button.** **Backup save** copies your save into a `backups` folder next to the game, timestamped, so you can roll back if anything goes wrong.
- **Moving cores and fuel.** Cores and fuel canisters can now orbit a point or patrol a short route, in the editor and in Random levels.
- **Moving barriers in the editor.** The Orbit and Path tools now work on barriers too, so a wall can slide along while you fly. Moving barriers are editor-only - no default mission uses one.
- **Custom time limits.** The editor has a **Time** field, like Par and Burns, that sets a per-level flight limit (10-60 seconds, default 25).
- **Orbit/path speed boxes.** The editor now shows **Orbit spd** and **Path spd** boxes for whatever is selected - pad, dock, planet, barrier, core, or fuel - so speeds are visible and editable instead of hidden behind the mouse wheel.
- **Introduction missions.** Missions 36-45, 53, and 57 are marked **Introduction** — they pay half orbytes (3-star wins pay 3, 4, or 6 instead of 7, 9, or 12). They are the straight-shot missions, kept easy on purpose.
- **Level orbytes.** Building your own levels now costs orbytes: creating a new custom level costs **200 orbytes**, deleting one refunds **100 orbytes**, and importing a shared level code or file costs **200 orbytes**. Editing a saved level in place is free. Creating asks "Create '<name>' for 200 orbytes?" first, deleting asks and tells you "You get 100 orbytes back", and importing asks "Import '<name>' for 200 orbytes?" — the buttons show the amounts too: **Save (-200 orbytes)**, **Delete level (+100 orbytes)**.
- **Modal dialogs.** Levels, Stats, My levels, Rewards, Share, Paste, and the other pop-up windows are now modal — they stay on top and take all input until you close them, so you can't play the main window behind one by accident.
- **Orbytes payout.** Wins pay by mission block: M1-10 pay **2 orbytes**, M11-20 pay **3**, M21-30 pay **5**, M31-40 pay **7**, M41-50 pay **9**, and M51-60 pay **12** on a 3-star win (2 stars pay half, 1 star a quarter). Introduction missions (36-45, 53, 57) pay half. A full 3-star playthrough of all 60 missions now pays 323 orbytes in total.

### Download

- **OrbitalSetup-1.5.0.exe** (22.0 MB) - recommended. The installer lets you choose where the game installs and adds shortcuts. No admin needed.
- **Orbital.exe** (11.3 MB) - portable version, no install. Just run it.

Windows may show a SmartScreen warning because the files are not code-signed. Choose "More info" and then "Run anyway".

### Good to know

- Upgrading from v1.4.1: run the new setup and install into the same folder as before, or put the new Orbital.exe in the same folder as the old one. Your stars, cores and unlocks carry over automatically. Do not uninstall the old version first - the uninstaller deletes the save file along with the game folder.
- Your progress is saved in `orbital_save.json` next to the game file, so keep the two together if you move the portable version. The new Backup save button keeps timestamped copies in a `backups` folder next to it.
- Windows only. The Python source is in this repo if you want to run it yourself with `python orbital.py` (no dependencies, standard library only).
