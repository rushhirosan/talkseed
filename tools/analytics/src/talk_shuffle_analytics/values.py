"""指標値と、欠損・遅延・プライバシー閾値・実測ゼロの区別。"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Iterable, Literal

Status = Literal[
    "observed",
    "zero",
    "missing",
    "delayed",
    "privacy_threshold",
    "unavailable",
]


@dataclass(frozen=True)
class MetricValue:
    value: float | int | None
    status: Status
    note: str | None = None

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        if payload["note"] is None:
            payload.pop("note")
        return payload


def observed(value: float | int, note: str | None = None) -> MetricValue:
    if value == 0:
        return MetricValue(0, "zero", note)
    return MetricValue(value, "observed", note)


def missing(note: str | None = None) -> MetricValue:
    return MetricValue(None, "missing", note)


def delayed(note: str | None = None) -> MetricValue:
    return MetricValue(None, "delayed", note)


def privacy(note: str | None = None) -> MetricValue:
    return MetricValue(None, "privacy_threshold", note)


def unavailable(note: str | None = None) -> MetricValue:
    return MetricValue(None, "unavailable", note)


def parse_number(raw: Any) -> MetricValue:
    """空欄はプライバシー抑制の可能性、0 は実測ゼロとして扱う。"""
    if raw is None:
        return missing("値がありません")
    text = str(raw).strip()
    if text == "":
        return privacy("空欄のため、プライバシー閾値による抑制の可能性があります")
    if text.lower() in {"other", "n/a", "na", "-", "null"}:
        return privacy("閾値未満のため Other / 非表示になっています")
    try:
        if "." in text:
            number: float | int = float(text.replace(",", ""))
        else:
            number = int(text.replace(",", ""))
    except ValueError:
        return missing(f"数値として解釈できません: {text}")
    return observed(number)


def add_values(values: Iterable[MetricValue]) -> MetricValue:
    items = list(values)
    if not items:
        return missing("加算対象がありません")
    statuses = {item.status for item in items}
    numeric = [item.value for item in items if item.value is not None]
    if not numeric:
        if statuses == {"privacy_threshold"}:
            return privacy("すべての内訳がプライバシー閾値です")
        if "delayed" in statuses and statuses <= {"delayed", "missing", "privacy_threshold"}:
            return delayed("確定前または未掲載です")
        if statuses <= {"unavailable"}:
            return unavailable()
        return missing("加算できる実測値がありません")
    total = sum(numeric)
    notes = []
    if "privacy_threshold" in statuses:
        notes.append("一部内訳がプライバシー閾値のため、合計は下限値です")
    if "missing" in statuses:
        notes.append("一部内訳が欠損しています")
    if "delayed" in statuses:
        notes.append("一部内訳が遅延中です")
    return observed(total, "。".join(notes) if notes else None)


def ratio(numerator: MetricValue, denominator: MetricValue) -> MetricValue:
    if numerator.status in {"missing", "delayed", "unavailable", "privacy_threshold"}:
        return MetricValue(None, numerator.status, numerator.note)
    if denominator.status in {"missing", "delayed", "unavailable", "privacy_threshold"}:
        return MetricValue(None, denominator.status, denominator.note)
    if denominator.value in (None, 0):
        if numerator.status == "zero":
            return MetricValue(None, "zero", "分母が 0 のため転換率は算出できません")
        return missing("分母が 0 のため転換率は算出できません")
    value = float(numerator.value or 0) / float(denominator.value)
    return observed(round(value, 6))


def compare(current: MetricValue, previous: MetricValue) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "current": current.to_dict(),
        "previous": previous.to_dict(),
        "delta": None,
        "delta_ratio": None,
        "comparable": False,
    }
    if current.value is None or previous.value is None:
        payload["reason"] = "欠損・遅延・プライバシー閾値のため比較できません"
        return payload
    delta = current.value - previous.value
    payload["delta"] = delta
    payload["comparable"] = True
    if previous.value == 0:
        payload["delta_ratio"] = None if current.value == 0 else None
        payload["reason"] = "前期が 0 のため比率は算出していません"
    else:
        payload["delta_ratio"] = round(delta / previous.value, 6)
    return payload
