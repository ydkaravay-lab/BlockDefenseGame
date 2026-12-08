from typing import List, Optional, Tuple
from .models import UserProfile, DefenseRun
from .analytics import PlayerStats
def screen_home(profile: UserProfile) -> str:
    lines = [
        "Штаб обороны — аналитика «Тетрис-защита»",
        "",
        "Команды: /top /stats /achievements /upload /watch",
        "",
        f"Загружено сессий: {len(profile.runs)}",
    ]
    if profile.shapes_meta:
        lines.append(f"shapes.json: {profile.shapes_meta.get('shapes_count')} фигур")
    return "\n".join(lines)
def screen_top(entries: List[Tuple[int, DefenseRun]]) -> str:
    if not entries:
        return "Top пуст. Загрузите defense.log/CSV через /upload."
    lines = ["🏆 Top (score desc, shots asc)", ""]
    for i, (uid, run) in enumerate(entries, start=1):
        lines.append(f"{i}. user_id={uid} | score={run.score} | shots={run.shots} | time={run.duration_sec:.1f}s")
    return "\n".join(lines)
def screen_stats(stats: Optional[PlayerStats], profile: UserProfile) -> str:
    if not stats:
        return "📊 Stats: нет данных. Загрузите defense.log/CSV через /upload."
    best = profile.best_run()
    return "\n".join([
        "📊 Stats",
        f"Сессий: {stats.games}",
        f"Лучший score: {stats.best_score}",
        f"Выстрелов в лучшей: {stats.best_shots}",
        f"Средний score: {stats.avg_score:.1f}",
        f"Всего выстрелов: {stats.total_shots}",
        f"Общее время: {stats.total_time:.1f}s",
        "",
        f"Лучшая сессия: [{best.ts}] score={best.score}, shots={best.shots}, duration={best.duration_sec:.1f}s"
    ])
def screen_achievements(items: List[str]) -> str:
    if not items:
        return "🎖 Achievements: пока нет наград."
    return "🎖 Achievements:\n" + "\n".join([f"- {x}" for x in items])
def screen_watch(enabled: bool) -> str:
    return "👀 Watch:\n" + ("Уведомления о рекордах: ВКЛ" if enabled else "Уведомления о рекордах: ВЫКЛ")
def screen_upload_hint(file_type: str) -> str:
    return "\n".join([
        "⬆️ Upload",
        f"Ожидаю файл типа: {file_type}",
        "",
        "Пришлите документом в чат:",
        "- defense.log (текст)",
        "- shapes.json (JSON)",
        "- CSV (score,duration_sec,shots[,ts])",
    ])