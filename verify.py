#!/usr/bin/env python3
"""Recompute the numbers in "The longitude of the 28 April 2025 fireball from lightning mapper data".

python3 verify.py             check the paper against the files in data/
python3 verify.py --figures   also redraw the figure
"""

import argparse
import csv
import json
import sys
import textwrap
from datetime import datetime, timedelta, timezone
from pathlib import Path

import netCDF4
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"

TIME = datetime(2025, 4, 28, 15, 1, 15)
LISTED = (-45.1, 67.3)  # CNEOS list
MIRRORED = (-45.1, -67.3)  # the same entry with W in place of E
COMODORO = (-45.864, -67.48)
EARTH, ORBIT = 6371.0, 42164.0  # radii in km
RADIUS, FLATTENING = 6378.137, 1 / 298.257223563  # WGS84 ellipsoid, km
GOES = {  # longitude below the satellite, start and end of its service in this study
    "16": (-75.2, datetime(2017, 12, 18), datetime(2025, 4, 7)),
    "17": (-137.2, datetime(2018, 12, 1), datetime(2023, 1, 4)),
    "18": (-137.0, datetime(2022, 10, 1), datetime(2027, 1, 1)),
    "19": (-75.2, datetime(2025, 4, 7), datetime(2027, 1, 1)),
}
LIMIT = 0.25  # s; an unbroken glow of this length counts as a flash

results = []


def check(label, passed):
    results.append(bool(passed))
    text = f"[{'PASS' if passed else 'FAIL'}] {label}"
    print(textwrap.fill(text, 110, initial_indent="  ", subsequent_indent=" " * 9, break_on_hyphens=False))


def rows(name):
    with open(DATA / name, newline="") as f:
        return list(csv.DictReader(f))


def seconds(time):
    """Seconds after the listed time."""
    return (time - TIME).total_seconds()


def distance(a, b):
    """Distance in km on the WGS84 ellipsoid between positions (latitude, longitude); b may hold arrays.

    Lambert's formula, good to about 10 m for the distances in the paper.
    """
    (lat, lon), (lats, lons) = np.radians(a), np.radians(b)
    u, v = (np.arctan((1 - FLATTENING) * np.tan(x)) for x in (lat, lats))
    h = np.sin((v - u) / 2) ** 2 + np.cos(u) * np.cos(v) * np.sin((lons - lon) / 2) ** 2
    arc = 2 * np.arcsin(np.sqrt(np.clip(h, 1e-18, 1)))
    p, q = (v + u) / 2, (v - u) / 2
    x = (arc - np.sin(arc)) * (np.sin(p) * np.cos(q) / np.cos(arc / 2)) ** 2
    y = (arc + np.sin(arc)) * (np.cos(p) * np.sin(q) / np.sin(arc / 2)) ** 2
    return RADIUS * (arc - FLATTENING / 2 * (x + y))


def written(place, digits=2):
    lat, lon = place
    return f"{abs(lat):.{digits}f} {'S' if lat < 0 else 'N'} {abs(lon):.{digits}f} {'W' if lon < 0 else 'E'}"


# ------------------------------------------------------------------ Section 2


def cneos(copy):
    """Entries of one copy of the list that give a position."""
    table = json.loads((DATA / f"cneos_{copy}.json").read_text())
    entries = {}
    for row in table["data"]:
        e = dict(zip(table["fields"], row))
        if e["lat"] is not None:
            lat = float(e["lat"]) * (1 if e["lat-dir"] == "N" else -1)
            lon = float(e["lon"]) * (1 if e["lon-dir"] == "E" else -1)
            entries[datetime.fromisoformat(e["date"])] = {
                "place": (lat, lon),
                "altitude": float(e["alt"] or "nan"),
                "radiated": float(e["energy"]) * 1e10,
                "impact": float(e["impact-e"]),
            }
    return entries


def nasa_list():
    """Times, positions and other sources in NASA's list of fireballs seen by the lightning mappers."""
    table = rows("nasa_glm_fireballs.csv")
    times = np.array([seconds(datetime.fromisoformat(r["time_ut"])) for r in table])
    places = np.array([(float(r["latitude"]), float(r["longitude"])) for r in table])
    return times, places, [r["other_sources"] for r in table]


