# Wiring Guide — Toothless Enclosure Monitor

This is the electrical reference. To build it, follow the [build guide](BUILD_GUIDE.md), which has the hub board, soldering steps and pin positions.

![Whole circuit from the back](images/wiring-overview.svg)

## Components

- Freenove ESP32-S3 CAM Board
- 3× DS18B20 Waterproof Temperature Probes (1M, 1-Wire)
- 1× Stainless Steel Float Switch (Uotyle 45mm vertical)
- 1× 4.7kΩ resistor
- Jumper wires

---

## DS18B20 Temperature Probes

All three probes share a single GPIO pin via 1-Wire daisy-chain.
Only **one** 4.7kΩ pull-up resistor is needed for all three.

### Wire Colours

| Wire   | Connect To                          |
|--------|-------------------------------------|
| Red    | 3.3V                                |
| Yellow | GPIO1 (also connect pull-up here)   |
| Black  | GND                                 |

> ⚠️ Some batches ship Red/Green/Yellow instead of Red/Yellow/Black.
> If your probes have green wire, Green = DATA (same as Yellow above).

### Pull-up Resistor

```
3.3V ──┬──[ 4.7kΩ ]──┬── GPIO1
       │              │
       │         DS18B20 Yellow (DATA)
       │         (all 3 probes connected here)
```

### Daisy-Chain

Connect all three probes in parallel on the same three lines:
- All Red wires → 3.3V rail
- All Yellow wires → GPIO1
- All Black wires → GND rail

ESPHome identifies each probe by its unique 64-bit address — they
all share the bus without conflict.

---

## Float Switch (Water Dish Level)

The float switch is a simple reed switch — just two wires, polarity
doesn't matter.

| Wire   | Connect To |
|--------|------------|
| Wire 1 | GPIO21     |
| Wire 2 | GND        |

No external resistor needed — GPIO21 is configured with the ESP32's
internal pull-up enabled in firmware.

### Logic

| Water Dish | Float | GPIO21 State | HA Sensor      |
|------------|-------|--------------|----------------|
| Has water  | UP    | LOW          | OK (off)       |
| Empty      | DOWN  | HIGH         | Problem (on)   |

### Mounting

Mount vertically at the edge/side of the water dish.
The float ball hangs inside the dish. When water level drops,
the float drops, the reed switch opens, GPIO goes HIGH → alert fires.

A 3s debounce is built into the firmware to avoid false alerts
from splashing.

---

## Board Pinout Reference

```
          Freenove ESP32-S3 CAM (not in physical pin order)
                    ┌─────────────────────┐
              3.3V ─┤ 3V3           GND   ├─ GND
                   ─┤ EN            GPIO43 ├─
        GPIO1 DATA ─┤ GPIO1         GPIO44 ├─
                   ─┤ GPIO2 (LED)   GPIO41 ├─
                   ─┤ GPIO42        GPIO40 ├─
     GPIO21 FLOAT  ─┤ GPIO21        GPIO39 ├─
                   ─┤ GPIO47        GPIO38 ├─
                   ─┤ GPIO48 (LED)  GPIO37 ├─ (PSRAM)
                     ... (camera pins GPIO4-18) ...
                    └─────────────────────┘
```

### Reserved / Do Not Use

| GPIO       | Reserved For          |
|------------|-----------------------|
| 4,5        | Camera I2C (SDA/SCL)  |
| 6,7        | Camera VSYNC/HREF     |
| 8,9,10,11  | Camera data pins      |
| 12,13      | Camera data/PCLK      |
| 15         | Camera external clock |
| 16,17,18   | Camera data pins      |
| 19,20      | USB (D-/D+)           |
| 2          | Onboard status LED    |
| 48         | Onboard RGB LED       |
| 35,36,37   | PSRAM                 |
| 38,39,40   | SD card slot          |
| 0,3,45,46  | Strapping pins        |

### Free GPIOs (available for future expansion)

`GPIO14, GPIO41, GPIO42, GPIO47`

`GPIO38, GPIO39, GPIO40` are also usable if you never use the SD card slot.

---

## Power

The ESP32-S3 CAM draws up to ~500mA during WiFi transmission + camera.
Use a **dedicated 5V USB-C wall adapter, 2A recommended (1A minimum)** — do not power from a
USB hub or shared port. Underpowering causes random reboots.

Mount the board **outside** the enclosure in the [printed case](BUILD_GUIDE.md#2-print-the-case).
Route sensor wires through a lid gap or a small hole in the enclosure wall.
Use PETG or ABS for any 3D printed mounts near the warm side.
