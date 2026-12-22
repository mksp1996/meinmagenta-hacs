"""Contract checks for the no-bridge setup (without Home Assistant runtime)."""
import ast
import json
from pathlib import Path
import unittest

COMPONENT = Path(__file__).resolve().parents[1] / "custom_components" / "meinmagenta"


class DirectSetupContract(unittest.TestCase):
    def test_setup_only_requests_supported_sources(self):
        tree = ast.parse((COMPONENT / "config_flow.py").read_text())
        methods = [node.name for node in ast.walk(tree) if isinstance(node, ast.AsyncFunctionDef)]
        self.assertCountEqual(methods, ["async_step_user", "async_step_fixedline", "async_step_datapass"])
        definitions = {node.name: node for node in ast.walk(tree) if isinstance(node, ast.AsyncFunctionDef)}
        for name, fields in [("async_step_user",["CONF_SOURCE"]),
                             ("async_step_fixedline",["CONF_LABEL"]),
                             ("async_step_datapass",["CONF_LABEL","CONF_INTERVAL"])]:
            required = [node.args[0].id for node in ast.walk(definitions[name])
                        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                        and node.func.attr == "Required" and node.args and isinstance(node.args[0], ast.Name)]
            self.assertCountEqual(required, fields)

    def test_every_translation_matches_direct_form(self):
        for file in [COMPONENT / "strings.json", *(COMPONENT / "translations").glob("*.json")]:
            with self.subTest(file=file.name):
                d = json.loads(file.read_text())
                config = d["config"]
                self.assertEqual(set(config["step"]), {"user","fixedline","datapass"})
                self.assertEqual(set(config["step"]["user"]["data"]), {"source"})
                self.assertEqual(set(config["step"]["datapass"]["data"]), {"label", "interval"})
                self.assertEqual(set(d["entity"]["button"]), {"report_fault","fault_status","open_contracts","open_bills"})
                self.assertEqual(set(d["entity"]["binary_sensor"]), {"connection","telephony"})
