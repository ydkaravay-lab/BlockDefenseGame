from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
@dataclass
class DefenseRun:
    ts: str
    score: int
    duration_sec: float
    shots: int
@dataclass
class UserProfile:
    user_id: int
    runs: List[DefenseRun] = field(default_factory=list)
    shapes_meta: Optional[Dict[str, Any]] = None
    watch_records: bool = False
    screen_message_id: Optional[int] = None
    def best_run(self) -> Optional[DefenseRun]:
        if not self.runs:
            return None
        return max(self.runs, key=lambda r: (r.score, -r.shots, r.duration_sec))