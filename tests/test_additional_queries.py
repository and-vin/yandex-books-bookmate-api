import json
import unittest
from pathlib import Path

import yaml
from graphql import OperationType, get_operation_ast, parse


ROOT = Path(__file__).resolve().parents[1]


class AdditionalQueries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = yaml.safe_load((ROOT / "openapi.yaml").read_text(encoding="utf-8"))

    def test_audio_navigation(self):
        queries = self.spec["x-graphql"]["webReads"]["anonymous"]
        routes = {
            "AudioBookTextPair": "/node-api/p-graphql/",
            "TextbookCfiByAudiobookPosition": "/node-api/bff-graphql-api/",
        }
        for name, route in routes.items():
            with self.subTest(operation=name):
                self.assertEqual(queries[name]["path"], route)
                body = json.loads((ROOT / queries[name]["example"]).read_text(encoding="utf-8"))
                self.assertEqual(body["operationName"], name)
                operation = get_operation_ast(parse(body["query"]), name)
                self.assertEqual(operation.operation, OperationType.QUERY)
                self.assertEqual(
                    {v.variable.name.value for v in operation.variable_definitions},
                    set(body["variables"]),
                )
                self.assertTrue(all(body["variables"].values()))
                self.assertTrue(queries[name]["result"].startswith(
                    "data." + operation.selection_set.selections[0].name.value
                ))

    def test_sync_routes_are_private_and_have_separate_lists(self):
        for resource in ("quotes", "bookmarks"):
            op = self.spec["paths"][f"/{resource}/incremental_sync"]["get"]
            self.assertEqual(op["security"], [{"AuthToken": []}])
            self.assertIn("changes_count", [arg.get("name") for arg in op["parameters"]])
            schema = op["responses"]["200"]["content"]["application/json"]["schema"]
            self.assertEqual(schema["properties"][resource]["type"], "array")

    def test_mobile_results_reference_examples(self):
        mobile = self.spec["x-graphql"]
        auth = mobile["authenticated"]["success"]
        self.assertIn("GetTextbookProgress", auth)
        for name in auth:
            self.assertTrue((ROOT / mobile["mobileExamples"] / f"{name}.json").is_file())

    def test_public_library_pagination_fixture(self):
        entry = self.spec["x-graphql"]["webReads"]["anonymous"]["GetUserLibrary"]
        self.assertEqual(self.spec["paths"][entry["path"]]["post"]["security"], [])
        body = json.loads((ROOT / entry["example"]).read_text(encoding="utf-8"))
        operation = get_operation_ast(parse(body["query"]), body["operationName"])
        self.assertEqual(operation.name.value, "GetUserLibrary")
        self.assertEqual(operation.operation, OperationType.QUERY)
        self.assertEqual(body["variables"]["params"]["cursor"], "")
        self.assertEqual(body["variables"]["userLogin"], "REPLACE_WITH_PUBLIC_LOGIN")