def section_entry():
    print("Section 2.1. The entry")
    copies = {c: cneos(c) for c in ("2025-05-28", "2025-06-29", "2026-12-24")}
    e = copies["2026-12-24"][TIME]
    check(
        f"{written(e['place'], 1)}, altitude {e['altitude']} km, {e['radiated'] / 1e10:.1f} x 10^10 J"
        f" radiated, {e['impact']} kt",
        list(e.values()) == [LISTED, 31.4, 3.4e10, 0.12],
    )
    table = json.loads((DATA / "cneos_2026-12-24.json").read_text())["data"]
    check("the only entry of 28 April 2025", sum(row[0].startswith("2025-04-28") for row in table) == 1)
    check(
        "the same position in the copies of 28 May 2025, 29 June 2025 and 24 December 2026",
        all(c[TIME]["place"] == LISTED for c in copies.values()),
    )
    before, after = (
        {row[0]: row for row in json.loads((DATA / f"cneos_{copy}.json").read_text())["data"]}
        for copy in ("2025-05-28", "2025-06-29")
    )
    newest = max(time for time, row in before.items() if after.get(time) != row)
    later = [time for time in before if time > newest]
    check(
        f"no entry after {newest[:10]} changed between May and June 2025, {len(later)} are later",
        (newest[:10], len(later)) == ("2024-06-03", 38) and str(TIME) in later,
    )
    may, june, changed = copies["2025-05-28"], copies["2025-06-29"], {}
    for t, e in sorted(may.items()):
        old, new = e["place"], june[min(june, key=lambda later: abs(later - t))]["place"]
        if old[0] * new[0] < 0 or old[1] * new[1] < 0:
            changed[f"{t:%d %B %Y}"] = old, new
    check(
        "a letter changed between May and June 2025: " + ", ".join(changed),
        list(changed) == ["29 December 2004", "28 November 2014", "20 March 2023"],
    )
    old, new = changed["20 March 2023"]
    times, places, _ = nasa_list()
    seen = tuple(places[np.abs(times - seconds(datetime(2023, 3, 20, 6, 53, 22))).argmin()])
    check(
        f"20 March 2023: {written(old, 1)} in May 2025, {written(new, 1)} in June 2025, "
        f"{written(seen, 1)} from the lightning mappers",
        (old, new, seen) == ((-23.7, 132.6), (-23.7, -132.6), (-23.8, -133.0)),
    )
    return copies["2026-12-24"]


def mapper_groups():
    """Light groups of GOES-19 from 15:01:00 to 15:01:40 UT.

    Columns: seconds after the listed time, latitude, longitude, energy in J.
    """
    parts = []
    for start in ("150100", "150120"):
        with netCDF4.Dataset(DATA / f"glm_goes19_2025-04-28_{start}.nc") as f:
            unit, start = f["group_time_offset"].units.split(" since ")
            step = {"seconds": 1, "milliseconds": 0.001}[unit]  # files until October 2018 give milliseconds
            columns = [f[name][:] for name in ("group_time_offset", "group_lat", "group_lon", "group_energy")]
            columns[0] = columns[0] * step + seconds(datetime.fromisoformat(start))
            parts.append(np.column_stack([np.ma.getdata(c).astype(float) for c in columns]))
    groups = np.vstack(parts)
    return groups[groups[:, 0].argsort(kind="stable")]


def longest_glow(groups, place):
    """Longest unbroken glow within 150 km of the place and 5 s of the listed time.

    Its groups follow each other within 6.2 ms (three images) and lie within 30 km of the first.
    """
    left = groups[(np.abs(groups[:, 0]) <= 5) & (distance(place, groups[:, 1:3].T) <= 150)]
    best = left[:1]
    while len(left):
        spot = np.flatnonzero(distance(left[0, 1:3], left[:, 1:3].T) <= 30)
        breaks = np.flatnonzero(np.diff(left[spot, 0]) > 0.0062)
        run = spot[: breaks[0] + 1] if len(breaks) else spot
        if np.ptp(left[run, 0]) > np.ptp(best[:, 0]):
            best = left[run]
        left = np.delete(left, run, axis=0)
    return best


def light_curve(groups):
    """Time and energy of each image; the groups of one image differ by less than 1 ms."""
    image = np.cumsum(np.diff(groups[:, 0], prepend=groups[0, 0]) > 0.001)
    return np.bincount(image, groups[:, 0]) / np.bincount(image), np.bincount(image, groups[:, 3])


def clock(t):
    """UT to the nearest hundredth of a second."""
    return (TIME + timedelta(seconds=round(float(t), 2))).strftime("%H:%M:%S.%f")[:-4]


