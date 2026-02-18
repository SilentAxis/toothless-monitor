# 🐉 Toothless Enclosure Monitor

A fully automated bearded dragon enclosure monitoring and control system built with [ESPHome](https://esphome.io/) and [Home Assistant](https://www.home-assistant.io/).

![Bearded Dragon](https://img.shields.io/badge/pet-bearded%20dragon-orange?logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHBhdGggZD0iTTEyIDJMMiA3bDEwIDUgMTAtNS0xMC01ek0yIDE3bDEwIDUgMTAtNS0xMC01LTEwIDV6Ii8+PC9zdmc+)
![ESPHome](https://img.shields.io/badge/ESPHome-2025.x-blue?logo=esphome)
![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2025.x-41BDF5?logo=homeassistant)
![License](https://img.shields.io/badge/license-MIT-green)

---

## ✨ Features

- 🌡️ **Triple temperature monitoring** — Basking zone, cool side, and water dish (DS18B20 probes)
- 📷 **Live camera feed** — OV2640 camera stream directly in Home Assistant dashboard
- 💧 **Water dish alert** — Float sensor detects when dish needs refilling
- 🔌 **Automated heat control** — Day/Evening/Night scheduling for all 4 heat sources
- 🛡️ **Safety cutoffs** — Emergency shutoff if temperature exceeds safe limits
- 📱 **BlueBubbles notifications** — Instant alerts to owner and daughter's iPhone
- 📊 **HA Dashboard** — Live gauges, camera, controls, and 24h temperature history
- 🔧 **Fully configurable** — All thresholds and schedules adjustable from the dashboard

---

## 🛒 Hardware

| Component | Part | Approx Cost (CAD) |
|---|---|---|
| **Microcontroller + Camera** | Freenove ESP32-S3 CAM Board | ~$28 |
| **Temperature Sensors** | DS18B20 Waterproof Probes (5-pack, 1M) | ~$12 |
| **Water Level** | Uotyle 45mm Stainless Float Switch (3-pack) | ~$11 |
| **Smart Plugs ×4** | Tuya-compatible Wi-Fi plugs | Already owned |
| **Pull-up Resistor** | 4.7kΩ (from resistor kit) | ~$0 |
| **Total** | | **~$51** |

### Why This Hardware?

- **Freenove ESP32-S3 CAM** — Built-in OV2640 camera + enough free GPIO for all sensors on one board. USB-C programmer built in, no FTDI adapter needed.
- **DS18B20** — Digital 1-Wire protocol lets all 3 probes share a single GPIO pin via daisy-chain. Stainless steel body handles basking zone temps. ±0.5°C accuracy.
- **Float switch** — Simple, reliable, no calibration. Stainless steel body won't corrode in humid enclosure environment.

---

## 🔌 Wiring Diagram

```
Freenove ESP32-S3 CAM Board
│
├── GPIO1 ──── DS18B20 DATA (1-Wire bus)
│               ├── Probe 1: Basking zone
│               ├── Probe 2: Cool side
│               └── Probe 3: Water dish
│               [ 4.7kΩ pull-up between GPIO1 and 3.3V ]
│
├── GPIO2 ──── Float switch (water dish)
│               └── Other leg → GND
│               [ Internal pull-up enabled — no resistor needed ]
│
├── 3.3V  ──── DS18B20 VCC + 4.7kΩ pull-up
├── GND   ──── DS18B20 GND + Float switch common
└── USB-C ──── 5V power (dedicated USB wall adapter)

Smart Plugs (Tuya/HA integrated):
├── plug_01 ── Heat Lamp
├── plug_02 ── Heat Pad
├── plug_03 ── UVB Light 1
└── plug_04 ── UVB Light 2
```

---

## 📁 Repository Structure

```
toothless-monitor/
├── esphome/
│   └── toothless-monitor.yaml        # ESP32-S3 firmware config
├── homeassistant/
│   ├── packages/
│   │   └── toothless_enclosure.yaml  # Input helpers & template sensors
│   ├── automations/
│   │   └── toothless_automations.yaml # Schedules, safety, alerts
│   └── dashboards/
│       └── toothless_dashboard.yaml  # Lovelace UI
├── docs/
│   ├── WIRING.md                     # Detailed wiring guide
│   └── TEMPERATURE_REFERENCE.md      # Bearded dragon care temps
├── secrets.yaml.example              # Template for secrets
└── README.md
```

---

## 🚀 Installation

### Prerequisites
- Home Assistant (2024.x or later)
- ESPHome add-on installed in HA
- BlueBubbles integration configured in HA

### Step 1 — Secrets

Copy `secrets.yaml.example` to your HA `secrets.yaml` and fill in your values:

```yaml
toothless_api_key: "generate_with_esphome_ui"
toothless_ota_password: "your_strong_password"
toothless_ap_password: "your_ap_fallback_password"
notify_mike: notify.bluebubbles_YOUR_HANDLE
notify_daughter: notify.bluebubbles_DAUGHTERS_HANDLE
```

### Step 2 — Copy Files

```bash
# From your HA config directory
cp esphome/toothless-monitor.yaml config/esphome/
cp homeassistant/packages/toothless_enclosure.yaml config/packages/
cp homeassistant/automations/toothless_automations.yaml config/automations/
cp homeassistant/dashboards/toothless_dashboard.yaml config/dashboards/
```

### Step 3 — Update configuration.yaml

```yaml
homeassistant:
  packages:
    toothless: !include packages/toothless_enclosure.yaml

automation: !include_dir_merge_list automations/
```

### Step 4 — Flash ESP32

1. Open **ESPHome** in HA
2. Click **+ New Device** → paste `toothless-monitor.yaml`
3. Click **Install** → **Plug into this computer**
4. Connect ESP32-S3 CAM via USB-C → Flash

### Step 5 — Identify Temperature Probes

After first boot, check ESPHome logs for the 1-Wire device addresses:
```
Found 1-Wire device: address=0x28XXXXXXXXXXXX
```
Warm each probe with your finger one at a time to identify basking/cool side/water. Then update `toothless-monitor.yaml` to use `address:` instead of `index:` for reliable probe identification.

---

## 🌡️ Temperature Reference

| Zone | Day | Night |
|---|---|---|
| **Basking Spot** | 95–110°F (35–43°C) | Off |
| **Cool Side** | 80–85°F (27–29°C) | 65–75°F (18–24°C) |
| **Water Dish** | 75–85°F (24–29°C) | — |
| **Alert: Too Hot** | >115°F (>46°C) → ALL OFF | — |
| **Alert: Too Cold** | — | <65°F (<18°C) → PAD ON |

---

## 📅 Default Schedule

| Time | Action |
|---|---|
| **07:00** | Heat lamp ON, both UVB lights ON, heat pad if needed |
| **20:00** | Lamp OFF, UVB OFF, heat pad maintains temperature |
| **22:00** | All heat OFF (heat pad safety trigger active overnight) |
| **07:30** | Daily morning summary notification |

All times configurable from the HA dashboard without editing code.

---

## 📱 Notifications (BlueBubbles)

| Event | Recipient |
|---|---|
| 🔥 Overheating (>115°F) | Mike + Daughter — URGENT |
| 🥶 Too cold at night (<65°F) | Mike + Daughter |
| 💧 Water dish empty | Mike + Daughter |
| ♨️ Water too hot | Mike only |
| 📡 Sensor offline (10min) | Mike + Daughter |
| ✅ Sensor back online | Mike only |
| 📊 Daily morning summary | Mike only |

---

## 🖨️ 3D Printing

PETG probe holders for the enclosure are planned — designed for the Neptune 4 Max. STL files will be added to `docs/stl/` once finalized.

---

## 📄 License

MIT — see [LICENSE](LICENSE)

---

## 🙏 Acknowledgements

- [ESPHome](https://esphome.io/) — Incredible firmware framework
- [Home Assistant](https://www.home-assistant.io/) — The backbone of this whole system
- Freenove — Great ESP32-S3 CAM board with solid documentation
- How To Train Your Dragon — for the name inspiration 🐉
