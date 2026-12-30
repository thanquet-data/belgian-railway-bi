"""Lossless field readers and separate M1 source contracts."""

import codecs
import csv
import json
from decimal import Decimal
from pathlib import Path
from typing import Iterator

DAILY = """datdep train_no relation train_serv line_no_dep real_time_arr real_time_dep
planned_time_arr planned_time_dep delay_arr delay_dep relation_direction ptcar_lg_nm_nl
line_no_arr planned_date_arr planned_date_dep real_date_arr real_date_dep""".split()

# January 2025 prefix, including two fields absent from the published list.
HISTORICAL = """DATDEP TRAIN_NO RELATION TRAIN_SERV PTCAR_NO THOP1_COD LINE_NO_DEP REAL_TIME_ARR
REAL_TIME_DEP PLANNED_TIME_ARR PLANNED_TIME_DEP DELAY_ARR DELAY_DEP CIRC_TYP RELATION_DIRECTION
PTCAR_LG_NM_NL LINE_NO_ARR PLANNED_DATE_ARR PLANNED_DATE_DEP REAL_DATE_ARR REAL_DATE_DEP""".split()
NATIONAL = """jaar maand regelmaat tel reg min_rt regelmaatneutralisatie reg_neutr
tel_ytd reg_ytd regelmaat_ytd""".split()
POINTS = """geo_point_2d geo_shape ptcarid taftapcode symbolicname shortnamefrench
shortnamedutch longnamefrench longnamedutch commercialshortnamefrench commercialshortnamedutch
commercialmiddlenamefrench commercialmiddlenamedutch commerciallongnamefrench
commerciallongnamedutch classification class_en class_fr""".split()


def unique_object(pairs: list) -> dict:
    """Prevent the JSON decoder from silently overwriting duplicate keys."""
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return obj


def invalid_number(value: str) -> None:
    raise ValueError("Non-standard JSON number")


def read_json(path: Path) -> dict:
    """Read one bounded API response, preserving decimal precision."""
    obj = json.loads(path.read_bytes(), parse_float=Decimal, parse_constant=invalid_number,
                     object_pairs_hook=unique_object)
    if not isinstance(obj, dict):
        raise ValueError("Expected a JSON object")
    return obj


def check_columns(actual: list[str], expected: list[str]) -> None:
    if len(set(actual)) != len(actual):
        raise ValueError("Duplicate header")
    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    if missing or extra:
        raise ValueError(f"Incompatible columns: missing={missing}, extra={extra}")


def historical_columns(month: str) -> list[str]:
    """Canonical COPY order for the two reviewed header sets."""
    if month in ("2025-09", "2025-10", "2025-11", "2025-12"):
        return [*HISTORICAL, "OP1_COD"]
    if month > "2025-12":
        from .months import reviewed_header
        if reviewed_header(month) == 22:
            return [*HISTORICAL, "OP1_COD"]
    return HISTORICAL


def csv_records(path: Path, partial: bool, info: dict, month: str = "") -> Iterator[list[str]]:
    """Parse UTF-8 lines strictly. Drop an unproven final prefix record only."""
    info["incomplete_tail"] = False
    with path.open("rb") as stream:
        first = stream.readline()
        info["bom"] = first.startswith(codecs.BOM_UTF8)
        info["encoding"] = "utf-8-sig" if info["bom"] else "utf-8"
        header = first.decode(info["encoding"])
        if partial and not first.endswith(b"\n"):
            raise ValueError("Prefix lacks a complete CSV header")
        try:
            separator = csv.Sniffer().sniff(header, delimiters=";,\t|").delimiter
        except csv.Error as error:
            raise ValueError("Cannot determine CSV delimiter") from error
        info.update(delimiter=separator, quotechar='"', header_quoted='"' in header)
        try:
            columns = next(csv.reader([header], delimiter=separator, strict=True))
        except csv.Error as error:
            raise ValueError("Malformed CSV header") from error
        info["columns"] = columns
        check_columns(columns, historical_columns(month))

        def lines() -> Iterator[str]:
            # Never decode a cut-off multibyte character on the last physical line.
            for line in stream:
                if partial and not line.endswith(b"\n"):
                    info["incomplete_tail"] = True
                    return
                yield line.decode("utf-8")

        reader = csv.reader(lines(), delimiter=separator, strict=True)
        try:
            yield from reader
        except csv.Error as error:
            if partial and str(error) == "unexpected end of data":
                info["incomplete_tail"] = True
            else:
                raise ValueError(f"CSV syntax error near physical line {reader.line_num + 1}") from error
