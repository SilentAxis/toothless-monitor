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
- 🛡️ **Safety cutoffs** — Heat locks off if either zone overheats, and turns off if a probe fails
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

The case and hub board need a few more small parts; see the [build guide](docs/BUILD_GUIDE.md#1-parts-and-tools).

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
├── GPIO21 ─── Float switch (water dish)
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
│   ├── BUILD_GUIDE.md                # Step-by-step build: print, solder, wire, test
│   ├── WIRING.md                     # Detailed wiring guide
│   ├── TEMPERATURE_REFERENCE.md      # Bearded dragon care temps
│   ├── images/                       # Diagrams for the build guide
│   └── stl/                          # Printable case
├── tests/
│   └── simulate.py                   # Safety logic simulation
├── .github/workflows/checks.yml      # Runs the checks on every push
├── secrets.yaml.example              # Template for secrets
└── README.md
```

---

## 🚀 Installation

> **Building it from scratch?** Follow the **[step-by-step build guide](docs/BUILD_GUIDE.md)**: printing the case, soldering, wiring, testing and mounting. It sends you back here for the software steps.

### Prerequisites
- Home Assistant 2024.10 or later, using **metric units** (the thresholds are in °C)
- ESPHome add-on installed in HA
- BlueBubbles notifications set up in HA (not built in; any `notify.*` action works)
- Four smart plugs named `switch.plug_01` to `switch.plug_04`, or edit those names in the package, automations and dashboard

### Step 1 — Secrets

ESPHome and Home Assistant read **different** secrets files. Add the values from
`secrets.yaml.example` to each:

`config/esphome/secrets.yaml`

```yaml
toothless_api_key: "output of: openssl rand -base64 32"
toothless_ota_password: "your_strong_password"
toothless_ap_password: "at_least_8_characters"
wifi_ssid: "your_network"
wifi_password: "your_wifi_password"
```

`config/secrets.yaml`

```yaml
notify_mike: notify.bluebubbles_YOUR_HANDLE
notify_daughter: notify.bluebubbles_DAUGHTERS_HANDLE
```

### Step 2 — Copy Files

```bash
# From this repo; set CONFIG to your HA config directory
CONFIG=/config
mkdir -p $CONFIG/esphome $CONFIG/packages $CONFIG/automations $CONFIG/dashboards
cp esphome/toothless-monitor.yaml $CONFIG/esphome/
cp homeassistant/packages/toothless_enclosure.yaml $CONFIG/packages/
cp homeassistant/automations/toothless_automations.yaml $CONFIG/automations/
cp homeassistant/dashboards/toothless_dashboard.yaml $CONFIG/dashboards/
```

### Step 3 — Update configuration.yaml

```yaml
homeassistant:
  packages:
    toothless: !include packages/toothless_enclosure.yaml

# The extra label keeps your existing "automation: !include automations.yaml"
automation toothless: !include_dir_merge_list automations/

lovelace:
  dashboards:
    toothless-dashboard:
      mode: yaml
      title: Toothless
      icon: mdi:dragon
      show_in_sidebar: true
      filename: dashboards/toothless_dashboard.yaml
```

Merge these into any `homeassistant:` or `lovelace:` section you already have, then restart Home Assistant.

### Step 4 — Flash ESP32

1. Open **ESPHome** in HA
2. Click **+ New Device** → paste `toothless-monitor.yaml`
3. Click **Install** → **Plug into this computer**
4. Connect ESP32-S3 CAM via USB-C → Flash

### Step 5 — Identify Temperature Probes

After first boot, check ESPHome logs for the 1-Wire device addresses:
```
Found devices:
  0xXXXXXXXXXXXXXX28 (DS18B20)
```
Warm each probe with your finger one at a time to identify basking/cool side/water. Then update `toothless-monitor.yaml` to use `address:` instead of `index:`.

> ⚠️ Do this **before connecting any heat**. With `index:`, one dead probe shifts the others, so the wrong zone could control the lamp.

### Step 6 — Check, then enable

1. In **Developer Tools → States**, confirm `sensor.toothless_basking_temperature`, `sensor.toothless_cool_side_temperature`, `sensor.toothless_water_temperature` and `binary_sensor.toothless_monitor_status` exist. If the names differ (for example after an earlier install), rename them to match. **The safety cutoff depends on these names.**
2. With no heat connected, warm the basking probe past the limit and check that all plugs turn off and both phones get the alert. Then unplug a probe and check that its heat source turns off.
3. Turn on **Auto Mode** on the dashboard. Heat control stays off until you do.

---

## 🛡️ How Heat Control Works

| Device | On | Off |
|---|---|---|
| **Heat lamp** (Day) | 1.5°C below basking target | 1.5°C above it, and always at least 1°C under the cutoff |
| **Heat pad** (Day, Evening) | 0.5°C below cool side target | 0.5°C above it |
| **Heat pad** (Night) | Below night minimum | 1.5°C above it |
| **UVB** | Day | Any other time |

- **Overheat:** if the basking or cool side probe is over its limit for 1 minute, every plug turns off and **Heat Lockout** latches, even in manual override. It stays off until you clear it on the dashboard.
- **Dead probe or offline board:** the heat source that probe controls turns off. This takes about 2 minutes for a lost connection and up to 4 for a failed probe.
- **Manual Override** or **Auto Mode off:** you control the plugs. Only the overheat lockout still acts, and it needs working probes.
- **Mode:** `Auto` follows the schedule; `Day` and `Night` hold that period; `Off` turns everything off, including night heat.

> ⚠️ **Use a hardware backstop.** All of this needs Home Assistant, WiFi and the plugs to be working. If one fails while a heater is on, nothing here can turn it off. Run the heat lamp and heat pad through a standalone reptile thermostat with its own probe, set just above these limits.

---

## 🌡️ Temperature Reference

| Zone | Day | Night |
|---|---|---|
| **Basking Spot** | 95–110°F (35–43°C) | Off |
| **Cool Side** | 80–85°F (27–29°C) | 65–75°F (18–24°C) |
| **Water Dish** | 75–85°F (24–29°C) | — |
| **Alert: Basking Too Hot** | >115°F (>46°C) → ALL LOCKED OFF | Same |
| **Alert: Cool Side Too Hot** | >95°F (>35°C) → ALL LOCKED OFF | Same |
| **Alert: Too Cold** | <65°F (<18°C) | <65°F (<18°C) → PAD ON |

---

## 📅 Default Schedule

| Time | Action |
|---|---|
| **07:00** | Both UVB lights ON, heat lamp and heat pad hold their targets |
| **20:00** | Lamp OFF, UVB OFF, heat pad holds the cool side target |
| **22:00** | Heat pad only runs to hold the night minimum |
| **07:30** | Daily morning summary notification |

Schedule times and thresholds are set from the HA dashboard without editing code (the 07:30 summary time is in the automations file). They survive restarts.

---

## 📱 Notifications (BlueBubbles)

| Event | Recipient |
|---|---|
| 🔥 Overheating, either zone | Mike + Daughter — URGENT |
| 🚨 Plug not turning off during lockout | Mike + Daughter — URGENT |
| 🔒 Heat still locked out (every 30 min) | Mike only |
| 🌡️ Probe fault | Mike only |
| 🔌 Smart plug offline (10min) | Mike only |
| 🌡️ Basking too cool (30min, day) | Mike + Daughter |
| 🥶 Too cold (<65°F) | Mike + Daughter |
| 💧 Water dish empty | Mike + Daughter |
| ♨️ Water too hot | Mike only |
| 📡 Sensor offline (10min) | Mike + Daughter |
| ✅ Sensor back online | Mike only |
| 📊 Daily morning summary | Mike only |

The **Routine Notifications** switch silences only the water, back-online and summary messages. Safety alerts are always sent.

---

## 🧪 Automatic Checks

Every push runs two checks on GitHub:

- **Safety simulation** runs the real package and automations in Home Assistant with fake probes and plugs: overheating, dead probes, stuck plugs, cold nights and more.
- **Firmware build** compiles the ESPHome config.

To run the simulation yourself (Python 3.14, about a minute):

```bash
pip install -r tests/requirements.txt
python tests/simulate.py
```

These don't replace the hands-on tests in Step 6: they can't see wiring, probe placement or whether a plug really switches.

---

## 🖨️ 3D Printing

The case holds the ESP32-S3 CAM and a small wiring board, and sticks to the outside of the glass. Print it in PETG without supports; settings are in the [build guide](docs/BUILD_GUIDE.md#2-print-the-case).

| File | Copies |
|---|---|
| [`tray.stl`](docs/stl/tray.stl) | 1 |
| [`cover.stl`](docs/stl/cover.stl) | 1 |
| [`clip.stl`](docs/stl/clip.stl) | 3 |
| [`toothless-case.3mf`](docs/stl/toothless-case.3mf) | All of the above, laid out for the Neptune 4 Max |

> ⚠️ This version hasn't been test-printed. Measure your board first.

PETG probe holders are still planned.

---

## 📄 License

MIT — see [LICENSE](LICENSE)

---

## 🙏 Acknowledgements

- [ESPHome](https://esphome.io/) — Incredible firmware framework
- [Home Assistant](https://www.home-assistant.io/) — The backbone of this whole system
- Freenove — Great ESP32-S3 CAM board with solid documentation
- How To Train Your Dragon — for the name inspiration 🐉
