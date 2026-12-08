import csv
import json
import re
from dataclasses import asdict
from datetime import datetime
from typing import Any, Dict, List, Tuple
from .models import DefenseRun
class ParseError(ValueError):
    pass
DEFENSE_RE = re.compile(
    r"^\[(?P<ts>[\d\-:\s]+)\]\s+score=(?P<score>\d+)\s+duration=(?P<dur>[\d\.]+)s\s+shots=(?P<shots>\d+)\s*$"
)
class DefenseLogParser:
    def parse(self, text: str) -> List[DefenseRun]:
        runs: List[DefenseRun] = []
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            m = DEFENSE_RE.match(line)
            if not m:
                raise ParseError(f"Неверная строка defense.log: {line}")
            runs.append(DefenseRun(
                ts=m.group("ts").strip(),
                score=int(m.group("score")),
                duration_sec=float(m.group("dur")),
                shots=int(m.group("shots")),
            ))
        if not runs:
            raise ParseError("defense.log пустой.")
        return runs
class ShapesJsonParser:
    def parse(self, text: str) -> Dict[str, Any]:
        data = json.loads(text)
        if not isinstance(data, list) or not data:
            raise ParseError("shapes.json должен быть непустым списком фигур.")
        def validate_mask(mask):
            if not isinstance(mask, list) or not mask:
                raise ParseError("mask должен быть непустым list[list[int]].")
            if not all(isinstance(row, list) and row for row in mask):
                raise ParseError("Каждая строка mask должна быть непустым list[int].")
            w = len(mask[0])
            if any(len(row) != w for row in mask):
                raise ParseError("mask должна быть прямоугольной.")
            ones = sum(v for row in mask for v in row if v in (0, 1))
            if any(v not in (0, 1) for row in mask for v in row):
                raise ParseError("mask должна содержать только 0/1.")
            if ones == 0:
                raise ParseError("mask должна содержать хотя бы одну 1.")
        for item in data:
            if not isinstance(item, dict):
                raise ParseError("Фигура должна быть объектом.")
            mask = item.get("mask")
            color = item.get("color")
            validate_mask(mask)
            if (not isinstance(color, list)) or len(color) != 3:
                raise ParseError("color должен быть [r,g,b].")
        return {"shapes_count": len(data), "names": [i.get("name") for i in data]}
class CsvRunsParser:
    def parse(self, text: str) -> List[DefenseRun]:
        reader = csv.DictReader(text.splitlines())
        if not reader.fieldnames:
            raise ParseError("CSV пустой или без заголовка.")
        need = {"score", "duration_sec", "shots"}
        if not need.issubset(set(h.strip() for h in reader.fieldnames)):
            raise ParseError("CSV должен содержать колонки: score,duration_sec,shots (+ опционально ts).")
        runs: List[DefenseRun] = []
        for row in reader:
            ts = row.get("ts") or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            runs.append(DefenseRun(
                ts=str(ts),
                score=int(row["score"]),
                duration_sec=float(row["duration_sec"]),
                shots=int(row["shots"]),
            ))
        if not runs:
            raise ParseError("CSV не содержит данных.")
        return runs