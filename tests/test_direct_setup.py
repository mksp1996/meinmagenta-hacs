"""Contract checks for the direct-only setup (no HA runtime required)."""
import ast
import json
from pathlib import Path
import unittest

COMPONENT = Path(__file__).resolve().parents[1] / "custom_components" / "meinmagenta"


class DirectSetupContract(unittest.TestCase):
    def test_setup_only_requests_name_and_interval(self):
        tree = ast.parse((COMPONENT / "config_flow.py").read_text())
        required = [
            node.args[0].id for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr == "Required" and node.args
            and isinstance(node.args[0], ast.Name)
        ]
        self.assertCountEqual(required, ["CONF_LABEL", "CONF_INTERVAL"])
        methods = [node.name for node in ast.walk(tree) if isinstance(node, ast.AsyncFunctionDef)]
        self.assertEqual(methods, ["async_step_user"])

    def test_every_translation_matches_direct_form(self):
        for file in [COMPONENT / "strings.json", *(COMPONENT / "translations").glob("*.json")]:
            with self.subTest(file=file.name):
                config = json.loads(file.read_text())["config"]
                self.assertEqual(set(config["step"]), {"user"})
                self.assertEqual(set(config["step"]["user"]["data"]), {"label", "interval"})
