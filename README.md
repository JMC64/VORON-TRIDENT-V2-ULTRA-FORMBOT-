# VORON Trident R2 Ultra (Formbot): offline interactive manual with Formbot's notes

 This is a fork of [https://github.com/mairisskuja/voron-trident-r2-interactive-manual]
 
Linux bash script that downloads the interactive manual for assembling a VORON Trident R2 (and the Stealthburner manual), makes it work offline, and adds Formbot's Trident R2 Ultra build notes on the steps they apply to. Hope this helps others. Feedback / improvements welcome.

Builds the [Voron Trident R2](https://github.com/mairisskuja/voron-trident-r2-interactive-manual) and [Stealthburner R2](https://github.com/mairisskuja/voron-stealthburner-r2-interactive-manual) interactive manuals by Mairis Skuja for **offline** use, and shows the **Formbot Trident R2 Ultra build notes** ([FORMBOT/Voron-Trident](https://github.com/FORMBOT/Voron-Trident/tree/main/Build%20Notes)) on the steps they apply to.

- Each build pulls the latest version of the two manuals and of Formbot's notes.
- Trident notes are placed automatically from their page numbers (Formbot and the interactive manual both use the Trident manual version 2026-06-24; the build warns if that changes).
- Formbot's Stealthburner page numbers come from an older Stealthburner manual edition, so those notes (and the SB2209, Cartographer, LED, camera and Nevermore notes) are placed by content, in `build_notes.py`.
- Notes are available in English (Formbot's text) and in French. A French translation is flagged when Formbot changes the original note.

## Use

Needs `git`, `node`/`npm` and `python3`.

```bash
git clone https://github.com/JMC64/VORON-TRIDENT-V2-ULTRA-FORMBOT-.git
bash VORON-TRIDENT-V2-ULTRA-FORMBOT-/build.sh             # English notes
bash VORON-TRIDENT-V2-ULTRA-FORMBOT-/build.sh --lang fr   # French notes
```

Then open http://localhost:8766/ (Trident) and http://localhost:8766/stealthburner/ (Stealthburner). The **Formbot** button in the top bar lists every note; steps with a note have an orange dot in the bottom bar.

Options: `--hotend dragon` opens the Stealthburner manual with that hotend preselected, `--port 8767`, `--no-serve` (build only). The site is built in `~/voron-trident-manual/offline-<lang>`; keep this repository outside that folder.

## Files

- `build.sh`: clone/update, offline libraries, overlay injection, local server.
- `build_notes.py`: parses Formbot's `Build Notes/README.md` and places each note on the manual steps.
- `overlay.js`, `overlay.css`: the notes box, the step dots and the Formbot panel.
- `i18n_fr.json`, `i18n_en.json`: French translation, labels and extra remarks.
- `trident-formbot-offline.sh`: the earlier single script name, now a shortcut to `build.sh`.
- `make_i18n.py`: regenerates the two i18n files (edit the French text there: `python3 make_i18n.py "<Formbot Build Notes/README.md>" .`).

## Credits and licence

Interactive manuals: Mairis Skuja / Iconic FAB (unofficial, based on the official VORON manuals). Build notes: Formbot, [FORMBOT/Voron-Trident](https://github.com/FORMBOT/Voron-Trident) (GPL-3.0). The manuals and Formbot's English notes are not copied here: they are downloaded at build time. `i18n_fr.json` holds a French translation of Formbot's notes. This repository is released under GPL-3.0, like Formbot's.

---

## En français

Construit les manuels interactifs Trident R2 et Stealthburner R2 pour une utilisation **hors-ligne**, avec les **notes de montage Formbot Trident R2 Ultra** affichées sur les étapes concernées. `bash build.sh --lang fr` (notes en français) ou `bash build.sh` (anglais), puis http://localhost:8766/. Le bouton **Formbot** en haut liste toutes les notes ; un point orange marque les étapes qui en ont une.
