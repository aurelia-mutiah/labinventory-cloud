
"""Automated tests for LabInventory HTTP API testing script."""

import hashlib
import io
import json
import unittest

from contextlib import redirect_stdout
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

from botocore.credentials import Credentials

from scripts.api_test import APIClient, APITestRunner


TEST_URL = (
    "https://example123.lambda-url.us-east-1.on.aws"
)

TEST_REGION = "us-east-1"


class TestAPIClient(unittest.TestCase):
    """Test HTTP client without real AWS requests."""

    def setUp(self):
        self.session_patcher = patch(
            "scripts.api_test.boto3.Session"
        )

        self.mock_session = self.session_patcher.start()
        self.addCleanup(self.session_patcher.stop)

        self.client = APIClient(
            TEST_URL,
            TEST_REGION,
        )

        self.client.opener = MagicMock()

        self.mock_session.return_value.get_credentials.return_value = (
            Credentials(
                access_key="testing",
                secret_key="testing",
                token="testing",
            )
        )

    def mock_response(self, status, body):
        response = MagicMock()
        response.status = status

        response.read.return_value = (
            json.dumps(body).encode("utf-8")
        )

        self.client.opener.open.return_value.__enter__.return_value = (
            response
        )

    def test_01_valid_function_url(self):
        """Accept a valid Lambda Function URL."""

        self.assertEqual(
            self.client.base_url,
            TEST_URL,
        )

        self.assertEqual(
            self.client.region,
            TEST_REGION,
        )

    def test_02_reject_invalid_function_urls(self):
        """Reject unsafe or invalid endpoint URLs."""

        invalid_urls = [
            "http://example123.lambda-url.us-east-1.on.aws",
            "https://example.com",
            TEST_URL + "/barang",
            TEST_URL + "?token=example",
            TEST_URL + "#fragment",
            TEST_URL + ":443",
        ]

        for url in invalid_urls:
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    APIClient(url, TEST_REGION)

    def test_03_reject_region_mismatch(self):
        """Reject a URL from a different AWS region."""

        with self.assertRaises(ValueError):
            APIClient(TEST_URL, "us-west-2")

    def test_04_signed_get_request(self):
        """Include AWS SigV4 authorization headers."""

        self.mock_response(
            200,
            {"total": 0, "data": []},
        )

        status, body = self.client.request(
            "GET",
            "/barang",
        )

        self.assertEqual(status, 200)
        self.assertEqual(body["total"], 0)

        request = (
            self.client.opener.open.call_args.args[0]
        )

        headers = {
            key.lower(): value
            for key, value in request.header_items()
        }

        self.assertIn("authorization", headers)
        self.assertIn("x-amz-date", headers)
        self.assertIn("x-amz-security-token", headers)

        self.assertTrue(
            headers["authorization"].startswith(
                "AWS4-HMAC-SHA256"
            )
        )

        self.assertEqual(
            request.get_method(),
            "GET",
        )

    def test_05_signed_post_request(self):
        """Encode POST payload as JSON."""

        payload = {
            "nama_barang": "Arduino Uno",
            "kategori": "Mikrokontroler",
            "jumlah": 10,
            "kondisi": "Baik",
        }

        self.mock_response(
            201,
            {"data": payload},
        )

        status, body = self.client.request(
            "POST",
            "/barang",
            payload=payload,
        )

        self.assertEqual(status, 201)
        self.assertEqual(body["data"], payload)

        request = (
            self.client.opener.open.call_args.args[0]
        )

        self.assertEqual(
            request.get_method(),
            "POST",
        )

        self.assertEqual(
            json.loads(request.data.decode("utf-8")),
            payload,
        )

    def test_06_unsigned_request(self):
        """Do not attach credentials to unsigned requests."""

        self.mock_response(
            403,
            {"message": "Forbidden"},
        )

        status, _ = self.client.request(
            "GET",
            "/barang",
            signed=False,
        )

        self.assertEqual(status, 403)

        request = (
            self.client.opener.open.call_args.args[0]
        )

        headers = {
            key.lower(): value
            for key, value in request.header_items()
        }

        self.assertNotIn("authorization", headers)
        self.assertNotIn("x-amz-security-token", headers)

        self.mock_session.return_value.get_credentials.assert_not_called()

    def test_07_missing_credentials(self):
        """Reject signed requests without credentials."""

        self.mock_session.return_value.get_credentials.return_value = None

        with self.assertRaisesRegex(
            RuntimeError,
            "AWS credentials are not available",
        ):
            self.client.request(
                "GET",
                "/barang",
            )

        self.client.opener.open.assert_not_called()

    def test_08_http_error_response(self):
        """Return HTTP error status and response body."""

        error = HTTPError(
            url=TEST_URL + "/barang",
            code=400,
            msg="Bad Request",
            hdrs={},
            fp=io.BytesIO(
                b'{"message": "Invalid quantity"}'
            ),
        )

        self.client.opener.open.side_effect = error

        status, body = self.client.request(
            "POST",
            "/barang",
            payload={"jumlah": -1},
        )

        self.assertEqual(status, 400)

        self.assertEqual(
            body["message"],
            "Invalid quantity",
        )

    def test_09_connection_error(self):
        """Handle endpoint connection failures."""

        self.client.opener.open.side_effect = (
            URLError("Connection failed")
        )

        with self.assertRaisesRegex(
            RuntimeError,
            "Unable to connect",
        ):
            self.client.request(
                "GET",
                "/barang",
            )

    def test_10_invalid_json_response(self):
        """Handle a response that is not valid JSON."""

        response = MagicMock()
        response.status = 502
        response.read.return_value = b"Bad Gateway"

        self.client.opener.open.return_value.__enter__.return_value = (
            response
        )

        status, body = self.client.request(
            "GET",
            "/barang",
        )

        self.assertEqual(status, 502)
        self.assertEqual(body, {})


    def test_16_signed_post_payload_hash(self):
        """Verify SHA-256 hash for signed POST payload."""

        payload = {
            "nama_barang": "Arduino Uno",
            "kategori": "Mikrokontroler",
            "jumlah": 10,
            "kondisi": "Baik",
        }

        self.mock_response(
            201,
            {"data": payload},
        )

        status, _ = self.client.request(
            "POST",
            "/barang",
            payload=payload,
        )

        self.assertEqual(status, 201)

        request = (
            self.client.opener.open.call_args.args[0]
        )

        headers = {
            key.lower(): value
            for key, value in request.header_items()
        }

        expected_hash = hashlib.sha256(
            request.data
        ).hexdigest()

        self.assertIn(
            "x-amz-content-sha256",
            headers,
        )

        self.assertEqual(
            headers["x-amz-content-sha256"],
            expected_hash,
        )

        signed_headers = (
            headers["authorization"]
            .split("SignedHeaders=", 1)[1]
            .split(",", 1)[0]
            .split(";")
        )

        self.assertIn(
            "x-amz-content-sha256",
            signed_headers,
        )

    def test_17_signed_put_payload_hash(self):
        """Verify SHA-256 hash for signed PUT payload."""

        payload = {
            "nama_barang": "Arduino Uno",
            "kategori": "Mikrokontroler",
            "jumlah": 7,
            "kondisi": "Rusak Ringan",
        }

        self.mock_response(
            200,
            {"data": payload},
        )

        status, _ = self.client.request(
            "PUT",
            "/barang/BRG-TEST001",
            payload=payload,
        )

        self.assertEqual(status, 200)

        request = (
            self.client.opener.open.call_args.args[0]
        )

        headers = {
            key.lower(): value
            for key, value in request.header_items()
        }

        self.assertEqual(
            request.get_method(),
            "PUT",
        )

        self.assertEqual(
            json.loads(request.data.decode("utf-8")),
            payload,
        )

        expected_hash = hashlib.sha256(
            request.data
        ).hexdigest()

        self.assertEqual(
            headers["x-amz-content-sha256"],
            expected_hash,
        )

        signed_headers = (
            headers["authorization"]
            .split("SignedHeaders=", 1)[1]
            .split(",", 1)[0]
            .split(";")
        )

        self.assertIn(
            "x-amz-content-sha256",
            signed_headers,
        )

    def test_18_signed_get_empty_payload_hash(self):
        """Verify SHA-256 hash for an empty GET payload."""

        self.mock_response(
            200,
            {"total": 0, "data": []},
        )

        status, _ = self.client.request(
            "GET",
            "/barang",
        )

        self.assertEqual(status, 200)

        request = (
            self.client.opener.open.call_args.args[0]
        )

        headers = {
            key.lower(): value
            for key, value in request.header_items()
        }

        self.assertIsNone(request.data)

        expected_hash = hashlib.sha256(
            b""
        ).hexdigest()

        self.assertEqual(
            headers["x-amz-content-sha256"],
            expected_hash,
        )

        signed_headers = (
            headers["authorization"]
            .split("SignedHeaders=", 1)[1]
            .split(",", 1)[0]
            .split(";")
        )

        self.assertIn(
            "x-amz-content-sha256",
            signed_headers,
        )


