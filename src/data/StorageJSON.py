import json
from pathlib import Path


class StorageJSON:
    @staticmethod
    def save_data(path, disciplines):
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        data = [{
            "name": discipline.name,
            "code": discipline.code,
            "assessments": discipline.points,
            "max_points": discipline.max_points,
            "materials": discipline.materials,
        } for discipline in disciplines]
        with destination.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)

    @staticmethod
    def load_data(path):
        source = Path(path)
        if not source.exists():
            return []
        with source.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            raise ValueError("O ficheiro de dados tem um formato inválido.")
        return data
