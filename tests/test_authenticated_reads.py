import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import yaml

from scripts import verify_mobile_reads as reads


class AuthenticatedTests(unittest.TestCase):
    def test_manual_only_and_secret_gate(self):
        workflow = yaml.load(Path(".github/workflows/bookmate-reads.yml").read_text(),
                             Loader=yaml.BaseLoader)
        self.assertEqual(list(workflow["on"]), ["workflow_dispatch"])
        gate, checkout, verify = workflow["jobs"]["verify"]["steps"]
        for step in (checkout, verify):
            self.assertEqual(step["if"], "steps.credential.outputs.available == 'true'")
        with TemporaryDirectory() as tmp:
            for value, expected in [("", "false"), ("test", "true")]:
                output = Path(tmp) / expected
                env = dict(TOKEN=value, GITHUB_OUTPUT=str(output),
                           GITHUB_STEP_SUMMARY=str(Path(tmp) / "summary"))
                subprocess.run([sys.executable, "-c", gate["run"]], env=env,
                               check=True, capture_output=True)
                self.assertEqual(output.read_text().strip(), "available=" + expected)

    @patch.object(reads.http.client, "HTTPSConnection")
    def test_graphql_errors_and_shapes(self, connection):
        response = connection.return_value.getresponse.return_value
        response.status = 200
        for name, path in reads.checks.items():
            response.read.return_value = b'{"errors":[{"message":"Unauthorized"}]}'
            self.assertEqual(reads.check(name, path, "test"), "AUTH_ERROR")
        response.read.return_value = b'{"data":{"user":{"loyalty":{"goals":{"id":1}}}}}'
        self.assertEqual(reads.check("Goal", reads.checks["Goal"], "test"), "OK")
        response.status = 401
        self.assertEqual(reads.check("Goal", reads.checks["Goal"], "test"), "HTTP-401")

    @patch.object(reads.http.client, "HTTPSConnection")
    def test_rest_empty_and_missing_arrays(self, connection):
        response = connection.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = b'{"audiobooks":[]}'
        self.assertEqual(reads.check_rest("profile/audiobooks", "audiobooks", "test"), "OK")
        response.read.return_value = b'{}'
        self.assertEqual(reads.check_rest("profile/audiobooks", "audiobooks", "test"), "WRONG_SHAPE")