class TestAPITestRunner(unittest.TestCase):
    """Test automated API scenarios using a mock client."""

    def setUp(self):
        self.client = MagicMock()
        self.client.region = TEST_REGION

        self.runner = APITestRunner(self.client)

        self.record_id = "BRG-TEST001"

        self.initial_record = {
            "id_barang": self.record_id,
            **self.runner.initial_payload,
        }

        self.updated_record = {
            "id_barang": self.record_id,
            **self.runner.updated_payload,
        }

    def test_11_all_api_scenarios_pass(self):
        """Execute all ten API scenarios successfully."""

        self.client.request.side_effect = [
            (
                200,
                {"total": 0, "data": []},
            ),
            (
                201,
                {"data": self.initial_record},
            ),
            (
                200,
                {
                    "total": 1,
                    "data": [self.initial_record],
                },
            ),
            (
                200,
                {"data": self.updated_record},
            ),
            (
                200,
                {
                    "total": 1,
                    "data": [self.updated_record],
                },
            ),
            (
                400,
                {"message": "Invalid quantity"},
            ),
            (
                404,
                {"message": "Record not found"},
            ),
            (
                200,
                {"message": "Record deleted"},
            ),
            (
                200,
                {"total": 0, "data": []},
            ),
            (
                403,
                {"message": "Forbidden"},
            ),
        ]

        output = io.StringIO()

        with redirect_stdout(output):
            self.runner.run()

        self.assertEqual(self.runner.passed, 10)
        self.assertEqual(self.runner.failed, 0)
        self.assertTrue(self.runner.deleted)

        self.assertEqual(
            self.client.request.call_count,
            10,
        )

        self.assertIn(
            "Overall result: PASS",
            output.getvalue(),
        )

        calls = self.client.request.call_args_list

        expected_methods = [
            "GET",
            "POST",
            "GET",
            "PUT",
            "GET",
            "POST",
            "DELETE",
            "DELETE",
            "GET",
            "GET",
        ]

        self.assertEqual(
            [call.args[0] for call in calls],
            expected_methods,
        )

        self.assertEqual(
            calls[3].args[1],
            f"/barang/{self.record_id}",
        )

        self.assertEqual(
            calls[3].kwargs["payload"],
            self.runner.updated_payload,
        )

        self.assertFalse(
            calls[-1].kwargs["signed"]
        )

    def test_12_detect_unexpected_http_status(self):
        """Mark a scenario as failed on wrong status."""

        self.client.request.return_value = (
            500,
            {"message": "Internal error"},
        )

        with redirect_stdout(io.StringIO()):
            result = self.runner.run_case(
                1,
                "Read inventory",
                "GET",
                "/barang",
                200,
            )

        self.assertFalse(result)
        self.assertEqual(self.runner.passed, 0)
        self.assertEqual(self.runner.failed, 1)

    def test_13_detect_inconsistent_inventory(self):
        """Reject inconsistent inventory totals."""

        invalid_body = {
            "total": 2,
            "data": [self.initial_record],
        }

        with self.assertRaisesRegex(
            AssertionError,
            "Inventory total is inconsistent",
        ):
            self.runner.validate_inventory(
                invalid_body
            )

    def test_14_cleanup_remaining_test_record(self):
        """Remove only the record created by the test."""

        self.runner.barang_id = self.record_id
        self.runner.deleted = False

        self.client.request.return_value = (
            200,
            {"message": "Record deleted"},
        )

        output = io.StringIO()

        with redirect_stdout(output):
            self.runner.cleanup()

        self.client.request.assert_called_once_with(
            "DELETE",
            f"/barang/{self.record_id}",
        )

        self.assertIn(
            "Cleanup  : SUCCESS",
            output.getvalue(),
        )

    def test_15_stop_after_initial_request_failure(self):
        """Stop dependent tests when initial GET fails."""

        self.client.request.return_value = (
            500,
            {"message": "Internal error"},
        )

        output = io.StringIO()

        with redirect_stdout(output):
            self.runner.run()

        self.assertEqual(self.runner.passed, 0)
        self.assertEqual(self.runner.failed, 1)

        self.assertEqual(
            self.client.request.call_count,
            1,
        )

        self.assertIn(
            "Not executed  : 9",
            output.getvalue(),
        )

        self.assertIn(
            "Overall result: FAIL",
            output.getvalue(),
        )


if __name__ == "__main__":
    unittest.main()