def section_flash():
    print("\nSection 2.2. The flash")
    groups = mapper_groups()
    glow = longest_glow(groups, MIRRORED)
    place = tuple(np.median(glow[:, 1:3], axis=0))
    near = groups[distance(place, groups[:, 1:3].T) <= 300]
    main, burst = near[near[:, 0] > -1], near[near[:, 0] <= -1]
    span = clock(main[0, 0]), clock(main[-1, 0]), round(np.ptp(main[:, 0]), 2)
    check("light from %s to %s UT, %.2f s" % span, span == ("15:01:14.37", "15:01:14.83", 0.46))
    unbroken = round(np.ptp(glow[:, 0]), 2), len(glow)
    check("longest unbroken part %.2f s, %d groups" % unbroken, unbroken == (0.43, 214))
    t, energy = light_curve(main)
    peak = t[energy.argmax()]
    check(
        f"brightest at {clock(peak)} UT, {-peak:.2f} s before the listed time",
        (clock(peak), round(-peak, 2)) == ("15:01:14.60", 0.40),
    )
    away = distance(LISTED, place)
    check(
        f"position as recorded {written(place)}, {away:.0f} km from the listed position",
        (written(place), round(away)) == ("45.46 S 67.19 W", 9022),
    )
    numbers = (
        len(burst),
        round(main[0, 0] - burst[0, 0], 1),
        round(distance(place, np.median(burst[:, 1:3], axis=0))),
        round(burst[:, 3].sum() / near[:, 3].sum(), 4),
    )
    check(
        "%d faint groups %.1f s earlier, %d km away, hold %.4f of the light" % numbers,
        numbers == (8, 0.9, 11, 0.0006),
    )
    return groups, near, place, peak


def section_nasa(entries):
    print("\nSection 2.3. NASA's list of fireballs seen by the lightning mappers")
    record = json.loads((DATA / "nasa_glm_record_2025-04-28.json").read_text())
    place = record["latitude"], record["longitude"]
    time = clock(seconds(datetime(1970, 1, 1) + timedelta(milliseconds=record["datetime"])))
    check(
        f"{time} UT, {written(place)}, {record['duration']:.3f} s, class {record['humanClassification']}, "
        f"confidence {record['confidenceRating']}",
        (time, written(place), round(record["duration"], 3)) == ("15:01:14.60", "45.48 S 67.19 W", 0.455)
        and (record["humanClassification"], record["confidenceRating"]) == ("Bolide", "high"),
    )
    how = record["howFound"]["GLM-19"]
    check("found by: " + ", ".join(how) + " (NASA's random forest classifier)", how == ["forest"])
    created = datetime.fromtimestamp(int(record["_id"][:8], 16), timezone.utc)
    check(f"its identifier carries the date {created:%d %B %Y}", f"{created:%Y-%m-%d}" == "2025-05-02")
    d = tuple(round(distance(MIRRORED, p)) for p in (place, LISTED))
    check("%d km from 45.1 S 67.3 W, which is %d km from the listed position" % d, d == (43, 9061))

    listed, gaps, offsets = np.array([seconds(t) for t in entries]), [], []
    for t, p, sources in zip(*nasa_list()):
        if "USG" in sources:
            k = np.abs(listed - t).argmin()
            gaps.append(abs(listed[k] - t))
            offsets.append(distance(p, list(entries.values())[k]["place"]))
    own = sorted(d for d in offsets if d > 0.01)
    numbers = len(offsets), round(max(gaps)), len(offsets) - len(own)
    check(
        "%d records name U.S. Government sensors, all with a CNEOS entry within %d s; in %d of them "
        "the position is a copy of the CNEOS value" % numbers,
        numbers == (109, 10, 22),
    )
    numbers = len(own), sum(d <= 144.5 for d in own), *(round(d) for d in own[-3:])
    check(
        "of the other %d positions %d are up to %d km from the CNEOS value, one is %d km away "
        "and that of 28 April 2025 %d km" % numbers,
        numbers == (87, 85, 144, 365, 9020) and round(distance(place, LISTED)) == 9020,
    )


# ------------------------------------------------------------------ Section 3


def cos_arc(place, satellite):
    """Cosine of the arc between a position and the point below the satellite."""
    return np.cos(np.radians(place[0])) * np.cos(np.radians(place[1] - GOES[satellite][0]))


def zenith_angle(place, satellite):
    """Angle in degrees between the vertical and the satellite; above 90 it is below the horizon."""
    c = cos_arc(place, satellite)
    return np.degrees(np.arctan2(np.sqrt(1 - c * c), c - EARTH / ORBIT))


