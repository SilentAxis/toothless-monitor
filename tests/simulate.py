#!/usr/bin/env python3
"""Run the enclosure's safety logic in a real Home Assistant core.

    pip install -r tests/requirements.txt
    python tests/simulate.py            # everything
    python tests/simulate.py overheat   # one scenario

Uses the package and automations from this repo with fake probes, plugs and
phones. Only durations are changed: minutes become seconds. Scenarios run in
parallel, each in its own process, because Home Assistant can only start once
per process.
"""

import asyncio
import logging
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HA_DIR = REPO / "homeassistant"
FIRMWARE = REPO / "esphome" / "toothless-monitor.yaml"
PLUGS = [f"switch.plug_0{i}" for i in range(1, 5)]  # lamp, pad, UVB 1, UVB 2
LOCKOUT = "input_boolean.toothless_heat_lockout"
STATUS = "sensor.toothless_enclosure_status"
# Entities the simulation creates itself. They must come from the firmware.
FAKED = {
    "sensor.toothless_basking_temperature",
    "sensor.toothless_cool_side_temperature",
    "sensor.toothless_water_temperature",
    "binary_sensor.toothless_monitor_status",
    "binary_sensor.toothless_water_dish_empty",
}

failures = 0


def check(label, ok, detail=""):
    global failures
    failures += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {label}{'' if ok else f'  <- {detail}'}", flush=True)


# ── Configuration ───────────────────────────────────────────


def write_config(target: Path, fast: bool):
    """Build a Home Assistant config directory from the repo's files."""
    for folder in ("packages", "automations"):
        shutil.copytree(HA_DIR / folder, target / folder)
    (target / "secrets.yaml").write_text(
        "notify_mike: notify.test_mike\nnotify_daughter: notify.test_daughter\n"
    )
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    # Pick a time zone where it is about noon, so schedule tests never
    # straddle midnight. (Etc/GMT signs are inverted.)
    shift = 12 - datetime.now(timezone.utc).hour
    zone = f"Etc/GMT{-shift:+d}" if shift else "Etc/GMT"
    (target / "configuration.yaml").write_text(
        f"""homeassistant:
  unit_system: metric
  time_zone: {zone}
  packages:
    toothless: !include packages/toothless_enclosure.yaml
automation toothless: !include_dir_merge_list automations/
logbook:
persistent_notification:
http:
  server_port: {port}
"""
    )
    if fast:
        for f in [*target.glob("packages/*.yaml"), *target.glob("automations/*.yaml")]:
            s = f.read_text()
            s = s.replace('minutes: "/1"', 'seconds: "/2"').replace('minutes: "/30"', 'seconds: "/10"')
            s = s.replace("delay_on: { minutes: 30 }", "delay_on: { seconds: 6 }")
            s = re.sub(r"\bminutes: (\d+)", r"seconds: \1", s)
            s = s.replace("timedelta(minutes=", "timedelta(seconds=")
            f.write_text(s)


# ── Simulated home ──────────────────────────────────────────


class Home:
    """Home Assistant plus fake plugs, probes and phones."""

    @classmethod
    async def start(cls, config: Path, plugs="off", missing_notify=()):
        from homeassistant import bootstrap, runner

        self = cls()
        self.hass = await bootstrap.async_setup_hass(runner.RuntimeConfig(config_dir=str(config)))
        self.switched, self.messages, self.broken = [], [], set()

        async def on_switch(call):
            ids = call.data["entity_id"]
            for entity in [ids] if isinstance(ids, str) else ids:
                self.switched.append((call.service, entity))
                if entity not in self.broken:
                    self.set(entity, call.service.removeprefix("turn_"))

        async def on_notify(call):
            self.messages.append((call.service, call.data["title"], call.data["message"]))

        for service in ("turn_on", "turn_off"):
            self.hass.services.async_register("switch", service, on_switch)
        for service in {"test_mike", "test_daughter"} - set(missing_notify):
            self.hass.services.async_register("notify", service, on_notify)

        for plug in PLUGS:
            self.set(plug, plugs)
        self.set("binary_sensor.toothless_monitor_status", "on")
        self.set("binary_sensor.toothless_water_dish_empty", "off")
        self.probe(basking=38, cool_side=28, water=26)
        await self.hass.async_start()
        await asyncio.sleep(3)
        logging.getLogger().setLevel(logging.CRITICAL)
        return self

    def set(self, entity, state):
        self.hass.states.async_set(entity, str(state))

    def get(self, entity):
        state = self.hass.states.get(entity)
        return state.state if state else None

    def probe(self, **zones):
        for zone, value in zones.items():
            self.set(f"sensor.toothless_{zone}_temperature", value)

    async def call(self, domain, service, entity, **data):
        await self.hass.services.async_call(domain, service, {"entity_id": entity, **data}, blocking=True)

    async def flag(self, name, on):
        await self.call("input_boolean", "turn_on" if on else "turn_off", f"input_boolean.toothless_{name}")

    async def mode(self, option):
        await self.call("input_select", "select_option", "input_select.toothless_mode", option=option)

    async def number(self, name, value):
        await self.call("input_number", "set_value", f"input_number.toothless_{name}", value=value)

    @property
    def plugs(self):
        """Lamp, pad, UVB 1, UVB 2 as e.g. '1011'."""
        return "".join("1" if self.get(p) == "on" else "0" for p in PLUGS)

    def sent(self, title, who=None):
        return [m for m in self.messages if title in m[1] and who in (None, m[0])]


