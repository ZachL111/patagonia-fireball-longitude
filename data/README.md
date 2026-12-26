# Data

All source files were downloaded on 24 December 2026 and need no login. The
copies of the CNEOS list and the two lightning mapper files (`.nc`) are
unchanged. The other files are extracts from the named sources or measurements
made from them.

| File | Content | Source |
|---|---|---|
| `cneos_2025-05-28.json`, `cneos_2025-06-29.json` | Fireball list in earlier versions | Internet Archive copies of the [CNEOS fireball list](https://cneos.jpl.nasa.gov/fireballs/), NASA/JPL |
| `cneos_2026-12-24.json` | Fireball list on 24 December 2026 | [CNEOS](https://cneos.jpl.nasa.gov/fireballs/), NASA/JPL |
| `glm_goes19_2025-04-28_150100.nc`, `glm_goes19_2025-04-28_150120.nc` | Light recorded by the lightning mapper on GOES-19 from 15:01:00 to 15:01:40 UT | [NOAA](https://registry.opendata.aws/noaa-goes), files named below |
| `clouds_goes19_2025-04-28_1500.npz` | Infrared temperature (band 13) and reflectance in the band for high clouds (band 4) around the flash at 15:00 UT | cut from two NOAA files named below |
| `listed_positions.csv` | 170 views of other fireballs: longest unbroken glow at the listed position and, for each flash, its position as recorded, the time of its brightest moment and the light received | measured from the lightning mapper files in the same archive |
| `mirrored_positions.csv` | 419 views of positions with changed letters: longest unbroken glow | same |
| `control_positions.csv` | 3676 time windows of 10 s, at the listed times (`listed time`) or one to three hours before or after them (`other hour`): number of positions tried, number of flashes, longest unbroken glow | same |
| `nasa_glm_fireballs.csv` | 11,611 fireballs seen by the lightning mappers: time, position, confidence, other sources | five columns of [NASA's list](https://neo-bolide.ndc.nasa.gov/) |
| `nasa_glm_record_2025-04-28.json` | The record of this event in that list, twelve fields | [the record](https://neo-bolide.ndc.nasa.gov/#/eventdetail/68142e608905d8d2a08bdc90) |
| `infrasound_search.csv` | Search for infrasound from the listed position, from Patagonia and, at Shannon only, from three stronger fireballs: strongest signal from the expected direction for each station and frequency band | measured from recordings of [EarthScope](https://service.earthscope.org/), networks AU and IM |
| `infrasound_shannon_2025-04-28.csv` | The signal at Shannon at 18:58:36 UT and the 26 stronger packets of that day between 0.35 and 0.70 Hz, from any direction | same |
| `coastline.npz` | Coastlines for the maps | [Natural Earth](https://www.naturalearthdata.com/), public domain |

NOAA's names of the two lightning mapper files and of the two cloud files (bands
13 and 4) are

- `OR_GLM-L2-LCFA_G19_s20251181501000_e20251181501200_c20251181501218.nc`
- `OR_GLM-L2-LCFA_G19_s20251181501200_e20251181501400_c20251181501413.nc`
- `OR_ABI-L2-CMIPF-M6C13_G19_s20251181500208_e20251181509527_c20251181509583.nc`
- `OR_ABI-L2-CMIPF-M6C04_G19_s20251181500208_e20251181509516_c20251181509572.nc`

In the tables `goes` is the number of the satellite. Times are UT, latitudes are
negative in the south and longitudes negative in the west. The lightning mapper
files until October 2018 give the times of the groups in milliseconds, the later
ones in seconds. In the windows `other hour` a glow was measured only where at
least 41 groups lie within 150 km, because fewer cannot make a glow of 0.25 s.


`infrasound_search.csv` gives the strongest signal in the time when sound from
the place would arrive at a mean speed of 0.27 to 0.34 km/s, and the strongest
signal of the whole day. Both come from within 7.5 degrees of the expected
direction. A signal is measured by the F ratio, which compares the power common
to all sensors of a station with the rest, in windows of 12 periods moved by a
quarter of their length and in steps of 3 degrees. `stronger_packets` counts the
packets of the whole day that are stronger than this signal, from any direction,
where windows less than 30 s apart belong to one packet. The stations are I03AU
in Antarctica, I04AU at Shannon in Australia, I06AU and I52GB on islands of the
Indian Ocean, and I49GB on Tristan da Cunha. One of the eight sensors at Shannon
(I04H8) was about eight times too weak on 28 April 2025.

## Details of the measurements

These steps are not all in the paper, but they affect the numbers.

**Views.** GOES-16 and GOES-19 stand at 75.2 degrees west, GOES-17 at 137.2 and
GOES-18 at 137.0 degrees west. We counted views of GOES-16 from 18 December 2017
to 7 April 2025, of GOES-17 from 1 December 2018 to 4 January 2023, of GOES-18
from 1 October 2022 on and of GOES-19 from 7 April 2025 on.

**Flashes.** All groups of an unbroken glow lie within 30 km of its first group.
The light received and the time of the brightest moment are those of all groups
within 40 km of the position given, from 2 s before the glow to 2 s after it.
The limit of 0.25 s was set with the last 28 views before 2022 of fireballs of
at least 0.1 kt.

## Terms and acknowledgements

The files keep the terms of their providers. None of the providers has reviewed
or approved this work.

- **CNEOS, NASA/JPL.** Data of U.S. Government sensors, published by NASA/JPL's
  Center for Near Earth Object Studies (https://cneos.jpl.nasa.gov/fireballs/,
  retrieved on 2026-12-24), in the public domain. Older versions of the list
  are copies in the Wayback Machine of the Internet Archive.
- **NOAA.** "NOAA Geostationary Operational Environmental Satellites (GOES) 16,
  17, 18 & 19 was accessed on 2026-12-24 from
  https://registry.opendata.aws/noaa-goes." NOAA's data are open and may be used
  as desired. A standard line in the header of the two mapper files restricts
  access to approved users, but NOAA offers these files to everybody. The cloud
  extract and the measured tables are not original NOAA data.
- **NASA's list of fireballs seen by the lightning mappers.** "This research has
  made use of the neo-bolide.ndc.nasa.gov website, which was developed and
  operated by NASA's Asteroid Threat Assessment Project thanks to funding from
  NASA's Planetary Defense Coordination Office."
- **EarthScope.** "Data were accessed from the NSF NGF data archive operated by
  EarthScope Consortium (NSF award 2435260)." Network AU, Australian National
  Seismograph Network Data Collection, Geoscience Australia,
  [doi:10.26186/144675](https://doi.org/10.26186/144675), and network IM,
  International Miscellaneous Stations,
  [doi:10.7914/vefq-vh75](https://doi.org/10.7914/vefq-vh75), both
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The recordings are
  not included. The table holds measurements made from them.
- **Natural Earth.** Public domain.
