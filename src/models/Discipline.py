from math import isfinite


MAX_POINTS_PER_DISCIPLINE = 800


class Discipline:
    def __init__(
        self, name, max_points=MAX_POINTS_PER_DISCIPLINE, code="",
        assessments=None, materials=None,
    ):
        self.name = name.strip()
        self.code = code.strip()
        if not isfinite(float(max_points)) or float(max_points) <= 0:
            raise ValueError("A pontuação máxima tem de ser maior que zero.")
        self.max_points = MAX_POINTS_PER_DISCIPLINE
        self.points = []
        self.materials = list(materials or [])

        for assessment in assessments or []:
            self.add_points(assessment["Type"], assessment["points"])

    @property
    def accumulated_pts(self):
        total = sum(assessment["points"] for assessment in self.points)
        return min(MAX_POINTS_PER_DISCIPLINE, max(0, total))

    def add_points(self, assessment_type, points):
        assessment_type = assessment_type.strip()
        points = float(points)
        if not assessment_type:
            raise ValueError("O tipo de avaliação não pode estar vazio.")
        if not isfinite(points) or points < 0:
            raise ValueError("A pontuação tem de ser um número finito não negativo.")
        self.points.append({"Type": assessment_type, "points": points})

    def update_points(self, index, assessment_type, points):
        if not 0 <= index < len(self.points):
            raise IndexError("Avaliação não encontrada.")
        assessment_type = assessment_type.strip()
        points = float(points)
        if not assessment_type:
            raise ValueError("O tipo de avaliação não pode estar vazio.")
        if not isfinite(points) or points < 0:
            raise ValueError("A pontuação tem de ser um número finito não negativo.")
        self.points[index] = {"Type": assessment_type, "points": points}

    def remove_points(self, index):
        if not 0 <= index < len(self.points):
            raise IndexError("Avaliação não encontrada.")
        del self.points[index]

    def calculate_provisional_pts(self):
        score = (self.accumulated_pts / MAX_POINTS_PER_DISCIPLINE) * 20
        return round(min(20, max(0, score)))

    def calculate_min_missing_pts(self):
        return max(0, (self.max_points / 2) - self.accumulated_pts)
