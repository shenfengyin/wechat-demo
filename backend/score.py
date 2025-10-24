class ScoreCalculator:
    def __init__(self, edu_map=None, title_map=None):
        # 可按公司规则调整
        self.edu_map = edu_map or {"doctor": 10, "master": 7, "bachelor": 5, "other": 2}
        self.title_map = title_map or {"senior": 8, "intermediate": 5, "junior": 2}

    def calc(self, edu, titles, extra_points=0):
        if not edu:
            edu = "other"
        edu_score = self.edu_map.get(edu.lower(), self.edu_map["other"])
        title_score = 0
        for t in titles:
            if not t:
                continue
            title_score += self.title_map.get(t.lower(), 0)
        total = edu_score + title_score + float(extra_points or 0)
        return {
            "total_score": total,
            "edu_score": edu_score,
            "title_score": title_score,
            "extra_points": float(extra_points or 0),
        }
