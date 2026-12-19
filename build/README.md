# Build outputs, one folder per revision

| Folder | Board | State |
|---|---|---|
| [rev.B/](rev.B/README.md) | DP83867IRPAPR (HTQFP-64), jack on the bottom | ordered from JLCPCB at commit `bfe32f5`, built. Gerbers, JLC BOM and CPL are the ordered files, unchanged |
| [rev.C/](rev.C/README.md) | DP83867CRRGZR (VQFN-48), HanRun jack on the front, headers on the back | ready for review, not ordered |
| [rev.D/](rev.D/README.md) | RTL8211F (QFN-40), longer board, all parts on the PocketBeagle side | prototype files, not ordered |

Each folder has the same layout: `fabrication/` (Gerber zip to upload, IPC-D-356), `assembly/` (JLC BOM, CPL, full BOM, assembly
drawing) and `docs/` (schematic PDF, 3D STEP, DRC report).

`python tools/make_build.py` writes the folder of the revision on the current branch (`REV` in the script), here `rev.D`.
Older folders are kept as they were built. Don't edit the files by hand.