def raised(place, satellite, altitude):
    """Position at the given altitude (km) on the line of sight.

    The files give the point where the line of sight meets a surface 14 km above the equator and
    6 km above the poles, about the height of cloud tops.
    """
    lat, lon, below = np.radians([*place, GOES[satellite][0]])
    radii = np.array([6378.137, 6378.137, 6356.752])
    flat = (radii[2] / radii[0]) ** 2
    height = 14 * np.cos(lat) ** 2 + 6 * np.sin(lat) ** 2
    n = radii[0] / np.sqrt(1 - (1 - flat) * np.sin(lat) ** 2)
    across = (n + height) * np.cos(lat)
    start = np.array([across * np.cos(lon), across * np.sin(lon), (n * flat + height) * np.sin(lat)])
    ray = ORBIT * np.array([np.cos(below), np.sin(below), 0]) - start
    radii += altitude
    a, b, c = np.sum((ray / radii) ** 2), np.sum(ray * start / radii**2), np.sum((start / radii) ** 2) - 1
    x, y, z = start + ray * (np.sqrt(b * b - a * c) - b) / a
    lat = np.arctan2(z * (radii[0] / radii[2]) ** 2, np.hypot(x, y))
    return float(np.degrees(lat)), float(np.degrees(np.arctan2(y, x)))


def recorded_fireballs(entries):
    """Views with a flash at the listed position: table row, CNEOS entry, recorded position."""
    views = []
    for r in rows("listed_positions.csv"):
        if float(r["longest_glow_s"]) >= LIMIT:
            place = float(r["glow_latitude"]), float(r["glow_longitude"])
            views.append((r, entries[datetime.fromisoformat(r["time_ut"])], place))
    return views


def section_position(entries, place):
    print("\nSection 3. Position")
    depth = zenith_angle(LISTED, "19") - 90
    check(f"at the listed position GOES-19 is {depth:.0f} degrees below the horizon", round(depth) == 41)

    # The files until October 2018 refer to an older surface, 16 km above the equator.
    views = [v for v in recorded_fireballs(entries) if v[1]["altitude"] > 0 and v[0]["time_ut"] > "2018-11"]
    before = np.array([distance(e["place"], p) for _, e, p in views])
    after = np.array([distance(e["place"], raised(p, r["goes"], e["altitude"])) for r, e, p in views])
    numbers = (
        len(views),
        len({r["time_ut"] for r, _, _ in views}),
        round(np.median(before)),
        round(np.median(after)),
        int((after < 31).sum()),
    )
    check(
        "%d views of %d other fireballs: median distance from the listed position %d km as recorded, "
        "%d km after correction, %d positions within 31 km" % numbers,
        numbers == (135, 107, 28, 8, 128),
    )

    true = raised(place, "19", entries[TIME]["altitude"])
    off = distance(MIRRORED, true)
    numbers = written(true), round(off), round(distance(MIRRORED, place)), round(distance(LISTED, true), -1)
    check(
        "corrected position %s, %d km from 45.1 S 67.3 W (%d km as recorded) and about %d km from the "
        "listed position" % numbers,
        numbers == ("45.21 S 67.26 W", 13, 41, 9050),
    )
    count = int(sum(after >= off))
    check(f"{count} of the {len(after)} views are off by as much or more", count == 35)
    d = distance(COMODORO, true)
    check(f"{d:.0f} km from Comodoro Rivadavia", round(d) == 75)
    return true


# ------------------------------------------------------------------ Section 4


def brightness(light, place, satellite, energy):
    """Light at the satellite times the squared distance, per listed radiated energy."""
    return light * (ORBIT**2 + EARTH**2 - 2 * ORBIT * EARTH * cos_arc(place, satellite)) / energy


