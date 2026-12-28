"""Read a saved scenario choice and random seed."""
import json
from pathlib import Path


def load_scenario(path, choices):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"Cannot read scenario {path}: {exc}") from exc

    if not isinstance(data, dict) or set(data) != {"scenario", "seed"}:
        raise ValueError("Expected a JSON object with exactly scenario and seed")
    name, seed = data["scenario"], data["seed"]
    if not isinstance(name, str) or name not in choices:
        raise ValueError("Choose a scenario from " + ", ".join(choices))
    if type(seed) is not int:
        raise ValueError("Seed must be an integer")
    return name, seed
