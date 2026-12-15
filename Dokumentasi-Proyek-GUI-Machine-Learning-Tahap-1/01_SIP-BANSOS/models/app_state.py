from dataclasses import dataclass, field
import pandas as pd
from models.criteria import DEFAULT_WEIGHTS, DEFAULT_TYPES
from services.rubrics import DEFAULT_CATEGORY_SCORES

@dataclass
class AppState:
    alternatives: pd.DataFrame = field(default_factory=pd.DataFrame)
    source_name: str = "Data dummy"
    weights: dict = field(default_factory=lambda: DEFAULT_WEIGHTS.copy())
    types: dict = field(default_factory=lambda: DEFAULT_TYPES.copy())
    category_scores: dict = field(default_factory=lambda: {k: v.copy() for k, v in DEFAULT_CATEGORY_SCORES.items()})
    result: pd.DataFrame = field(default_factory=pd.DataFrame)
    score_matrix: pd.DataFrame = field(default_factory=pd.DataFrame)
    last_error: str = ""

    def restore_config(self, config: dict | None):
        if not config:
            return
        self.weights.update(config.get("weights", {}))
        self.types.update(config.get("types", {}))
        for key, mapping in config.get("category_scores", {}).items():
            self.category_scores.setdefault(key, {}).update(mapping)

    def serialize_config(self):
        return {"weights": self.weights, "types": self.types, "category_scores": self.category_scores}