def section_comparison(entries, near, place, peak):
    print(
        "\nSection 4. Comparison with other fireballs (this flash; then low, median and high of the others,"
        " as in Table 2)"
    )
    table, seen = rows("listed_positions.csv"), recorded_fireballs(entries)
    numbers = len(seen), len(table), len({r["time_ut"] for r, _, _ in seen})
    check(
        "a flash at the listed position in %d of %d views, %d fireballs" % numbers,
        numbers == (157, 170, 125),
    )
    time = datetime(2018, 11, 15, 8, 2, 44)
    glow = next(float(r["longest_glow_s"]) for r in table if r["time_ut"] == str(time))
    there = next(p for t, p, other in zip(*nasa_list()) if "USG" in other and abs(t - seconds(time)) < 1)
    off = distance(entries[time]["place"], there)
    check(
        f"15 November 2018: no glow at the listed position, flash {off:.0f} km away in NASA's list",
        (glow, round(off)) == (0, 365),
    )
    trial = [
        (r["time_ut"], float(r["longest_glow_s"]))
        for r in table
        if r["time_ut"] < "2022" and entries[datetime.fromisoformat(r["time_ut"])]["impact"] >= 0.1
    ][-28:]
    first, last, shortest = trial[0][0][:7], trial[-1][0][:7], min(glow for _, glow in trial)
    check(
        f"shortest glow of the {len(trial)} views ({first} to {last}, at least 0.1 kt) on which the limit of "
        f"{LIMIT} s was set: {shortest:.2f} s",
        (first, last, round(shortest, 2)) == ("2019-12", "2021-10", 0.36),
    )

    def compare(name, flash, others, word, printed):
        numbers = [round(float(x), 2) for x in (flash, *np.percentile(others, (5, 50, 95)))]
        numbers.append(int(sum(others <= flash)))
        text = "%.2f; %.2f, %.2f and %.2f; %d" % tuple(numbers)
        check(f"{name}: {text} of {len(others)} are as {word}", numbers == printed)

    glows = np.array([float(r["longest_glow_s"]) for r, _, _ in seen])
    peaks = np.array([float(r["peak_after_listed_time_s"]) for r, _, _ in seen])
    light = np.array(
        [brightness(float(r["light_at_satellite_j"]), p, r["goes"], e["radiated"]) for r, e, p in seen]
    )
    glow = np.ptp(longest_glow(near, place)[:, 0])
    own = brightness(near[:, 3].sum(), place, "19", entries[TIME]["radiated"])
    middle = np.median(light)
    own, light = own / middle, light / middle
    compare("longest glow in s", glow, glows, "short", [0.43, 0.33, 0.65, 1.62, 27])
    compare("brightest moment, s after the listed time", peak, peaks, "early", [-0.40, -0.37, 0.38, 1.31, 8])
    compare("light per listed energy, median = 1", own, light, "faint", [1.34, 0.31, 1.00, 4.82, 99])


# ------------------------------------------------------------------ Section 5


def mirrored_positions(entries):
    """Listed time, changed letters and position for each entry since 18 December 2017.

    Positions less than 400 km from the listed one are left out.
    """
    for time, e in entries.items():
        lat, lon = e["place"]
        for changed, p in (("latitude", (-lat, lon)), ("longitude", (lat, -lon)), ("both", (-lat, -lon))):
            if time >= GOES["16"][1] and distance(e["place"], p) >= 400:
                yield time, changed, p


def section_search(entries):
    print("\nSection 5. The search and the chance of a coincidence")
    places, table = list(mirrored_positions(entries)), rows("mirrored_positions.csv")
    possible = {
        (str(t), satellite, changed)
        for t, changed, p in places
        for satellite, (_, start, end) in GOES.items()
        if start <= t < end and zenith_angle(p, satellite) < 68 and abs(p[0]) < 54
    }
    tested = {(r["time_ut"], r["goes"], r["changed"]) for r in table}
    numbers = (
        sum(t >= GOES["16"][1] for t in entries),
        len(places),
        len(possible),
        len(tested),
        len({r["time_ut"] for r in table}),
    )
    check(
        "%d entries with a position have %d mirrored positions; %d views, %d of them with data, "
        "for %d entries" % numbers,
        tested <= possible and numbers == (317, 937, 428, 419, 220),
    )
    glows = sorted(((float(r["longest_glow_s"]), r["time_ut"]) for r in table), reverse=True)
    (longest, when), (second, _) = glows[:2]
    check(
        f"one flash among them, {longest:.2f} s on {when}; the next longest glow lasts {second:.2f} s",
        when == str(TIME) and longest >= LIMIT and round(second, 2) == 0.05,
    )

    control = rows("control_positions.csv")
    trials, false = (sum(int(r[k]) for r in control) for k in ("positions", "flashes"))
    windows = sum(int(r["flashes"]) > 0 for r in control)
    expected = false / trials * len(tested)
    # upper limit of a Poisson mean: with it 19 of 20 such tests would count more windows than were counted
    mean = np.linspace(0, 20, 200001)
    chance = np.exp(-mean) * sum(mean**k / np.prod(range(1, k + 1)) for k in range(windows + 1))
    upper = mean[np.abs(chance - 0.05).argmin()]
    numbers = false, trials, windows, len(control), round(expected, 4), round(expected * upper / windows, 3)
    check(
        f"control: {false} flashes at {trials:,} positions, in {windows} of {len(control)} windows;"
        f" expected in the search {expected:.4f}, upper limit {numbers[5]:.3f}",
        numbers == (15, 1147750, 3, 3676, 0.0055, 0.014),
    )

    times, seen, _ = nasa_list()
    gaps = [np.abs(times[distance(p, seen.T) <= 150] - seconds(t)) for t, _, p in places]
    gaps, hour, span = np.concatenate(gaps), 3600, 200 * 86400
    pairs = sum((gaps > hour) & (gaps <= span))
    numbers = len(times), sum(gaps <= 5), pairs, f"{pairs * 10 / (2 * (span - hour)):.1e}"
    check(
        f"NASA's list of {numbers[0]:,} fireballs: "
        "%d at a mirrored position within 5 s, %d within 200 days, %s expected within 5 s"
        % numbers[1:],
        numbers == (11611, 1, 175, "5.1e-05"),
    )


