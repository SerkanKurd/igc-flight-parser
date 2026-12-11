from pathlib import Path

import pandas as pd
import pytest

from igc_flight_parser import IGCParseError, parse_b_record, parse_file, parse_lines

SAMPLE = Path(__file__).parent / "data" / "sample.igc"


def test_parse_b_record():
    fix = parse_b_record("B1035003632340N02910171EA0100001050")
    assert fix["time"] == "10:35:00"
    assert fix["latitude"] == pytest.approx(36 + 32.340 / 60)
    assert fix["longitude"] == pytest.approx(29 + 10.171 / 60)
    assert fix["pressure_altitude_m"] == 1000
    assert fix["gps_altitude_m"] == 1050


def test_parse_file():
    df = parse_file(SAMPLE)
    assert len(df) == 3  # duplicate fix removed
    assert df["filename"].iloc[0] == "sample.igc"
    assert df["pilot"].iloc[0] == "Test Pilot"
    assert df["datetime"].iloc[0] == pd.Timestamp("2025-05-10 10:35:00")
    assert df["latitude"].iloc[2] < 0 and df["longitude"].iloc[2] < 0


def test_log_interval():
    assert len(parse_file(SAMPLE, log_interval=2)) == 2


def test_latin1_fallback(tmp_path):
    path = tmp_path / "latin1.igc"
    path.write_bytes(SAMPLE.read_bytes().replace(b"Test Pilot", "Şahin Öz".encode("cp1254")))
    assert len(parse_file(path)) == 3


def test_missing_date():
    with pytest.raises(IGCParseError):
        parse_lines(["B1035003632340N02910171EA0100001050"])


def test_no_fixes():
    with pytest.raises(IGCParseError):
        parse_lines(["HFDTE100525"])
