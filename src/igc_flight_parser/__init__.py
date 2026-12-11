"""Parse IGC flight log files (paragliding, hang gliding, gliding) into pandas DataFrames."""

from .parser import (
    IGCParseError,
    parse_b_record,
    parse_file,
    parse_lines,
)

__all__ = ["IGCParseError", "parse_b_record", "parse_file", "parse_lines"]
__version__ = "0.1.0"
