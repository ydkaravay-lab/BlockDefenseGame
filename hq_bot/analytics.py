from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
from .models import DefenseRun, UserProfile
from .repo import JsonRepo
@dataclass(frozen=True)
class PlayerStats:
    games: int
    best_score: int
    best_shots: int
    avg_score: float
    total_shots: int
    total_time: float
class AnalyticsService:
    def __init__(self, repo: JsonRepo):
        self.repo = repo
    def stats_for(self, profile: UserProfile) -> Optional[PlayerStats]:
        if not profile.runs:
            return None
        games = len(profile.runs)
        best = profile.best_run()
        avg_score = sum(r.score for r in profile.runs) / games
        total_shots = sum(r.shots for r in profile.runs)
        total_time = sum(r.duration_sec for r in profile.runs)
        return PlayerStats(
            games=games,
            best_score=best.score,
            best_shots=best.shots,
            avg_score=avg_score,
            total_shots=total_shots,
            total_time=total_time,
        )
    def leaderboard(self, limit: int = 10) -> List[Tuple[int, DefenseRun]]:
        # (user_id, best_run)
        entries: List[Tuple[int, DefenseRun]] = []
        for uid in self.repo.list_user_ids():
            prof = self.repo.load_user(uid)
            best = prof.best_run()
            if best:
                entries.append((uid, best))
        entries.sort(key=lambda x: (-x[1].score, x[1].shots, -x[1].duration_sec))
        return entries[:limit]
class AchievementsService:
    def get(self, profile: UserProfile) -> List[str]:
        a: List[str] = []
        if not profile.runs:
            return a
        best = profile.best_run()
        games = len(profile.runs)
        if best.score >= 50:
            a.append("Командир (50+ очков)")
        if best.score >= 100:
            a.append("Легенда обороны (100+ очков)")
        if best.shots <= 5:
            a.append("Снайпер (<= 5 выстрелов в лучшей сессии)")
        if games >= 10:
            a.append("Ветеран (10+ сессий)")
        if any(r.duration_sec >= 120 for r in profile.runs):
            a.append("Долгая смена (120+ секунд)")
        return a