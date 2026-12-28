import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.environment.scenario_loader import load_scenario
from src.environment.scenario_manager import ScenarioManager
from src.config import OBSTACLE

ROOT = Path(__file__).resolve().parents[1]
CHOICES = tuple(ScenarioManager.DENSITIES)


class TestScenarioLoader(unittest.TestCase):
    def test_examples(self):
        for name, count in (("easy", 40), ("medium", 80), ("hard", 120)):
            preset = ROOT / "scenarios" / (name + ".json")
            args = load_scenario(preset, CHOICES)
            self.assertEqual(args, (name, 42))
            grid = ScenarioManager.create(*args)
            self.assertEqual(sum(row.count(OBSTACLE) for row in grid.grid), count)

    def test_invalid_input(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "missing.json"
            with self.assertRaises(ValueError):
                load_scenario(path, CHOICES)
            for raw in ('{', '[]', '{}', '{"scenario":"bad","seed":1}',
                        '{"scenario":"hard","seed":true}',
                        '{"scenario":"hard","seed":42,"extra":1}'):
                path.write_text(raw, encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_scenario(path, CHOICES)

    def test_utf8_bom(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "custom.json"
            path.write_text('{"scenario":"medium","seed":71}', encoding="utf-8-sig")
            self.assertEqual(load_scenario(path, CHOICES), ("medium", 71))

    def test_conflicting_options(self):
        from main import create_app
        for flag, value in (("--seed", "7"), ("--scenario", "open"),
                            ("--map-id", "01_open")):
            with self.assertRaises(SystemExit) as exc:
                create_app(["--scenario-file", str(ROOT / "scenarios/easy.json"),
                            flag, value])
            self.assertEqual(exc.exception.code, 2)