async def automatic_day(config, **kwargs):
    home = await Home.start(config, **kwargs)
    await home.flag("automation_enabled", True)
    await home.mode("Day")
    return home


# ── Scenarios ───────────────────────────────────────────────


async def install(config):
    """First start: defaults load, nothing switches, every entity ID resolves."""
    from homeassistant.util import slugify

    home = await Home.start(config)
    check(
        "defaults load on first start",
        home.get("input_number.toothless_basking_max_c") == "46.0"
        and home.get("input_number.toothless_night_min_c") == "18.0"
        and home.get("input_datetime.toothless_day_start") == "07:00:00",
    )
    check("no lockout on first start", home.get(LOCKOUT) == "off")
    check("plugs untouched until Auto Mode is on", not home.switched, home.switched)
    off = [a.entity_id for a in home.hass.states.async_all("automation") if a.state != "on"]
    count = len(home.hass.states.async_all("automation"))
    check(f"all {count} automations load", count and not off, off)

    # ESPHome entity IDs are <friendly_name>_<entity name>
    firmware = FIRMWARE.read_text()
    device = re.search(r"^  friendly_name: (.+)$", firmware, re.M)[1]
    from_board = {
        slugify(f"{device} {name}") for name in re.findall(r'^\s+name: "([^"]+)"', firmware, re.M)
    }
    created = {s.entity_id for s in home.hass.states.async_all()} - FAKED
    created |= {f"script.{s}" for s in home.hass.services.async_services_for_domain("script")}
    used = set()
    for f in HA_DIR.glob("*/*.yaml"):
        text = re.sub(r"#.*", "", f.read_text())
        used |= set(
            re.findall(r"\b(?:binary_sensor|sensor|switch|camera|script|input_\w+)\.(?:toothless|plug)_\w+", text)
        )
    missing = {e for e in used if e not in created and e.split(".")[1] not in from_board}
    check(f"all {len(used)} referenced entities exist", used and not missing, missing)

    await home.number("basking_max_c", 44)
    await home.mode("Night")
    return home


async def restart(config):
    """Runs after `install`, on the same config directory."""
    home = await Home.start(config)
    check(
        "settings survive a restart",
        home.get("input_number.toothless_basking_max_c") == "44.0"
        and home.get("input_select.toothless_mode") == "Night",
    )
    return home


async def overheat(config):
    home = await automatic_day(config, missing_notify=["test_mike"])
    home.probe(basking=30)
    await asyncio.sleep(1)
    check("day: lamp and UVB on, pad off", home.plugs == "1011", home.plugs)
    for value in (47, 48, 49, 50):  # keeps changing during the 1 min delay
        home.probe(basking=value)
        await asyncio.sleep(0.4)
    await asyncio.sleep(1)
    check("overheat turns everything off and latches", home.plugs == "0000" and home.get(LOCKOUT) == "on", home.plugs)
    alerts = home.sent("CRITICAL", "test_daughter")
    check("one phone still alerted when the other's service is missing", len(alerts) == 1, home.messages)
    check("alert has a real °F value", all(re.search(r"\d°F", a[2]) for a in alerts), alerts)
    home.probe(basking=25)
    await asyncio.sleep(8)
    check("cooling down does not relight the lamp", home.plugs == "0000", home.plugs)
    await home.flag("manual_override", True)
    await home.call("switch", "turn_on", [PLUGS[0]])
    await asyncio.sleep(3)
    check("lockout beats manual override", home.plugs == "0000", home.plugs)
    await home.flag("manual_override", False)
    await home.flag("heat_lockout", False)
    await asyncio.sleep(1)
    check("clearing the lockout resumes control", home.plugs == "1011", home.plugs)
    home.probe(basking=50)
    await asyncio.sleep(3)
    await home.flag("heat_lockout", False)
    await asyncio.sleep(4)
    check("clearing it while still hot latches again", home.get(LOCKOUT) == "on")
    return home


