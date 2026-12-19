# Rev C layout helpers

Read-only helpers used while re-laying the board for rev C (all parts on the front,
headers on the back). None of them writes a KiCad file; board changes go through Konnect.

- `geo.py`: loads footprints, pads and courtyards from the saved `.kicad_pcb`; what-if moves.
- `place.py`: placement table (draft, not applied yet) with courtyard, pad-clearance and
  edge checks, and a picture (`rsvg-convert` needed). Run: `python place.py [--json]`.
- `live.py`: reads footprint and pad positions from the running KiCad (kicad-python).
- `pb2_clearance_probe.py`: Blender ray-cast probe of KiCad's GLB export, used to check
  the PocketBeagle against the cap. Run:
  `blender -b -P pb2_clearance_probe.py -- <board.glb>` after
  `kicad-cli pcb export glb -D KL_LIB=<library> --user-origin 196.6x82.64mm --include-pads`.
