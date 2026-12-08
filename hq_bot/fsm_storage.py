import json
from pathlib import Path
from typing import Any, Dict, Optional
from aiogram.fsm.state import State
from aiogram.fsm.storage.base import BaseStorage, StorageKey
class JsonFSMStorage(BaseStorage):
    def __init__(self, dir_path: Path):
        self.dir_path = Path(dir_path)
        self.dir_path.mkdir(parents=True, exist_ok=True)
    def _path(self, key: StorageKey) -> Path:
        fname = f"{key.bot_id}_{key.chat_id}_{key.user_id}.json"
        return self.dir_path / fname
    def _read(self, key: StorageKey) -> Dict[str, Any]:
        p = self._path(key)
        if not p.exists():
            return {"state": None, "data": {}}
        return json.loads(p.read_text(encoding="utf-8"))
    def _write(self, key: StorageKey, payload: Dict[str, Any]) -> None:
        p = self._path(key)
        p.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    async def close(self) -> None:
        return
    async def get_state(self, key: StorageKey) -> Optional[str]:
        return self._read(key).get("state")
    async def set_state(self, key: StorageKey, state=None) -> None:
        payload = self._read(key)
        payload["state"] = state.state if isinstance(state, State) else state
        self._write(key, payload)
    async def get_data(self, key: StorageKey) -> Dict[str, Any]:
        return dict(self._read(key).get("data") or {})
    async def set_data(self, key: StorageKey, data: Dict[str, Any]) -> None:
        payload = self._read(key)
        payload["data"] = data
        self._write(key, payload)
    async def update_data(self, key: StorageKey, data: Dict[str, Any]) -> Dict[str, Any]:
        payload = self._read(key)
        cur = payload.get("data") or {}
        cur.update(data)
        payload["data"] = cur
        self._write(key, payload)
        return cur
    async def clear(self, key: StorageKey) -> None:
        self._write(key, {"state": None, "data": {}})