"""Write deterministic match inputs shared by demos and tests."""

import json
from pathlib import Path


SCENARIOS = [{"seed": 13, "turns": 48}, {"seed": 1, "turns": 48}, {"seed": 4, "turns": 1}]


if __name__ == "__main__":
    Path(__file__).with_name("scenarios.json").write_text(
        json.dumps(SCENARIOS, indent=2) + "\n", encoding="utf-8"
    )
