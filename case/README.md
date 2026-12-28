# LR-01 case, open sandwich v1.0

Two flat plates with the circuit visible between them. Finished size 84 x 170 mm, about 36 mm thick without knobs and screw heads.
Not printed yet: print the first group and check the fit before printing the rest.

![Layers](../docs/images/layers.jpg)

## 1. Print first (about 30 g)

| File | Qty | Part |
|---|---|---|
| `1-print-first/alt_iskelet.stl` | 1 | lower frame, holds the modules |
| `1-print-first/pil_kapagi.stl` | 1 | battery cover |

## 2. Print next (about 140 g)

| File in `2-print-next/` | Qty | Part |
|---|---|---|
| `alt_plaka.stl` | 1 | bottom plate |
| `ust_plaka_pla.stl` | 1 | top plate with a screen window (for opaque plastic) |
| `ust_iskelet.stl` | 1 | upper frame |
| `tus_adasi.stl` | 1 | key surround |
| `strum_adasi.stl` | 1 | strum strip |
| `direk_25mm.stl` | 8 | spacers, later replaced by brass M3 x 25 mm standoffs |
| `tus_kapagi.stl` | 7 | keycap |
| `fonksiyon_kapagi.stl` | 3 | function button cap |
| `pot_dugmesi.stl` | 4 | pot knob |
| `enkoder_dugmesi.stl` | 1 | encoder knob |

The power switch cap (`anahtar_kapagi_v3.stl`) and wedge (`anahtar_kamasi.stl`) are in `switch/`. These two are printed and tested.

Settings (PLA): 0.20 mm layers, 3 walls, 20% infill, no supports, outer brim on small parts. Files are already in print orientation.

## Screws

- M3 x 10 mm: 16 for the plates, 4 for the joystick
- M3 x 5 mm: 9 for the circuit boards

## Not settled yet

- How the pots seat on their board
- Real acrylic thickness (3 mm assumed)
- Hole-by-hole perfboard layout
- Two flexible wires touch the lower frame in the collision check

## Generating the files

```bash
pip install manifold3d==3.5.5 trimesh numpy matplotlib shapely ezdxf
mkdir -p /tmp/cad/out10
cd case/source
python gen10.py                 # writes STL and DXF to /tmp/cad/out10
python fit10.py gen10.py v10    # collision check
```

`gen10.py` builds on `gen04.py`, the earlier closed case. Comments are in Turkish.