# ------------------------------------------------------------------ Section 6


def unit(lat, lon):
    return np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])


def sun_direction():
    """Unit vector to the Sun in Earth-fixed axes at the listed time, good to about 0.01 degrees."""
    n = (TIME - datetime(2000, 1, 1, 12)).total_seconds() / 86400
    anomaly, tilt = np.radians(357.528 + 0.9856003 * n), np.radians(23.439)
    longitude = 280.460 + 0.9856474 * n + 1.915 * np.sin(anomaly) + 0.020 * np.sin(2 * anomaly)
    longitude = np.radians(longitude)
    ascension = np.arctan2(np.cos(tilt) * np.sin(longitude), np.cos(longitude))
    turned = np.radians(280.46062 + 360.98564737 * n)
    return unit(np.arcsin(np.sin(tilt) * np.sin(longitude)), ascension - turned)


def section_alternatives(groups, place):
    print("\nSection 6. Other explanations")
    clouds = np.load(DATA / "clouds_goes19_2025-04-28_1500.npz")
    warmth, cirrus = (
        clouds[value][distance(place, (clouds[name + "_lat"], clouds[name + "_lon"])) <= 50]
        for value, name in (("temperature_k", "temperature"), ("reflectance", "reflectance"))
    )
    numbers = round(float(np.nanmin(warmth)) - 273.15, 1), round(float(np.nanmax(cirrus)), 3)
    check(
        "lightning: lowest infrared temperature within 50 km %+.1f C, reflectance of high cloud at most %.3f"
        % numbers,
        numbers == (9.7, 0.002),
    )
    away = distance(place, groups[:, 1:3].T)
    nearest = away[away > 300].min()
    check(f"the nearest other light in 40 s is {nearest:.0f} km away", round(nearest) == 2562)

    others = groups[(away > 300) & (np.abs(groups[:, 0]) <= 5)]
    spots = np.unique(others[:, 1:3].round(1), axis=0)
    longest = max(np.ptp(longest_glow(others, p)[:, 0]) for p in spots)
    check(
        f"sensor fault: {len(others)} other groups within 5 s, longest glow among them {longest:.2f} s",
        (len(others), round(longest, 2)) == (548, 0.10),
    )

    vertical = unit(*np.radians(place))
    satellite = ORBIT * unit(0, np.radians(GOES["19"][0])) - EARTH * vertical
    middle = sun_direction() + satellite / np.linalg.norm(satellite)
    tilt = np.degrees(np.arccos(vertical @ middle / np.linalg.norm(middle)))
    check(f"sunlight: a mirror would have to be tilted by {tilt:.0f} degrees", round(tilt) == 57)