async def runaway_pad(config):
    home = await Home.start(config, plugs="on")
    await home.flag("manual_override", True)
    home.broken = {PLUGS[1]}
    home.probe(cool_side=45)
    await asyncio.sleep(5)
    check("hot cool side cuts off, even in override", home.get(LOCKOUT) == "on" and home.plugs == "0100", home.plugs)
    check(
        "plug that won't turn off alerts both phones",
        len(home.sent("UNPLUG", "test_mike")) == 1 and len(home.sent("UNPLUG", "test_daughter")) == 1,
        home.messages,
    )
    check("status shows the stuck plug", home.get(STATUS).startswith("Critical — Plug"), home.get(STATUS))
    await asyncio.sleep(26)
    check("lockout reminder repeats", len(home.sent("Still Locked")) >= 1, home.messages)
    return home


async def probe_fault(config):
    home = await automatic_day(config)
    home.probe(basking=30, cool_side=25)
    await asyncio.sleep(1)
    check("everything on when cool", home.plugs == "1111", home.plugs)
    home.probe(basking="unavailable")
    await asyncio.sleep(0.8)
    check("short dropout does not flicker the lamp", home.plugs == "1111", home.plugs)
    home.probe(basking=30)
    await asyncio.sleep(3)
    check("short dropout sends no alert", not home.sent("Probe"), home.messages)
    home.probe(basking="unknown")
    await asyncio.sleep(3)
    check("dead basking probe turns lamp off, pad stays", home.plugs == "0111", home.plugs)
    check("probe fault alerts", len(home.sent("Probe")) == 1, home.messages)
    check("status shows the probe fault", "Basking Probe" in home.get(STATUS), home.get(STATUS))
    home.probe(cool_side=-127)
    await asyncio.sleep(3)
    check("impossible cool side reading turns pad off", home.plugs == "0011", home.plugs)
    home.set("binary_sensor.toothless_monitor_status", "off")
    await asyncio.sleep(11)
    check("offline board alerts both phones", len(home.sent("Offline")) == 2, home.messages)
    home.messages.clear()
    home.set("binary_sensor.toothless_monitor_status", "on")
    await asyncio.sleep(4)
    check("board returning is reported", len(home.sent("Back Online")) == 1, home.messages)
    check("probe still dead after that alerts again", len(home.sent("Probe")) == 1, home.messages)
    return home


async def cold(config):
    home = await automatic_day(config)
    home.probe(cool_side=17)
    await asyncio.sleep(3)
    check("too cold by day: both alerted, pad on", len(home.sent("Too Cold")) == 2 and home.plugs[1] == "1", home.messages)
    home.probe(cool_side=22)
    await home.mode("Night")
    await asyncio.sleep(1)
    check("night: all off at 22°C", home.plugs == "0000", home.plugs)
    for value, want in ((17, "0100"), (19, "0100"), (19.6, "0000")):
        home.probe(cool_side=value)
        await asyncio.sleep(3)
        check(f"night: plugs {want} at {value}°C", home.plugs == want, home.plugs)
    check("too cold at night alerts again", len(home.sent("Too Cold")) == 4, home.messages)
    await home.mode("Off")
    await home.call("switch", "turn_on", [PLUGS[0]])
    await asyncio.sleep(3)
    check("Off mode keeps plugs off", home.plugs == "0000", home.plugs)
    return home


