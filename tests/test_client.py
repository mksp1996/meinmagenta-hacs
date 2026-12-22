import importlib
import sys
import types
from pathlib import Path
import unittest
from unittest.mock import Mock, AsyncMock

if "meinmagenta" not in sys.modules:
    package=types.ModuleType("meinmagenta")
    package.__path__=[str(Path(__file__).resolve().parents[1]/"custom_components"/"meinmagenta")]
    sys.modules["meinmagenta"]=package
client=importlib.import_module("meinmagenta.client")

class RedirectTests(unittest.TestCase):
    def test_same_host(self):
        self.assertEqual(client.datapass_redirect("https://pass.telekom.de/home","/"),"https://pass.telekom.de/")
    def test_reject_external_and_credentials(self):
        for url in ["https://evil.example/","http://pass.telekom.de/","https://pass.telekom.de.evil.example/","https://u@pass.telekom.de/","https://pass.telekom.de:444/","/home?token=1"]:
            with self.subTest(url=url), self.assertRaises((client.ConnectionError,ValueError)):
                client.datapass_redirect("https://pass.telekom.de/home",url)

class SourceTests(unittest.IsolatedAsyncioTestCase):
    async def test_no_fallback_after_rate_limit(self):
        source=client.Client(Mock(),"datapass","SIM")
        source._get=AsyncMock(side_effect=client.RateLimited())
        with self.assertRaises(client.RateLimited):
            await source.fetch()
        source._get.assert_awaited_once()
    async def test_no_fallback_after_access_error(self):
        source=client.Client(Mock(),"datapass","SIM")
        source._get=AsyncMock(side_effect=client.AccessRequired())
        with self.assertRaises(client.AccessRequired):
            await source.fetch()
        source._get.assert_awaited_once()
