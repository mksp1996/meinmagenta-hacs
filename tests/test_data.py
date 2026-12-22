"""Unit tests without a live Telekom account or installed Home Assistant."""
import importlib
import json
from pathlib import Path
import sys
import types
import unittest

ROOT = Path(__file__).resolve().parents[1]
# Use real pure-Python modules without importing HA-facing __init__.py.
package = types.ModuleType("meinmagenta")
package.__path__ = [str(ROOT / "custom_components" / "meinmagenta")]
sys.modules["meinmagenta"] = package
model = importlib.import_module("meinmagenta.model")
datapass = importlib.import_module("meinmagenta.datapass")

class TestData(unittest.TestCase):
    def sample(self):
        return json.loads((ROOT / "examples/account.sample.json").read_text())

    def test_account_multiple_contracts(self):
        account = model.parse_snapshot(self.sample())
        mobile, fixed = account.contracts
        self.assertEqual(mobile.used_gb, 17.5)
        self.assertEqual(mobile.remaining_percent, 65)
        self.assertEqual(mobile.available_gifts, 1)
        self.assertEqual(mobile.invoice_amount_eur, 29.95)
        self.assertEqual(fixed.monthly_price_eur, 39.95)
        self.assertIsNone(fixed.remaining_gb)
        self.assertIsNone(fixed.available_gifts)
        self.assertIsNotNone(account.source_updated_at.tzinfo)

    def test_no_fake_zero(self):
        c = model.parse_snapshot({"schema_version":1,"contracts":[{"id":"a","label":"A"}]}).contracts[0]
        self.assertIsNone(c.used_gb)
        self.assertIsNone(c.remaining_percent)
        self.assertIsNone(c.invoice_amount_eur)

    def test_reject_duplicate_contract(self):
        example = self.sample()
        example["contracts"].append(example["contracts"][0])
        with self.assertRaises(model.DataError):
            model.parse_snapshot(example)

    def test_reject_bad_quantities(self):
        for bad in [True, -3, float("nan"), "12", 200]:
            with self.subTest(bad=bad):
                example = self.sample()
                example["contracts"][0]["remaining_gb"] = bad
                with self.assertRaises(model.DataError):
                    model.parse_snapshot(example)

    def test_reject_bad_dates(self):
        ex = self.sample()
        ex["contracts"][0]["contract_end"] = "33.12.2026"
        with self.assertRaises(model.DataError):
            model.parse_snapshot(ex)

    def test_html_fields(self):
        html = """<html><title>Datennutzung - MagentaMobil Beispiel</title><body>
        <div>Ihr Datenvolumen</div><div class="remaining-volume-value"><b>32,5</b></div>
        <span class="remaining-volume-unit">GB</span><span class="start-volume">50 GB</span>
        <div class="days">2 Tage</div><div class="hours">1 Std.</div>
        <div class="mins">3</div><div class="secs">4</div>
        <div class="last-update">Aktualisiert 22.12.2026 um 10:00 Uhr</div></body></html>"""
        account = datapass.parse_html(html, "SIM")
        c = account.contracts[0]
        self.assertEqual(c.used_gb, 17.5)
        self.assertEqual(c.remaining_percent, 65)
        self.assertEqual(c.remaining_seconds, 176584)
        self.assertEqual(c.tariff, "MagentaMobil Beispiel")
        self.assertEqual(account.source_updated_at.utcoffset().total_seconds(), 3600)

    def test_html_mb_to_gib(self):
        html = '<div>Ihr Datenvolumen</div><span class="remaining-volume-value">512 MB</span><span class="start-volume">2 GB</span>'
        c = datapass.parse_html(html, "SIM").contracts[0]
        self.assertEqual(c.remaining_gb, 0.5)
        self.assertEqual(c.used_gb, 1.5)
        self.assertIsNone(c.remaining_seconds)

    def test_html_visible_ratio(self):
        account = datapass.parse_html('<main>Ihr Datenvolumen <div>49,5 / 50 GB</div></main>', "SIM")
        self.assertEqual(account.contracts[0].remaining_gb, 49.5)

    def test_html_login_rejected(self):
        with self.assertRaises(model.DataError):
            datapass.parse_html("<html>Bitte per SMS im Mobilfunknetz anmelden</html>", "SIM")

    def test_html_script_not_data(self):
        with self.assertRaises(model.DataError):
            datapass.parse_html("<script>Ihr Datenvolumen 10 / 20 GB</script>", "SIM")

    def test_legacy_bytes(self):
        c = datapass.parse_legacy({"initialVolume": 20 * 1024**3, "usedVolume": 5 * 1024**3, "passName":"Beispiel"}, "SIM").contracts[0]
        self.assertEqual(c.remaining_gb, 15)
        self.assertEqual(c.used_gb, 5)

    def test_legacy_error(self):
        with self.assertRaises(model.DataError):
            datapass.parse_legacy({"sessionState": 1}, "SIM")

    def test_zero_allowed(self):
        c = model.parse_snapshot({"schema_version":1,"contracts":[{"id":"a","label":"A","total_gb":10,"remaining_gb":0,"available_gifts":0}]}).contracts[0]
        self.assertEqual(c.remaining_percent,0)
        self.assertEqual(c.available_gifts,0)

    def test_schema_version_required(self):
        with self.assertRaises(model.DataError):
            model.parse_snapshot({"contracts": []})

if __name__ == "__main__":
    unittest.main()
