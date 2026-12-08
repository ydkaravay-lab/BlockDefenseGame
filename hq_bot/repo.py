import json
from dataclasses import asdict
from pathlib import Path
from typing import Dict, List, Optional
from .models import UserProfile, DefenseRun
class JsonRepo:
    def __init__(self, data_dir: Path):
        self.data_dir = Path(data_dir)
        self.users_dir = self.data_dir / "users"
        self.users_dir.mkdir(parents=True, exist_ok=True)
        self.index_path = self.data_dir / "index.json"
        if not self.index_path.exists():
            self.index_path.write_text(json.dumps({
                "user_ids": [],
                "record": {"best_score": 0, "best_user_id": None}
            }, ensure_ascii=False), encoding="utf-8")
    def _read_index(self) -> Dict:
        return json.loads(self.index_path.read_text(encoding="utf-8"))
    def _write_index(self, data: Dict) -> None:
        self.index_path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    def _user_path(self, user_id: int) -> Path:
        return self.users_dir / f"{user_id}.json"
    def load_user(self, user_id: int) -> UserProfile:
        idx = self._read_index()
        if user_id not in idx["user_ids"]:
            idx["user_ids"].append(user_id)
            self._write_index(idx)
        p = self._user_path(user_id)
        if not p.exists():
            prof = UserProfile(user_id=user_id)
            self.save_user(prof)
            return prof
        raw = json.loads(p.read_text(encoding="utf-8"))
        runs = [DefenseRun(**r) for r in raw.get("runs", [])]
        return UserProfile(
            user_id=user_id,
            runs=runs,
            shapes_meta=raw.get("shapes_meta"),
            watch_records=bool(raw.get("watch_records", False)),
            screen_message_id=raw.get("screen_message_id"),
        )
    def save_user(self, profile: UserProfile) -> None:
        p = self._user_path(profile.user_id)
        payload = {
            "user_id": profile.user_id,
            "runs": [asdict(r) for r in profile.runs],
            "shapes_meta": profile.shapes_meta,
            "watch_records": profile.watch_records,
            "screen_message_id": profile.screen_message_id,
        }
        p.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    def list_user_ids(self) -> List[int]:
        return self._read_index().get("user_ids", [])
    def get_record(self) -> Dict:
        return self._read_index().get("record", {"best_score": 0, "best_user_id": None})
    def update_record_if_needed(self, best_score: int, best_user_id: int) -> bool:
        idx = self._read_index()
        rec = idx.get("record", {"best_score": 0, "best_user_id": None})
        if best_score > int(rec.get("best_score", 0)):
            idx["record"] = {"best_score": int(best_score), "best_user_id": int(best_user_id)}
            self._write_index(idx)
            return True
        return False