async def thermostat(config):
    home = await automatic_day(config)

    async def sweep(zone, values, plug):
        seen = ""
        for value in values:
            home.probe(**{zone: value})
            await asyncio.sleep(0.5)
            seen += home.plugs[plug]
        return seen

    seen = await sweep("basking", (36, 38, 39.4, 39.6, 38, 36.6, 36.4), 0)
    check("lamp holds target 38 ±1.5°C", seen == "1110001", seen)
    seen = await sweep("cool_side", (27, 28, 28.4, 28.6, 28, 27.4), 1)
    check("pad holds target 28 ±0.5°C", seen == "111001", seen)
    home.probe(basking=33)
    await asyncio.sleep(8)
    check("basking too cool alerts both", len(home.sent("Low")) == 1 and len(home.sent("More Heat")) == 1, home.messages)
    await home.number("basking_target_c", 46)
    seen = await sweep("basking", (41, 44.9, 45), 0)
    check("lamp stays under the cutoff at any target", seen == "110", seen)
    await home.call("switch", "turn_off", [PLUGS[2]])
    await asyncio.sleep(3)
    check("a plug in the wrong state is corrected", home.plugs[2] == "1", home.plugs)
    home.broken = {PLUGS[3]}
    home.set(PLUGS[3], "unavailable")
    await asyncio.sleep(12)
    check("offline plug alerts", len(home.sent("Plug Offline")) == 1, home.messages)
    home.set("binary_sensor.toothless_water_dish_empty", "on")
    await asyncio.sleep(6)
    check("empty water dish alerts both", len(home.sent("Water")) == 2, home.messages)
    return home


async def schedule(config):
    from homeassistant.util import dt as dt_util

    home = await Home.start(config)
    await home.flag("automation_enabled", True)
    home.probe(basking=30, cool_side=24)
    now = dt_util.now()
    for period, offsets, want in (
        ("Day", (-30, 30, 40), "1111"),
        ("Evening", (-40, -30, 30), "0100"),
        ("Night", (-40, -30, -20), "0000"),
    ):
        for name, minutes in zip(("day_start", "day_end", "lights_off"), offsets):
            time = (now + timedelta(minutes=minutes)).strftime("%H:%M:00")
            await home.call("input_datetime", "set_datetime", f"input_datetime.toothless_{name}", time=time)
        await asyncio.sleep(1)
        got = home.get("sensor.toothless_schedule_period")
        check(f"Auto mode: {period} gives plugs {want}", got == period and home.plugs == want, (got, home.plugs))
    return home


SCENARIOS = [install, overheat, runaway_pad, probe_fault, cold, thermostat, schedule]


# ── Runner ──────────────────────────────────────────────────


async def run_scenario(name, config):
    home = await globals()[name](Path(config))
    await home.hass.async_stop(force=True)
    return failures


async def run_child(name, config):
    """Run one scenario; return True if it finished with no failures."""
    proc = await asyncio.create_subprocess_exec(
        sys.executable, __file__, "--child", name, str(config),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    try:
        out, err = await asyncio.wait_for(proc.communicate(), 150)
    except TimeoutError:
        proc.kill()
        out, err = await proc.communicate()
    print(f"── {name}\n{out.decode()}", end="", flush=True)
    if proc.returncode:
        print(f"FAILED (exit {proc.returncode})\n{err.decode()[-3000:]}", flush=True)
    return proc.returncode == 0


async def main(names):
    with tempfile.TemporaryDirectory() as tmp:
        # Unmodified files first. This also installs Home Assistant's own
        # requirements once, before the parallel runs.
        real = Path(tmp) / "real"
        write_config(real, fast=False)
        result = subprocess.run(
            [sys.executable, "-m", "homeassistant", "--script", "check_config", "-c", str(real)],
            capture_output=True, text=True,
        )
        output = result.stdout + result.stderr
        valid = result.returncode == 0 and not re.search(
            r"could not be validated|invalid config|failed config|disabled", output, re.I
        )
        check("Home Assistant accepts the files as written", valid, output[-3000:])

        async def one(name):
            config = Path(tmp) / name
            write_config(config, fast=True)
            ok = await run_child(name, config)
            return await run_child("restart", config) and ok if name == "install" else ok

        results = await asyncio.gather(*(one(name) for name in names))
    ok = valid and all(results)
    print("\nAll checks passed" if ok else "\nSome checks FAILED")
    return not ok


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        code = 1 if asyncio.run(run_scenario(*sys.argv[2:])) else 0
        sys.stdout.flush()
        os._exit(code)  # don't wait on Home Assistant's worker threads
    known = [s.__name__ for s in SCENARIOS]
    chosen = sys.argv[1:] or known
    if unknown := set(chosen) - set(known):
        sys.exit(f"Unknown scenario {unknown}. Choose from: {', '.join(known)}")
    sys.exit(asyncio.run(main(chosen)))
