# Bearded Dragon Temperature Reference

## Enclosure Temperature Zones

Bearded dragons are ectotherms — they regulate body temperature
by moving between warm and cool areas. A proper thermal gradient
is essential for digestion, immune function, and overall health.

---

## Target Temperatures

### Daytime (07:00 – 20:00)

| Zone                | °F         | °C         | Notes                          |
|---------------------|------------|------------|--------------------------------|
| Basking Spot        | 95–110°F   | 35–43°C    | Direct under heat lamp         |
| Warm Side (ambient) | 85–95°F    | 29–35°C    | Air temp on warm side          |
| Cool Side (ambient) | 80–85°F    | 27–29°C    | Opposite end from basking      |
| Water Dish          | 75–85°F    | 24–29°C    | Keep away from direct heat     |

### Night time (22:00 – 07:00)

| Zone                | °F         | °C         | Notes                          |
|---------------------|------------|------------|--------------------------------|
| Ambient (anywhere)  | 65–75°F    | 18–24°C    | All lights off                 |
| Minimum safe        | 65°F       | 18°C       | Below this → heat pad on       |

---

## Alert Thresholds (configured in HA)

| Alert                  | Threshold     | Action                    |
|------------------------|---------------|---------------------------|
| Basking too hot        | > 115°F/46°C  | ALL plugs locked off + notify |
| Cool side too hot      | > 95°F/35°C   | ALL plugs locked off + notify |
| Probe fault            | No valid reading for 2 min | That heat source off + notify |
| Basking too cold (day) | < 95°F/35°C for 30 min | Notify (lamp already on) |
| Ambient too cold       | < 65°F/18°C  | Notify; heat pad on       |
| Water too hot          | > 90°F/32°C   | Notify only               |
| Water dish empty       | Float down    | Notify only               |

---

## Heat Sources

| Device     | Zone        | Schedule             | Notes                         |
|------------|-------------|----------------------|-------------------------------|
| Heat Lamp  | Basking     | 07:00–20:00, cycles around target | Primary basking heat source |
| Heat Pad   | Ambient     | Cycles around cool side target; night minimum after 22:00 | Supplemental / night safety   |
| UVB Light 1| Full spectrum| On 07:00, Off 20:00 | UVB exposure for D3 synthesis |
| UVB Light 2| Full spectrum| On 07:00, Off 20:00 | Redundant / full coverage     |

---

## UVB Notes

Bearded dragons require UVB light for vitamin D3 synthesis.
Without adequate UVB they develop metabolic bone disease (MBD).

- UVB bulbs degrade before they visually dim — replace every **6 months**
- Keep UVB lights on the same schedule as the heat lamp (12–13 hrs/day)
- The `sensor.toothless_schedule_period` entity tracks current period

---

## Humidity

Bearded dragons are a **dry species** — unlike tropical reptiles.

| Parameter | Target     |
|-----------|------------|
| Humidity  | 30–40%     |
| Max safe  | 50%        |

High humidity increases risk of respiratory infections.
A humidity sensor is not included in this build (not needed for
standard bearded dragon care), but a DHT22 could be added to
GPIO47 if desired in a future expansion.

---

## Signs of Incorrect Temperature

### Too Hot
- Open mouth breathing (gaping) when not basking
- Frantic movement trying to escape
- Lethargy after basking (overheated)

### Too Cold
- Sluggish, won't eat
- Spending all time on warm side
- Dark colouration (thermoregulating)
- Incomplete digestion (impaction risk)

### Water Too Hot
- Refusing to drink
- Avoiding water dish entirely
