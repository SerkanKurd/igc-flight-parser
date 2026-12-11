from __future__ import annotations

import os
from typing import Iterable

import pandas as pd

COLUMNS = [
    "filename",
    "datetime",
    "pilot",
    "latitude",
    "longitude",
    "gps_altitude_m",
    "pressure_altitude_m",
]


class IGCParseError(ValueError):
    """Raised when an IGC file is missing data required to build a track."""


def parse_b_record(line: str) -> dict:
    """Parse one IGC ``B`` (fix) record.

    Layout: ``B HHMMSS DDMMmmmN DDDMMmmmE V PPPPP GGGGG``
    (time, latitude, longitude, validity, pressure altitude, GPS altitude).
    """
    time_utc = line[1:7]
    latitude_raw = line[7:15]
    longitude_raw = line[15:24]
    pressure_altitude = int(line[25:30])
    gps_altitude = int(line[30:35])

    hours = int(time_utc[:2])
    minutes = int(time_utc[2:4])
    seconds = int(time_utc[4:6])

    latitude = int(latitude_raw[:2]) + float(latitude_raw[2:7]) / 1000 / 60
    if latitude_raw[7] == "S":
        latitude *= -1

    longitude = int(longitude_raw[:3]) + float(longitude_raw[3:8]) / 1000 / 60
    if longitude_raw[8] == "W":
        longitude *= -1

    return {
        "time": f"{hours:02}:{minutes:02}:{seconds:02}",
        "latitude": latitude,
        "longitude": longitude,
        "gps_altitude_m": gps_altitude,
        "pressure_altitude_m": pressure_altitude,
    }


def _flight_date(lines: list[str]) -> str:
    for line in lines:
        if line.startswith("HFDTE"):
            digits = "".join(ch for ch in line if ch.isdigit())
            if len(digits) >= 6:
                return digits[:6]  # DDMMYY
    raise IGCParseError("No HFDTE (flight date) header found")


def _pilot_name(lines: list[str]) -> str | None:
    for line in lines:
        if line.startswith("H") and ("PILOT" in line or line[2:5] == "PLT"):
            if ":" in line:
                return line.split(":", 1)[1].strip() or None
    return None


def parse_lines(
    lines: Iterable[str],
    filename: str | None = None,
    log_interval: int = 1,
) -> pd.DataFrame:
    """Parse the lines of an IGC file into a DataFrame, one row per fix.

    ``log_interval`` keeps every n-th fix (1 keeps all of them).
    """
    lines = [line.rstrip("\r\n") for line in lines]
    date = _flight_date(lines)
    fixes = [parse_b_record(line) for line in lines if line.startswith("B")]
    if not fixes:
        raise IGCParseError("No B (fix) records found")

    df = pd.DataFrame(fixes)
    df["datetime"] = pd.to_datetime(date + " " + df["time"], format="%d%m%y %H:%M:%S")
    df["pilot"] = _pilot_name(lines)
    df["filename"] = filename
    df = df[COLUMNS].drop_duplicates(subset=["datetime"]).reset_index(drop=True)
    if log_interval > 1:
        df = df.iloc[::log_interval].reset_index(drop=True)
    return df


def parse_file(path: str | os.PathLike, log_interval: int = 1) -> pd.DataFrame:
    """Read an IGC file (UTF-8, falling back to ISO-8859-1) into a DataFrame.

    Columns: filename, datetime, pilot, latitude, longitude,
    gps_altitude_m, pressure_altitude_m.
    """
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.readlines()
    except UnicodeDecodeError:
        with open(path, encoding="ISO-8859-1") as f:
            lines = f.readlines()
    return parse_lines(lines, filename=os.path.basename(path), log_interval=log_interval)
