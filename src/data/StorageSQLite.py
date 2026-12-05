import json
import sqlite3
from pathlib import Path
from types import SimpleNamespace

from src.models.Discipline import MAX_POINTS_PER_DISCIPLINE


class StorageSQLite:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self):
        with self._connect() as connection:
            connection.execute("PRAGMA foreign_keys = ON")
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS disciplines (
                    id INTEGER PRIMARY KEY,
                    position INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    code TEXT NOT NULL DEFAULT '',
                    max_points REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS assessments (
                    id INTEGER PRIMARY KEY,
                    discipline_id INTEGER NOT NULL REFERENCES disciplines(id) ON DELETE CASCADE,
                    position INTEGER NOT NULL,
                    assessment_type TEXT NOT NULL,
                    points REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS materials (
                    id INTEGER PRIMARY KEY,
                    discipline_id INTEGER NOT NULL REFERENCES disciplines(id) ON DELETE CASCADE,
                    position INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    path TEXT NOT NULL
                );
                """
            )
            legacy_disciplines = connection.execute(
                "SELECT id, max_points FROM disciplines WHERE max_points != ?",
                (MAX_POINTS_PER_DISCIPLINE,),
            ).fetchall()
            with connection:
                for discipline in legacy_disciplines:
                    old_maximum = float(discipline["max_points"])
                    if old_maximum > 0:
                        connection.execute(
                            """UPDATE assessments SET points = points * ?
                               WHERE discipline_id = ?""",
                            (MAX_POINTS_PER_DISCIPLINE / old_maximum, discipline["id"]),
                        )
                    connection.execute(
                        "UPDATE disciplines SET max_points = ? WHERE id = ?",
                        (MAX_POINTS_PER_DISCIPLINE, discipline["id"]),
                    )

    def load_data(self):
        with self._connect() as connection:
            disciplines = connection.execute(
                "SELECT id, name, code, max_points FROM disciplines ORDER BY position, id"
            ).fetchall()
            result = []
            for discipline in disciplines:
                assessments = connection.execute(
                    """SELECT assessment_type, points FROM assessments
                       WHERE discipline_id = ? ORDER BY position, id""",
                    (discipline["id"],),
                ).fetchall()
                materials = connection.execute(
                    """SELECT name, path FROM materials
                       WHERE discipline_id = ? ORDER BY position, id""",
                    (discipline["id"],),
                ).fetchall()
                result.append({
                    "name": discipline["name"],
                    "code": discipline["code"],
                    "max_points": discipline["max_points"],
                    "assessments": [
                        {"Type": row["assessment_type"], "points": row["points"]}
                        for row in assessments
                    ],
                    "materials": [dict(row) for row in materials],
                })
            return result

    def is_empty(self):
        with self._connect() as connection:
            return connection.execute("SELECT COUNT(*) FROM disciplines").fetchone()[0] == 0

    def save_data(self, disciplines):
        with self._connect() as connection:
            connection.execute("PRAGMA foreign_keys = ON")
            with connection:
                connection.execute("DELETE FROM assessments")
                connection.execute("DELETE FROM materials")
                connection.execute("DELETE FROM disciplines")
                for position, discipline in enumerate(disciplines):
                    cursor = connection.execute(
                        """INSERT INTO disciplines(position, name, code, max_points)
                           VALUES (?, ?, ?, ?)""",
                        (position, discipline.name, discipline.code, discipline.max_points),
                    )
                    discipline_id = cursor.lastrowid
                    connection.executemany(
                        """INSERT INTO assessments
                           (discipline_id, position, assessment_type, points)
                           VALUES (?, ?, ?, ?)""",
                        [
                            (discipline_id, index, item["Type"], item["points"])
                            for index, item in enumerate(discipline.points)
                        ],
                    )
                    connection.executemany(
                        """INSERT INTO materials(discipline_id, position, name, path)
                           VALUES (?, ?, ?, ?)""",
                        [
                            (discipline_id, index, item["name"], item["path"])
                            for index, item in enumerate(discipline.materials)
                        ],
                    )

    def import_json(self, path):
        source = Path(path)
        if not source.is_file() or not self.is_empty():
            return False
        with source.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            raise ValueError("O ficheiro JSON existente tem um formato inválido.")

        imported = []
        for item in data:
            old_maximum = float(item.get("max_points", MAX_POINTS_PER_DISCIPLINE))
            conversion = (
                MAX_POINTS_PER_DISCIPLINE / old_maximum if old_maximum > 0 else 1
            )
            discipline = SimpleNamespace(
                name=item["name"],
                code=item.get("code", ""),
                max_points=MAX_POINTS_PER_DISCIPLINE,
                points=[
                    {
                        "Type": assessment["Type"],
                        "points": float(assessment["points"]) * conversion,
                    }
                    for assessment in item.get("assessments", item.get("points", []))
                ],
                materials=item.get("materials", []),
            )
            imported.append(discipline)
        self.save_data(imported)
        return bool(imported)
