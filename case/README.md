# LR-01 case, open sandwich v1.1

Two flat plates with the circuit visible between them. The boards and the screen hang straight from the top plate, so nothing blocks the view. Finished size 84 x 170 mm, about 36 mm thick without knobs and screw heads.
Not printed yet: print the first group and check the fit before printing the rest.

![Layers](../docs/images/layers.jpg)

## 1. Print first (about 30 g)

| File | Qty | Part |
|---|---|---|
| `1-print-first/alt_iskelet.stl` | 1 | lower frame, holds the modules and the joystick |
| `1-print-first/pil_kapagi.stl` | 1 | battery cover |

## 2. Print next

| File in `2-print-next/` | Qty | Part |
|---|---|---|
| `alt_plaka.stl` | 1 | bottom plate |
| `ust_plaka_pla.stl` | 1 | top plate for the plastic version, with a screen window and board posts |
| `tus_adasi.stl` | 1 | key surround, print this one with supports |
| `strum_adasi.stl` | 1 | strum strip |
| `direk_25mm.stl` | 8 | spacers, later replaced by brass M3 x 25 mm standoffs |
| `tus_kapagi.stl` | 7 | keycap |
| `fonksiyon_kapagi.stl` | 3 | function button cap |
| `pot_dugmesi.stl` | 4 | pot knob |
| `enkoder_dugmesi.stl` | 1 | encoder knob |

The power switch cap (`anahtar_kapagi_v3.stl`) and wedge (`anahtar_kamasi.stl`) are in `switch/`. These two are printed and tested.

Settings (PLA): 0.20 mm layers, 3 walls, 20% infill, no supports (except the key surround), outer brim on small parts. Files are already in print orientation.

## Screws, plastic version

- M3 x 10 mm: 16 for the plates, 3 for the joystick, 4 for the screen (with 4 nuts)
- M3 x 5 mm: 9 for the circuit boards

## For the acrylic version

- 9x M3 x 8 mm and 8x M3 x 25 mm female-female brass standoffs, 18x M3 x 5 mm screws for the boards
- `3-for-acrylic/`: 8x `pul_2_5mm.stl` (between standoffs and top plate), 4x `ekran_pulu_1_7mm.stl` (behind the screen).
  `aralayici_8mm.stl` is a plain unthreaded 8 mm spacer.

## Not settled yet

- How the pots seat on their board
- Real acrylic thickness (3 mm assumed)
- Whether solder joints under the joystick board clear its three posts
- Hole-by-hole perfboard layout
- Two flexible wires touch the lower frame in the collision check

## Generating the files

```bash
pip install manifold3d==3.5.5 trimesh numpy matplotlib shapely ezdxf
mkdir -p /tmp/cad/out11
cd case/source
python gen11.py                 # writes STL and DXF to /tmp/cad/out11
python fit11.py gen11.py v11    # collision check
```

`gen11.py` builds on `gen04.py`, the earlier closed case. Comments are in Turkish.
