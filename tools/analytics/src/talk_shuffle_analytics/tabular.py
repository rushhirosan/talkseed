"""gzip / UTF-16 CSV / TSV を辞書の行に変換する。"""

from __future__ import annotations

import csv
import gzip
import io
import zipfile
from typing import Iterable


def decode_table_bytes(payload: bytes) -> str:
    data = payload
    if data.startswith(b"\x1f\x8b"):
        data = gzip.decompress(data)
    elif data.startswith(b"PK"):
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            names = [name for name in archive.namelist() if not name.endswith("/")]
            if not names:
                return ""
            data = archive.read(names[0])
            if data.startswith(b"\x1f\x8b"):
                data = gzip.decompress(data)
    if data.startswith(b"\xff\xfe") or data.startswith(b"\xfe\xff"):
        return data.decode("utf-16")
    if data.startswith(b"\xef\xbb\xbf"):
        return data.decode("utf-8-sig")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("utf-16")


def parse_table(payload: bytes) -> list[dict[str, str]]:
    text = decode_table_bytes(payload)
    if not text.strip():
        return []
    sample = text[:4096]
    dialect = csv.excel_tab if sample.count("\t") >= sample.count(",") else csv.excel
    reader = csv.DictReader(io.StringIO(text), dialect=dialect)
    rows: list[dict[str, str]] = []
    for raw in reader:
        row = {(key or "").strip(): (value or "").strip() for key, value in raw.items()}
        if any(row.values()):
            rows.append(row)
    return rows


def column(row: dict[str, str], *names: str) -> str:
    lowered = {key.lower(): value for key, value in row.items()}
    for name in names:
        if name in row and row[name] != "":
            return row[name]
        value = lowered.get(name.lower())
        if value:
            return value
    for name in names:
        if name in row:
            return row[name]
        value = lowered.get(name.lower())
        if value is not None:
            return value
    return ""


def months_covering(dates: Iterable[str]) -> list[str]:
    months = sorted({item[:7].replace("-", "") for item in dates})
    return months
