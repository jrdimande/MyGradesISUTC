from math import isfinite

from src.models.Discipline import Discipline, MAX_POINTS_PER_DISCIPLINE


class DisciplineManager:
    def __init__(self):
        self.disciplines = []

    def add_discipline(self, name, max_points=MAX_POINTS_PER_DISCIPLINE, code=""):
        name = name.strip()
        code = code.strip()
        self._validate_discipline(name, max_points, code)
        discipline = Discipline(name, max_points, code)
        self.disciplines.append(discipline)
        return discipline

    def update_discipline(self, index, name, max_points=MAX_POINTS_PER_DISCIPLINE, code=""):
        if not 0 <= index < len(self.disciplines):
            raise IndexError("Cadeira não encontrada.")
        name = name.strip()
        code = code.strip()
        self._validate_discipline(name, max_points, code, exclude=index)
        discipline = self.disciplines[index]
        discipline.name = name
        discipline.code = code
        discipline.max_points = float(max_points)
        return discipline

    def remove_discipline(self, index):
        if not 0 <= index < len(self.disciplines):
            raise IndexError("Cadeira não encontrada.")
        return self.disciplines.pop(index)

    def rm_discipline(self, name):
        for index, discipline in enumerate(self.disciplines):
            if discipline.name == name:
                return self.remove_discipline(index)
        return None

    def _validate_discipline(self, name, max_points, code, exclude=None):
        if not name:
            raise ValueError("O nome da cadeira é obrigatório.")
        try:
            maximum = float(max_points)
        except (TypeError, ValueError) as error:
            raise ValueError("A pontuação máxima tem de ser um número.") from error
        if not isfinite(maximum) or maximum <= 0:
            raise ValueError("A pontuação máxima tem de ser maior que zero.")
        if maximum != MAX_POINTS_PER_DISCIPLINE:
            raise ValueError(
                f"Cada cadeira tem um máximo fixo de {MAX_POINTS_PER_DISCIPLINE} pontos."
            )
        for index, discipline in enumerate(self.disciplines):
            if index == exclude:
                continue
            if discipline.name.casefold() == name.casefold():
                raise ValueError("Já existe uma cadeira com esse nome.")
            if code and discipline.code and discipline.code.casefold() == code.casefold():
                raise ValueError("Já existe uma cadeira com esse código.")

    def ls_disciplines(self):
        return list(self.disciplines)