def section_infrasound(entries):
    """Infrasound from the listed position and from Patagonia, read from a table of the strongest signals.

    A case is one frequency band at one station. It counts if the strongest signal of the day from the
    expected direction falls into the time when sound from the place would arrive.
    """
    table = rows("infrasound_search.csv")
    this = [r for r in table if r["event_ut"] == str(TIME)]
    others = [r for r in table if r["event_ut"] != str(TIME)]
    energies = sorted(entries[datetime.fromisoformat(t)]["impact"] for t in {r["event_ut"] for r in others})
    controls = "%d fireballs of %.2f to %.2f kt, Shannon only" % (len(energies), energies[0], energies[-1])
    for name, cases, printed, packets in (
        (
            "the listed position",
            [r for r in this if r["place"] == "listed position"],
            (1, 24, 0.8),
            ["Shannon, 18:58:36 UT, 0.35-0.70 Hz, from 234 (239), 4286 km at 0.30 km/s, 26 stronger"],
        ),
        (
            "Patagonia",
            [r for r in this if r["place"] == "Patagonia"],
            (1, 6, 0.2),
            [
                "Tristan da Cunha, 19:27:21 UT, 1.00-2.00 Hz, from 246 (241), 4607 km at 0.29 km/s, "
                "272 stronger"
            ],
        ),
        (
            controls,
            others,
            (2, 18, 0.6),
            [
                "Shannon, 11:42:14 UT, 1.00-2.00 Hz, from 234 (233), 3799 km at 0.27 km/s, 0 stronger",
                "Shannon, 10:36:51 UT, 0.70-1.40 Hz, from 243 (247), 3542 km at 0.31 km/s, 0 stronger",
            ],
        ),
    ):
        found = [r for r in cases if r["strongest_ut"] == r["strongest_of_day_ut"]]
        chance = sum(int(r["windows_in_arrival_time"]) / int(r["windows_of_day"]) for r in cases)
        numbers = len(found), len(cases), round(chance, 1)
        check(
            f"infrasound from {name}: strongest signal of the day in the arrival time in %d of %d cases, "
            "%.1f expected by chance" % numbers,
            numbers == printed,
        )
        for r, packet in zip(found, packets):
            event = datetime.fromisoformat(r["event_ut"])
            arrival = datetime.fromisoformat(r["event_ut"][:11] + r["strongest_ut"])
            text = "{}, {} UT, {}-{} Hz, from {} ({:.0f}), {} km at {:.2f} km/s, {} stronger".format(
                {"I04AU": "Shannon", "I49GB": "Tristan da Cunha"}[r["station"]],
                *(r[k] for k in ("strongest_ut", "band_low_hz", "band_high_hz", "direction_deg")),
                float(r["expected_direction_deg"]),
                r["distance_km"],
                int(r["distance_km"]) / (arrival - event).total_seconds(),
                r["stronger_packets"],
            )
            check(f"signal (expected direction in brackets): {text}", text == packet)

    slower, chance = [], 0.0
    for r in (r for r in this if r["place"] == "listed position"):
        arrival = datetime.fromisoformat(r["event_ut"][:11] + r["strongest_of_day_ut"])
        speed = int(r["distance_km"]) / (arrival - TIME).total_seconds()
        if 0.22 <= speed < 0.27:
            slower.append((r["station"], round(speed, 2)))
        windows = int(r["distance_km"]) * (1 / 0.22 - 1 / 0.27) / (float(r["window_s"]) / 4)
        chance += windows / int(r["windows_of_day"])
    check(
        f"at 0.22 to 0.27 km/s {len(slower)} more case for the listed position, {chance:.1f} expected by"
        " chance",
        slower == [("I03AU", 0.23)] and round(chance, 1) == 0.9,
    )
    day = {r["time_ut"]: r for r in rows("infrasound_shannon_2025-04-28.csv")}
    level = float(day["18:58:36"]["f_ratio"])
    directions = [int(r["direction_deg"]) for r in day.values() if float(r["f_ratio"]) > level]
    numbers = len(directions), sum(204 <= d <= 231 for d in directions)
    check(
        "Shannon, 28 April 2025, 0.35-0.70 Hz: %d stronger packets, %d of them from 204 to 231 degrees"
        % numbers,
        numbers == (26, 24) and len(day) == 27,
    )


# ------------------------------------------------------------------ Section 7


def section_limits():
    print("\nSection 7. Limits")
    lat = np.radians(LISTED[0])
    radius = 6378.137 / np.sqrt(1 - 0.00669438 * np.sin(lat) ** 2) + 31.4
    y = tuple(round(radius * np.cos(lat) * np.sin(np.radians(p[1]))) for p in (LISTED, MIRRORED))
    check("second Earth-fixed coordinate: %+d km for 67.3 E, %+d km for 67.3 W" % y, y == (4181, -4181))


# ------------------------------------------------------------------ Figure


