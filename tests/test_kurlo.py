import json
import re
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urlsplit

import yaml

from scripts.build_kurlo import ROOT, REST, WEB, HEADERS, build


class PublicWorkspaceTest(unittest.TestCase):
    def test_collection_matches_public_contract(self):
        spec = yaml.safe_load((ROOT / "openapi.yaml").read_text(encoding="utf-8"))
        search = json.loads((ROOT / "examples/search.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as directory:
            build(Path(directory))
            folder = Path(directory) / "workspaces/books/collections/public"
            order = yaml.safe_load((folder / "collection.yml").read_text())["requestOrder"]
            self.assertCountEqual(order, [p.stem for p in (folder / "requests").glob("*.yml")])
            for name in order:
                with self.subTest(name=name):
                    file = folder / "requests" / (name + ".yml")
                    req = yaml.safe_load(file.read_text(encoding="utf-8"))["request"]
                    self.assertEqual(req["id"], name)
                    headers = {row["key"]: row["value"] for row in req["headers"]}
                    if req["url"] == WEB:
                        self.assertEqual(req["method"], "POST")
                        self.assertEqual(headers, {"Content-Type": "application/json"})
                        self.assertEqual(json.loads(req["bodyContent"])["query"], search["query"])
                        continue
                    self.assertEqual(req["method"], "GET")
                    self.assertEqual(headers, HEADERS)
                    self.assertTrue(req["url"].startswith(REST + "/"))
                    path = urlsplit(req["url"][len(REST):]).path
                    matches = [op["get"] for pattern, op in spec["paths"].items()
                               if "get" in op and re.fullmatch(
                                   re.sub(r"{[^}]+}", "[^/]+", pattern), path)]
                    self.assertEqual(len(matches), 1)
                    self.assertEqual(matches[0]["security"], [])
                    code = "422" if name.startswith("missing-role-") else "200"
                    self.assertIn(code, matches[0]["responses"])
                    self.assertIn(f"status({code})", req["testScriptJs"])
