# LR-01

An open-source handheld synth by [Lab Rat Audio](https://github.com/lab-rat-audio), built around an ESP32-S3.
**LR-01** is the hardware. **CHORD** is the first firmware for it: a chord instrument with a warm, dusty sound.
Other firmware will be published here too, and anyone who builds an LR-01 can write their own. The pin map is below.

![LR-01, render of the acrylic version](docs/images/acrylic.jpg)

*This is a render. The device is still being built. The keycaps, knobs and key surround shown here are a newer design; their files will be added after a test print.*

## Status

| Part | State |
|---|---|
| Electronics | Works on a breadboard. Power chain (battery, charger, 5 V boost) soldered and tested. |
| CHORD firmware | Worked on the breadboard. The version for the soldered device (new pin map, battery gauge) compiles but has **not run on hardware yet**. |
| Case v1.2 | Designed and checked for collisions in CAD. The frame and battery cover are being printed now, **fit not confirmed yet**. |
| Laser-cut acrylic | Drawings exist, but don't cut them until the printed version has been built. |

## What's on it

- 7 chord keys, a joystick for chord colour, 4 touch pads for strumming
- 4 knobs (TONE, LIFE, ROOM, VOL), a push encoder, SEQ / HOLD / CHAR buttons
- 128x64 OLED, tilt sensor, 3.5 mm headphone out
- LiPo battery, charged over USB-C

## Main parts

ESP32-S3 N16R8 board, PCM5102A DAC, 1.3" I2C OLED (SSD1306 or SH1106), MPU6050, KY-023 joystick,
KY-040 encoder, 4x 10k pots, 10x 12x12 mm tact switches, TP4056 USB-C charger with protection,
MT3608 boost converter, SS12-type slide switch, 104050 LiPo 2500 mAh with protection.

**Set the MT3608 to 5.0 V with a multimeter before you connect the ESP32.** The one used here came set to 17 V.

## Pin map (final hardware)

| Part | GPIO |
|---|---|
| Chord keys 1-7 | 46, 13, 14, 15, 16, 17, 18 |
| Battery voltage (10k/10k divider) | 12 |
| Pots TONE, LIFE, ROOM, VOL | 3, 7, 8, 9 |
| Joystick X, Y | 10, 6 |
| DAC BCK, LCK, DIN | 41, 42, 47 |
| OLED + MPU6050 SDA, SCL | 40, 39 (breadboard: 39, 40) |
| Encoder A, B | 21, 38 |
| SEQ, HOLD, CHAR (resistor ladder) | 11 |
| Encoder push | 0 |
| Strum pads 1-4 | 1, 2, 4, 5 |

Leave GPIO 19 and 20 alone, they belong to USB.

`firmware/chord` uses this map by default. On a breadboard, set `LR01_SOLDERED` to `0` at the top of `chord.ino`:
key 1 moves to GPIO 12 and the battery gauge is switched off.

## Folders

- `firmware/chord/`: Arduino sketch, written for the Espressif `esp32` core 4.0.0. Board settings are in the breadboard guide. With USB Mode set to "USB-OTG (TinyUSB)" the LR-01 also shows up on the computer as a stereo audio input (44.1 kHz, 16 bit).
- `case/`: printable parts, laser drawings and the Python that generates them. Start with [case/README.md](case/README.md).
- `docs/breadboard-guide.tr.md`: step-by-step breadboard build, in Turkish.

## Licence

Copyright (C) 2026 Ege Canpolat (Lab Rat Audio).

- `firmware/`: GNU Affero General Public License v3, see [firmware/LICENSE](firmware/LICENSE)
- Everything else (case, wiring, docs): CERN Open Hardware Licence v2, Strongly Reciprocal (CERN-OHL-S-2.0), see [case/LICENSE](case/LICENSE)

Both ask the same thing: if you share something built from this, share your version openly too.
