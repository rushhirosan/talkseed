"""取得結果の保存。再取得しても日付キーで上書きし、重複加算しない。"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


class DataStore:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def path(self, *parts: str) -> Path:
        target = self.root.joinpath(*parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        return target

    def read_json(self, *parts: str, default: Any = None) -> Any:
        target = self.root.joinpath(*parts)
        if not target.exists():
            return default
        return json.loads(target.read_text(encoding="utf-8"))

    def write_json(self, payload: Any, *parts: str) -> Path:
        target = self.path(*parts)
        tmp = target.with_suffix(target.suffix + ".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        tmp.replace(target)
        return target

    def load_state(self) -> dict[str, Any]:
        return self.read_json("state.json", default={"ios": {}, "android": {}})

    def save_state(self, state: dict[str, Any]) -> None:
        self.write_json(state, "state.json")

    def persist_history_copy(self, as_of: str) -> None:
        """集計元データを日付付きで残し、Apple 側の 35 日削除後も比較できるようにする。"""
        ios = self.read_json("ios", "parsed.json")
        android = self.read_json("android", "parsed.json")
        if ios is not None:
            self.write_json(ios, "history", as_of, "ios-parsed.json")
        if android is not None:
            self.write_json(android, "history", as_of, "android-parsed.json")
        manifest = self.read_json("history", "manifest.json", default={"snapshots": []})
        snapshots = [item for item in manifest.get("snapshots", []) if item != as_of]
        snapshots.append(as_of)
        self.write_json({"snapshots": snapshots[-120:]}, "history", "manifest.json")