def figure(near, true):
    import logging

    import matplotlib

    matplotlib.use("Agg")
    logging.getLogger("fontTools").setLevel(logging.ERROR)
    import matplotlib.pyplot as plt

    ink, warm, grey, land = "#173757", "#c8501e", "#6b6b6b", "#e6e6e6"
    plt.rcParams.update(
        {
            "font.family": "cmr10",
            "mathtext.fontset": "cm",
            "axes.formatter.use_mathtext": True,
            "font.size": 9.5,
            "axes.linewidth": 0.6,
            "xtick.major.width": 0.6,
            "ytick.major.width": 0.6,
            "pdf.fonttype": 42,
        }
    )
    coast = np.load(DATA / "coastline.npz")
    width, height = 6.26, 4.45
    fig = plt.figure(figsize=(width, height))

    def panel(left, bottom, wide, high, title):
        ax = fig.add_axes([left / width, bottom / height, wide / width, high / height])
        ax.set_title(title, loc="left", fontsize=9.5)
        return ax

    def draw_map(ax, name, west, east, south, north):
        edges = np.r_[0, np.cumsum(coast[name + "_n"])]
        for i, j in zip(edges, edges[1:]):
            ax.fill(*coast[name + "_xy"][i:j].T, color=land, lw=0)
        aspect = 1 / np.cos(np.radians((south + north) / 2))
        ax.set(xlim=(west, east), ylim=(south, north), xticks=[], yticks=[], aspect=aspect)

    def label(ax, x, y, text, side, colour):
        ax.text(x, y, text, ha=side, va="center", color=colour, fontsize=8.5, linespacing=1.25)

    a = panel(0.02, 2.67, 6.22, 1.55, "(a) The flash and the listed position")
    draw_map(a, "world", -98, 96, -57, -19)
    lat = np.linspace(-57, -19, 100)
    edge = GOES["19"][0] + np.degrees(np.arccos(EARTH / ORBIT / np.cos(np.radians(lat))))
    a.plot(edge, lat, color=grey, lw=0.8, ls=(0, (4, 3)))
    label(a, 0, -26, "edge of the view\nof GOES-19", "right", grey)
    a.plot(true[1], true[0], "o", ms=7, color=warm)
    label(a, true[1] + 4, true[0], "flash\n45.2$\\!^\\circ\\!$S, 67.3$\\!^\\circ\\!$W", "left", warm)
    a.plot(LISTED[1], LISTED[0], "o", ms=6.5, mfc="white", mec=warm, mew=1.4)
    text = "listed position\n45.1$\\!^\\circ\\!$S, 67.3$\\!^\\circ\\!$E"
    label(a, LISTED[1] - 4, LISTED[0], text, "right", warm)

    b = panel(0.02, 0.42, 2.6, 1.9, "(b) The flash over Patagonia")
    draw_map(b, "patagonia", -68.55, -66.05, -46.02, -44.735)
    b.plot(near[:, 2], near[:, 1], "o", ms=2.6, color=ink, mew=0)
    b.plot(true[1], true[0], "o", ms=7, color=warm)
    b.plot(MIRRORED[1], MIRRORED[0], "x", ms=6, color=ink, mew=1.3)
    b.plot(COMODORO[1], COMODORO[0], "s", ms=3, color=grey)
    label(b, -67.40, MIRRORED[0] + 0.025, "45.1$\\!^\\circ\\!$S, 67.3$\\!^\\circ\\!$W", "right", ink)
    label(b, -67.40, true[0] - 0.025, "flash, corrected", "right", warm)
    label(b, -67.40, -45.435, "flash, as recorded", "right", ink)
    label(b, -67.55, COMODORO[0], "Comodoro\nRivadavia", "right", grey)
    bar = 50 / 111.2 / np.cos(np.radians(45.9))
    b.plot([-66.2 - bar, -66.2], [-45.93, -45.93], color=grey, lw=1)
    label(b, -66.2 - bar / 2, -45.87, "50 km", "center", grey)

    c = panel(3.36, 0.42, 2.74, 1.9, "(c) Light curve")
    t, energy = light_curve(near[near[:, 0] > -1])
    c.axvspan(14.5, 15.5, color=grey, alpha=0.18, lw=0)
    label(c, 15.12, 4.6, "listed time,\nto the second", "center", grey)
    c.plot(15 + t, energy * 1e13, color=ink, lw=0.8)
    c.set(xlim=(14.3, 15.6), ylim=(0, 5.6), xticks=(14.4, 14.6, 14.8, 15, 15.2, 15.4), yticks=range(6))
    c.set(xlabel="seconds after 15:01 UT", ylabel="energy per image ($10^{-13}$ J)")
    c.spines[["top", "right"]].set_visible(False)

    (HERE / "figures").mkdir(exist_ok=True)
    fig.savefig(
        HERE / "figures" / "flash.pdf",
        bbox_inches="tight",
        pad_inches=0.03,
        metadata={"CreationDate": None, "Creator": None, "Producer": None},
    )
    print("\nfigures/flash.pdf written")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--figures", action="store_true", help="redraw the figure")
    arguments = parser.parse_args()
    entries = section_entry()
    groups, near, place, peak = section_flash()
    section_nasa(entries)
    true = section_position(entries, place)
    section_comparison(entries, near, place, peak)
    section_search(entries)
    section_alternatives(groups, place)
    section_infrasound(entries)
    section_limits()
    if arguments.figures:
        figure(near, true)
    failed = results.count(False)
    print(f"\n{len(results) - failed} of {len(results)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
