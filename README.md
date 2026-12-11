# igc-flight-parser

Parse [IGC](https://www.fai.org/page/igc-approved-flight-recorders) flight logs, as written by paragliding, hang gliding and gliding flight recorders, into a pandas DataFrame with one row per GPS fix.

## Install

```bash
pip install igc-flight-parser
```

## Usage

```python
from igc_flight_parser import parse_file

df = parse_file("2025-05-10-XCT-FBA-02.igc")          # every fix
df = parse_file("2025-05-10-XCT-FBA-02.igc", log_interval=5)  # every 5th fix
```

Columns:

| column | meaning |
| --- | --- |
| `filename` | file name without directory |
| `datetime` | UTC timestamp of the fix (date from the `HFDTE` header) |
| `pilot` | pilot name from the `HFPLT` header, or `None` |
| `latitude`, `longitude` | decimal degrees (south/west negative) |
| `pressure_altitude_m` | barometric altitude, metres |
| `gps_altitude_m` | GNSS altitude, metres |

Other functions:

- `parse_lines(lines, filename=None, log_interval=1)` parses lines you already have in memory.
- `parse_b_record(line)` parses a single `B` record into a dict.

Files without an `HFDTE` header or without any `B` records raise `IGCParseError`. Files that aren't UTF-8 are read as ISO-8859-1.

## License

MIT
