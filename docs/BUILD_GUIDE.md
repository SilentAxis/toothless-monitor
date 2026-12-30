# Build Guide: Toothless Enclosure Monitor

From a pile of parts to a working monitor on the glass. You need basic soldering (about 30 joints); every step is spelled out.

| Stage | What you do |
|---|---|
| [1](#1-parts-and-tools) | Gather parts and tools |
| [2](#2-print-the-case) | Measure the board, print the case |
| [3](#3-flash-the-board-first) | Flash and test the bare board |
| [4](#4-solder-the-hub-board) | Solder the hub board |
| [5](#5-test-the-hub-before-it-gets-power) | Test it with a multimeter |
| [6](#6-put-the-boards-in-the-case) | Fit the camera and boards |
| [7](#7-connect-the-wires) | Connect jumpers, probes and float switch |
| [8](#8-first-power-up-and-naming-the-probes) | Power up, name each probe |
| [9](#9-mount-the-case-and-place-the-probes) | Mount it and place the probes |
| [10](#10-home-assistant-and-the-safety-tests) | Home Assistant and safety tests |

An interactive 3D version of the assembly steps was made alongside this guide; this file is complete without it.

> **Before you start**
> - **No mains wiring anywhere.** Everything you solder runs on 3.3 V from a USB adapter. The heaters stay on their unmodified smart plugs.
> - **Unplug USB** every time you add, move or remove a wire.
> - **The case fit is untested.** It was designed from Freenove's drawings and checked in software, but not yet printed. Measure first (stage 2), and have someone with electronics experience look over the build before you rely on it.
> - **Use a standalone reptile thermostat as well.** If Home Assistant, WiFi or a plug fails with a heater on, this monitor can't turn it off.

---

## 1. Parts and tools

### Electronics

| Qty | Part | Notes |
|---|---|---|
| 1 | Freenove ESP32-S3-WROOM CAM, headers fitted | With its OV2640 camera |
| 3 | DS18B20 waterproof probe, 1 m, 3 wires | |
| 1 | 45 mm stainless float switch, 2 wires | **Measure your water dish first.** The switch hangs down about 45 mm |
| 1 | 4.7 kΩ resistor, ¼ W | Yellow, violet, red, gold. On 5-band parts: yellow, violet, black, brown |
| 1 | Perfboard, 4 × 6 cm, 2.54 mm holes (14 × 20) | Separate pads, **not** stripboard with joined strips |
| 5 | 2-way screw terminal, 5.08 mm pitch | They slide together into a row of ten |
| 1 | 4-pin male header, 2.54 mm | Snap it off a longer strip |
| 4 | Female-to-female jumper, 20 cm | Red, yellow, black, blue if you can |
| ~50 cm | Insulated hookup wire, 24 AWG | Ideally the same four colours |
| 1 | 5 V USB-C adapter, 2 A, and cable | Not a USB hub or a PC port |

### Case

| Qty | Part | Notes |
|---|---|---|
| ~91 g | PETG filament | PLA can soften near a heat lamp |
| 7 | M3 × 10 mm pan head screw | 4 for the cover, 3 for the clips |
| 1 | Soft foam, 8 × 8 × 3 mm | Goes behind the camera |
| 4 | Clear double-sided mounting tape, 25 mm squares | Rated for glass |
| 6 | Small zip ties, 2.5 mm wide | |

### Tools

Soldering iron with a small chisel tip, 0.8 mm rosin-core solder, multimeter, wire strippers, flush cutters, small screwdrivers, calipers or a ruler, safety glasses, and something to hold the board still.

---

## 2. Print the case

### 2.1 Measure your board

Measure the **circuit board only**, not the antenna that sticks out past the top.

| Measure | Expected | If yours differs by more than 0.5 mm |
|---|---|---|
| Board width | 28 mm | Change *Board width* in the 3D design and export again |
| Board length | 50.8 mm | Change *Board length* |
| First pin (antenna end) to lens centre, camera folded flat | about 13 mm | The lens slot allows about 2 mm either way. Beyond that, change *Lens below first pin* |

### 2.2 Print

| File | Copies | Lies on the bed |
|---|---|---|
| [`stl/tray.stl`](stl/tray.stl) | 1 | Flat front down, open side up |
| [`stl/cover.stl`](stl/cover.stl) | 1 | Outside face down |
| [`stl/clip.stl`](stl/clip.stl) | 3 | Flat |

[`stl/toothless-case.3mf`](stl/toothless-case.3mf) has all of them laid out for the Neptune 4 Max. The STLs are already the right way up.

| Setting | Value |
|---|---|
| Material | PETG |
| Layer height | 0.2 mm |
| Walls | 3 (clips: 4) |
| Infill | 25% (clips: 60%) |
| Supports | None |
| Brim | 5 mm if the tray's corners lift |

**Print one clip first.** An M3 screw should pass freely through its slot. If not, your printer is running tight; adjust flow before starting the tray.

![The case from the back and the front](images/case-outside.png)

---

## 3. Flash the board first

Do this on your desk with **nothing wired**. The BOOT and RST buttons face the glass once the board is in the case, so you can't reach them later.

1. **Fit the camera.** USB unplugged, lift the small dark latch on the camera socket, slide the ribbon in straight and fully, then press the latch down. Fold the camera flat over the silver shield with its lens facing up. Peel off the lens film.
2. **Set up the ESPHome files** as in [README Steps 1 to 4](../README.md#-installation).
3. **Connect USB.** The board has two USB-C ports. Use the one that appears as **CH343** or "USB-Enhanced-SERIAL". If no port appears, try the other one, then another cable (many are charge-only).
4. **Install.** If the upload can't connect, hold **BOOT**, tap **RST**, release **BOOT**, and try again.
5. **Check it.** The board should show online in ESPHome, and the camera should show a picture. Errors about missing probes are normal at this point.

If "Plug into this computer" isn't offered, choose **Manual download** and flash the file at [web.esphome.io](https://web.esphome.io) in Chrome or Edge.

From here on, updates go over WiFi.

---

## 4. Solder the hub board

The hub joins three probes, the float switch and the resistor, then sends four wires to the ESP32.

### Soldering in five lines

1. Wear glasses, ventilate, and set the iron to about 330–350 °C. Wash your hands afterwards.
2. Touch the tip to the **pad and the leg together** for 2 seconds.
3. Feed solder into the joint, not onto the iron, until it flows round the leg.
4. Take the solder away, then the iron. Don't move the part for 3 seconds.
5. **Good:** a small shiny cone. **Bad:** a dull ball, or a blob touching its neighbour. Reheat to fix it.

### 4.1 Place the parts

Lay the board **landscape**, 20 holes wide and 14 tall. Columns count from the left, rows from the top. Write a small **1** at the bottom left corner on *both* sides of the board so you can't lose track when you flip it.

![Hub board, parts side](images/hub-parts-side.svg)

| Part | Holes | Watch for |
|---|---|---|
| Five terminals, slid together | Row 13, columns 1, 3, 5 … 19 | Wire openings face the bottom edge |
| Resistor | Row 6, columns 7 and 11 | Either way round |
| 4-pin header | Row 3, columns 9 to 12 | Long pins up, short pins through the board |

If the terminals' legs are tight, wiggle them in; don't force them. A piece of tape holds everything while you flip the board.

### 4.2 Solder the legs

1. Solder **one** leg of each part.
2. Turn it over and check that each part sits flat. If not, reheat that one joint and press.
3. Solder the rest: 10 terminal legs, 4 header pins, 2 resistor legs.
4. Keep the resistor's cut-offs away from the board, and hold legs as you snip so they don't fly.

### 4.3 Add the wires

Turn the board over. **It's now mirrored: terminal 1 is on the right.** Find your "1" mark.

![Hub board, solder side](images/hub-solder-side.svg)

Cut insulated wire to length and strip only 2–3 mm at each end. Solder each end to the joint that's already there. Tick them off:

| ✓ | Colour | From | To |
|---|---|---|---|
| ☐ | Red | Terminal 1 | Terminal 4 |
| ☐ | Red | Terminal 4 | Terminal 7 |
| ☐ | Red | Terminal 4 | Resistor, column 7 |
| ☐ | Red | Resistor, column 7 | Header pin 1 |
| ☐ | Yellow | Terminal 2 | Terminal 5 |
| ☐ | Yellow | Terminal 5 | Terminal 8 |
| ☐ | Yellow | Terminal 5 | Resistor, column 11 |
| ☐ | Yellow | Resistor, column 11 | Header pin 2 |
| ☐ | Black | Terminal 3 | Terminal 6 |
| ☐ | Black | Terminal 6 | Terminal 9 |
| ☐ | Black | Terminal 9 | Header pin 3 |
| ☐ | Blue | Terminal 10 | Header pin 4 |

Where three wires share a joint, twist the bare ends together first. Press the wires flat; there's about 11 mm behind the hub in the case.

---

## 5. Test the hub before it gets power

**Don't skip this.** A short between 3V3 and GND can destroy the board. Nothing is connected to the hub yet.

**Continuity (beep mode)**

| Touch | Should |
|---|---|
| Header 1 and terminals 1, 4, 7 | Beep at each |
| Header 2 and terminals 2, 5, 8 | Beep at each |
| Header 3 and terminals 3, 6, 9 | Beep at each |
| Header 4 and terminal 10 | Beep |
| Header **1 and 3** | **Not beep** |
| Header **2 and 3** | **Not beep** |
| Header 4 and any other header pin | Not beep |

**Resistance (20 kΩ range)**

| Touch | Should read |
|---|---|
| Header 1 and 2 | About 4.7 kΩ (4.4 to 5.0) |

- **1 and 3 beep:** look for a solder bridge or a stray strand. Don't connect anything until it's gone.
- **1 and 2 read near zero:** the resistor is bridged.
- **1 and 2 read nothing:** a resistor leg has a bad joint.

---

## 6. Put the boards in the case

![Inside the case from the back](images/case-inside.png)

Lay the tray on its flat front. From the back, the **hub goes on the left** and the **ESP32 on the right**, with its USB ports at the bottom.

1. **Foam.** Stick the 8 × 8 mm foam to the back of the camera. It presses the camera into its pocket.
2. **ESP32.** Hold it with the pins toward you and the antenna up. Start it about 1 mm high, lay it on the two rails, then slide it down so the USB ports enter their opening. The camera drops into the pocket behind the slot.
3. **Look from the front.** The lens should be clear of the slot's edges. Nudge the camera if it isn't.
4. **Clips.** Put a clip on each side with its nose on the **black plastic strip**, not on a pin. Drive the screws until snug, then stop: they cut their own thread in plastic.
5. **Hub.** Tilt its left edge under the two hooks on the wall and lay it flat, terminals at the bottom. Add the third clip.
6. **Test-fit both USB-C plugs** you might use. If a bulky plug hits the case, use a slimmer cable.

---

## 7. Connect the wires

**USB unplugged.**

![Whole circuit from the back](images/wiring-overview.svg)

### 7.1 Four jumpers

Seen from the back, the pin rows are **mirrored** compared with Freenove's pinout picture. Go by the names printed on your board and use this table to double-check.

| Jumper | Hub header | ESP32 pin | Where, seen from the back, counting from the antenna end |
|---|---|---|---|
| Red | 1 | **3V3** | Right row, 1st pin |
| Yellow | 2 | **GPIO1** (marked 1) | Left row, 3rd pin |
| Blue | 4 | **GPIO21** (marked 21) | Left row, 17th pin |
| Black | 3 | **GND** | Left row, 20th pin (last) |

> **Red must not go to 5V.** That's the *last* pin in the right row. 5 V on the data line can damage the ESP32.

### 7.2 Three probes

Label both ends of each cable with tape: **BASKING**, **COOL**, **WATER**.

1. Push each cut end in from outside through its own hole in the bottom.
2. Strip 6 mm and twist the strands tight. A drop of solder is *not* recommended here; it loosens under the screw over time.
3. Fit each wire, tighten, then tug it.

| Probe | Red (3V3) | Yellow (DATA) | Black (GND) |
|---|---|---|---|
| Basking | 1 | 2 | 3 |
| Cool side | 4 | 5 | 6 |
| Water | 7 | 8 | 9 |

> **Different colours?** Some batches use red/green/yellow. The [wiring notes](WIRING.md) say green is then DATA, which leaves yellow as GND, but batches vary. **Check the seller's listing before powering up.** Swapped power and ground makes a probe very hot within seconds.

### 7.3 Float switch

1. **Test it alone.** With the meter in beep mode, hold it upright as it will be mounted. Float **up** should beep, float **down** should not.
2. **If it's reversed,** remove the small clip at the end of the stem, flip the float over and refit the clip.
3. Feed the cable through the fourth hole. One wire goes to **terminal 10**. The other shares **terminal 9** with the water probe's black wire: twist those two together first. Either wire can go in either place.

### 7.4 Strain relief

Leave a little slack inside, then pull a zip tie tight around each cable **just inside its hole**. A tug should now stop at the tie, not at the terminal. Trim the tails.

---

## 8. First power-up and naming the probes

Leave the cover off, with **no heaters** under automatic control.

1. Look once more for loose strands and check that red is on 3V3.
2. Plug in USB. **Touch each probe tip and the board after 10 seconds.** The board gets warm; a probe should stay at room temperature. If a probe heats up or anything smells, unplug at once and recheck its colours.
3. In ESPHome, open **Logs**. Near the start you should see:

   ```
   Found devices:
     0x3c01d607d6a1ff28 (DS18B20)
     0x...
     0x...
   ```

   All three must be listed. If the list has already scrolled past, reopen the logs.
4. **Find out which is which.** Hold one probe in your fist for a minute and watch which temperature rises. Until step 5, "Basking" is just the first address in the list, "Cool Side" the second and "Water" the third.
5. In `toothless-monitor.yaml`, replace each `index:` line with that probe's address, then install over WiFi:

   ```yaml
   - platform: dallas_temp
     id: temp_basking
     address: 0x3c01d607d6a1ff28   # your basking probe
   ```

6. Warm each probe again. The right name must rise each time. **This matters: the basking probe controls the heat lamp.**
7. Lift and lower the float. *Water Dish Empty* should be **on** with the float down and **off** with it up, after about 3 seconds.
8. If the picture is upside down or mirrored, change `vertical_flip` or `horizontal_mirror` and install again.

Then unplug, tuck the jumpers down, and fit the cover with four screws. Snug, not tight.

---

## 9. Mount the case and place the probes

### Case

- **Outside** the enclosure, on the glass, lens looking in, USB ports down.
- Away from the heat lamp and any warm lid. PETG softens at around 80 °C.
- Clean the glass with alcohol and let it dry. Tape the four front corners, clear of the lens. Press for 30 seconds.
- Let every cable dip below the case before it rises to it, so drips run off instead of in.
- Glare in the picture? Press the case flat to the glass, or move it away from the lamp's reflection.

### Probes

| Probe | Where | How |
|---|---|---|
| Basking | On the basking surface, where the dragon's back is heated, right in the lamp's hot spot | Clamped or wedged so it can't be dragged off |
| Cool side | Opposite end, at the dragon's height, in shade | Not touching the glass or the heat pad |
| Water | Metal tip under water, near the dish's edge | Cable clipped to the rim |

- **A basking probe that slips out of the hot spot reads low, so the lamp stays on longer.** Fix it firmly and check it whenever you clean.
- Compare it with a separate thermometer or infrared gun on the same spot. They should agree within about 2 °C.
- Keep cables flat against the wall and out of reach. No loops, and no tape or hot glue where the dragon can chew it.
- Bring cables in through a lid gap or vent. Don't leave a gap the dragon or feeder insects can use.

### Float switch

It mounts through a hole of about 10 mm and hangs **straight down** into the water, with the float free to move its full travel. The nut end stays above the water.

A 45 mm switch needs a fairly deep dish. If yours is shallow, the float will rest on the bottom and may always read empty. Leave the switch unconnected in that case, and expect a constant "water dish empty" alert until you turn that automation off. Make sure its bracket can't tip or trap the dragon.

---

## 10. Home Assistant and the safety tests

1. Finish [README Steps 1 to 3](../README.md#-installation) if you haven't yet.
2. In **Developer Tools → States**, check that these exist with exactly these names. The safety cutoff depends on them.
   - `sensor.toothless_basking_temperature`
   - `sensor.toothless_cool_side_temperature`
   - `sensor.toothless_water_temperature`
   - `binary_sensor.toothless_water_dish_empty`
   - `binary_sensor.toothless_monitor_status`

**Now test it before any heater is involved.** Plug a small lamp into each smart plug instead of the heaters, turn on **Auto Mode** and set the mode to **Day**.

| ✓ | Test | Expected |
|---|---|---|
| ☐ | Put the basking probe's tip in a mug of hot water kept at 50 to 55 °C, above the 46 °C limit. It can scald, so keep it away from children and pets | Within about 3 minutes **all four plugs turn off**, both phones get an alert and *Heat Lockout* turns on |
| ☐ | Take it out and let it cool | Plugs **stay off** until you clear *Heat Lockout* |
| ☐ | Unplug USB, take the basking probe's wires out, plug back in | The lamp plug turns off within about 4 minutes of the fault, and stays off |
| ☐ | Refit the probe (USB unplugged). Then pull USB with a plug on | Lamp and heat pad plugs turn off within about 2 minutes |
| ☐ | Lower the float | Water alert after about 5 minutes |
| ☐ | Set the mode to *Off*, then *Auto* | Plugs turn off, then follow the schedule |

**If any of these fails, don't connect the heaters.** When they all pass:

1. Fit the standalone thermostat between each heater and its plug, set just above these limits.
2. Connect the heaters and stay nearby for the first full day.
3. Check a separate thermometer against the dashboard morning and evening for a week.

---

## Troubleshooting

| Problem | Likely cause | Try |
|---|---|---|
| "Found no devices" | Data wire or resistor | Check yellow on GPIO1, then 4.7 kΩ between header 1 and 2 |
| "1-wire bus is held low" | Data touching ground, or one probe wired backwards | Disconnect probes one at a time |
| Only one or two probes listed | Loose terminal | Tug each wire and retighten |
| Reading of 85 °C, or drops out | Poor power connection to a probe | Check that probe's red and black wires. The firmware ignores 85 °C |
| Probe gets hot | Red and black swapped | **Unplug now**, then check the colour chart |
| Water always "empty" | Float reversed, or dish too shallow | See 7.3 and [stage 9](#float-switch) |
| No camera image | Ribbon not fully in | Reseat it with USB unplugged |
| Random restarts | Weak adapter or cable | Use a 5 V, 2 A adapter and a short cable |
| Weak WiFi | Something metal near the antenna | Keep the case's top away from metal lids |
| Cover won't close | Jumpers standing up | Bend them down gently beside the header |
| Screw spins freely | Plastic thread stripped | Use an M3 × 12 in the same hole |
