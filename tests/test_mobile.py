import json
import unittest
from pathlib import Path

import yaml
from graphql import OperationType, get_operation_ast, parse


ROOT = Path(__file__).resolve().parents[1]


class MobileQueries(unittest.TestCase):
    def test_mobile_examples(self):
        spec = yaml.safe_load((ROOT / "openapi.yaml").read_text(encoding="utf-8"))
        mobile = spec["x-graphql"]
        names = [name for group in mobile["anonymous"].values() for name in group]
        files = (ROOT / mobile["mobileExamples"]).glob("*.json")
        self.assertCountEqual(names, [path.stem for path in files])
        for name in names:
            with self.subTest(operation=name):
                path = ROOT / mobile["mobileExamples"] / f"{name}.json"
                body = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(body["operationName"], name)
                operation = get_operation_ast(parse(body["query"]), name)
                self.assertIsNotNone(operation)
                self.assertEqual(operation.operation, OperationType.QUERY)
                variables = {v.variable.name.value for v in operation.variable_definitions}
                self.assertEqual(variables, set(body["variables"]))
