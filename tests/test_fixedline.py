"""Test local measurement interpretation without an installed HA instance."""
import importlib
import sys
import types
from pathlib import Path
import unittest

if "meinmagenta" not in sys.modules:
    package = types.ModuleType("meinmagenta")
    package.__path__ = [str(Path(__file__).resolve().parents[1]/"custom_components"/"meinmagenta")]
    sys.modules["meinmagenta"] = package
model = importlib.import_module("meinmagenta.fixedline_model")
const = importlib.import_module("meinmagenta.const")

class FixedlineTests(unittest.TestCase):
    def test_preserve_numeric_values(self):
        for source,value in [("0",0),("42.5",42.5),("-18.2",-18.2)]:
            self.assertEqual(model.numeric_value(source),value)
    def test_unknown_not_zero(self):
        for source in [None,"unknown","unavailable","NaN","inf","not numeric",True]:
            self.assertIsNone(model.numeric_value(source))
    def test_binary_does_not_infer_outage(self):
        self.assertIs(model.binary_value("on"),True)
        self.assertIs(model.binary_value("off"),False)
        for state in [None,"unknown","unavailable","connected"]:
            self.assertIsNone(model.binary_value(state))
    def test_entity_references(self):
        self.assertTrue(model.valid_entity_id("sensor.fritz_speed","sensor"))
        for ref in ["https://example.com","binary_sensor.connection","sensor.foo;evil",None]:
            self.assertFalse(model.valid_entity_id(ref,"sensor"))
    def test_self_service_links_are_official_https(self):
        from urllib.parse import urlparse
        for url in (const.TELEKOM_REPORT_URL,const.TELEKOM_STATUS_URL,const.TELEKOM_CONTRACTS_URL,const.TELEKOM_BILLING_URL):
            self.assertEqual(urlparse(url).scheme,"https")
            self.assertEqual(urlparse(url).hostname,"www.telekom.de")
