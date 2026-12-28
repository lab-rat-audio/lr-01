# LR-01 case v1.2

Two flat plates with a printed frame between them. The boards stand on the lower frame, so key presses go into the base and the top plate needs only 8 screws: 6 for the standoffs, 2 for the screen. Finished size 84 x 170 mm, about 36 mm thick without knobs and screw heads.
The first group is being printed now and its fit is not confirmed yet. Wait with the second group: the key and knob spacing, the caps and the key surround are going to change.

![Layers](../docs/images/layers.jpg)

## 1. Print first (about 35 g)

| File | Qty | Part |
|---|---|---|
| `1-print-first/alt_iskelet.stl` | 1 | lower frame, holds the modules, circuit boards and joystick |
| `1-print-first/pil_kapagi.stl` | 1 | battery cover |

## 2. Print next

| File in `2-print-next/` | Qty | Part |
|---|---|---|
| `alt_plaka.stl` | 1 | bottom plate |
| `ust_plaka_pla.stl` | 1 | top plate for the plastic version, with a screen window |
| `tus_adasi.stl` | 1 | key surround, print this one with supports |
| `strum_adasi.stl` | 1 | strum strip |
| `direk_25mm.stl` | 6 | spacers, later replaced by brass M3 x 25 mm standoffs |
| `tus_kapagi.stl` | 7 | keycap |
| `fonksiyon_kapagi.stl` | 3 | function button cap |
| `pot_dugmesi.stl` | 4 | pot knob |
| `enkoder_dugmesi.stl` | 1 | encoder knob |

The power switch cap (`anahtar_kapagi_v3.stl`) and wedge (`anahtar_kamasi.stl`) are in `switch/`. These two are printed and tested.

Settings (PLA): 0.20 mm layers, 3 walls, 20% infill, no supports (except the key surround), outer brim on small parts. Files are already in print orientation.

## Screws

24x M3 x 10 mm: 12 for the plates, 7 for the circuit boards, 3 for the joystick, 2 for the screen (with 2 nuts).

## For the acrylic version

- 6x M3 x 25 mm female-female brass standoffs
- `3-for-acrylic/`: 6x `pul_2_5mm.stl` (between standoffs and top plate), 2x `ekran_pulu_1_7mm.stl` (behind the screen)
- 4 stick-on silicone feet, so the screw heads underneath don't scratch the table

## Not settled yet

- How the pots seat on their board
- Real acrylic thickness (3 mm assumed)
- Whether solder joints under the joystick board clear its three posts
- Hole-by-hole perfboard layout
- Two flexible wires touch the lower frame in the collision check

## Generating the files

```bash
pip install manifold3d==3.5.5 trimesh numpy matplotlib shapely ezdxf
mkdir -p /tmp/cad/out12
cd case/source
python gen12.py                 # writes STL and DXF to /tmp/cad/out12
python fit12.py gen12.py v12    # collision check
```

`gen12.py` builds on `gen04.py`, the earlier closed case. Comments are in Turkish.
