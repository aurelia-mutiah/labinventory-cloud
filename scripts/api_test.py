
"""LabInventory - Automated HTTP API Testing."""

import argparse
import hashlib
import json
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import (
    Request,
    HTTPRedirectHandler,
    build_opener,
)
from uuid import uuid4

import boto3
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest


class NoRedirect(HTTPRedirectHandler):
    """Prevent signed requests from following redirects."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class APIClient:
    """HTTP client for AWS Lambda Function URL."""

    def __init__(self, base_url, region):
        parsed = urlsplit(base_url)

        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or not re.fullmatch(
                r"[a-z0-9]+\.lambda-url\."
                r"[a-z0-9-]+\.on\.aws",
                parsed.hostname,
            )
            or parsed.netloc != parsed.hostname
            or parsed.path not in ("", "/")
            or parsed.query
            or parsed.fragment
            or not parsed.hostname.endswith(
                f".lambda-url.{region}.on.aws"
            )
        ):
            raise ValueError(
                "A valid Lambda Function URL matching "
                "the AWS region is required."
            )

        self.base_url = base_url.rstrip("/")
        self.region = region
        self.session = boto3.Session(region_name=region)
        self.opener = build_opener(NoRedirect())

    def request(self, method, path, payload=None, signed=True):
        url = f"{self.base_url}{path}"

        body = (
            json.dumps(payload).encode("utf-8")
            if payload is not None
            else None
        )

        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

        if signed:
            headers["X-Amz-Content-Sha256"] = (
                hashlib.sha256(body or b"").hexdigest()
            )

            credentials = self.session.get_credentials()

            if credentials is None:
                raise RuntimeError(
                    "AWS credentials are not available."
                )

            aws_request = AWSRequest(
                method=method,
                url=url,
                data=body,
                headers=headers,
            )

            SigV4Auth(
                credentials.get_frozen_credentials(),
                "lambda",
                self.region,
            ).add_auth(aws_request)

            headers = dict(aws_request.headers.items())

        request = Request(
            url=url,
            data=body,
            headers=headers,
            method=method,
        )

        try:
            with self.opener.open(request, timeout=30) as response:
                status = response.status
                raw_body = response.read()

        except HTTPError as error:
            status = error.code
            raw_body = error.read()

        except URLError as error:
            raise RuntimeError(
                "Unable to connect to the AWS endpoint."
            ) from error

        try:
            response_body = json.loads(
                raw_body.decode("utf-8")
            )
        except (ValueError, UnicodeDecodeError):
            response_body = {}

        return status, response_body


class APITestRunner:
    """Execute and record HTTP API test scenarios."""

    def __init__(self, client):
        self.client = client
        self.passed = 0
        self.failed = 0
        self.barang_id = None
        self.deleted = False

        self.test_name = (
            f"API-Test-{uuid4().hex[:8]}"
        )

        self.initial_payload = {
            "nama_barang": self.test_name,
            "kategori": "Peralatan Laboratorium",
            "jumlah": 10,
            "kondisi": "Baik",
        }

        self.updated_payload = {
            "nama_barang": self.test_name,
            "kategori": "Peralatan Laboratorium",
            "jumlah": 7,
            "kondisi": "Rusak Ringan",
        }

    def check(self, condition, message):
        if not condition:
            raise AssertionError(message)

    def run_case(
        self,
        number,
        name,
        method,
        path,
        expected_status,
        payload=None,
        validator=None,
        signed=True,
    ):
        print(f"\n[{number:02d}] {name}")
        print(f"Request  : {method} {path}")
        print(f"Expected : HTTP {expected_status}")

        try:
            status, body = self.client.request(
                method,
                path,
                payload=payload,
                signed=signed,
            )

            print(f"Actual   : HTTP {status}")

            if signed:
                print(
                    "Response :",
                    json.dumps(body, ensure_ascii=False),
                )

            self.check(
                status == expected_status,
                f"Expected {expected_status}, got {status}.",
            )

            if validator is not None:
                validator(body)

            self.passed += 1
            print("Result   : PASS")
            return True

        except Exception as error:
            self.failed += 1
            print(f"Result   : FAIL ({error})")
            return False

    def validate_inventory(self, body):
        self.check(
            isinstance(body, dict),
            "Response must be an object.",
        )

        records = body.get("data")

        self.check(
            isinstance(records, list),
            "Inventory data must be a list.",
        )

        self.check(
            body.get("total") == len(records),
            "Inventory total is inconsistent.",
        )

        return records

    def validate_created(self, body):
        self.check(
            isinstance(body, dict),
            "Invalid creation response.",
        )

        record = body.get("data")

        self.check(
            isinstance(record, dict),
            "Created record is missing.",
        )

        barang_id = record.get("id_barang")

        self.check(
            isinstance(barang_id, str) and bool(barang_id),
            "Created record has no valid ID.",
        )

        self.barang_id = barang_id

        for key, value in self.initial_payload.items():
            self.check(
                record.get(key) == value,
                f"Incorrect created field: {key}.",
            )

    def validate_record(self, body, expected):
        records = self.validate_inventory(body)

        matches = [
            record for record in records
            if isinstance(record, dict)
            and record.get("id_barang") == self.barang_id
        ]

        self.check(
            len(matches) == 1,
            "Expected exactly one matching record.",
        )

        for key, value in expected.items():
            self.check(
                matches[0].get(key) == value,
                f"Incorrect stored field: {key}.",
            )

    def validate_updated(self, body):
        self.check(
            isinstance(body, dict),
            "Invalid update response.",
        )

        record = body.get("data")

        self.check(
            isinstance(record, dict),
            "Updated record is missing.",
        )

        self.check(
            record.get("id_barang") == self.barang_id,
            "Record ID changed during update.",
        )

        for key, value in self.updated_payload.items():
            self.check(
                record.get(key) == value,
                f"Incorrect updated field: {key}.",
            )

    def validate_deleted(self, body):
        records = self.validate_inventory(body)

        self.check(
            not any(
                isinstance(record, dict)
                and record.get("id_barang") == self.barang_id
                for record in records
            ),
            "Deleted record still exists.",
        )

        self.deleted = True

    def validate_error(self, body):
        self.check(
            isinstance(body, dict)
            and isinstance(body.get("message"), str)
            and bool(body["message"].strip()),
            "Expected an error message.",
        )

    def cleanup(self):
        """Remove only the record created by this test."""

        if self.barang_id is None or self.deleted:
            return

        print("\n[CLEANUP] Removing remaining test record.")

        try:
            path = (
                "/barang/"
                + quote(self.barang_id, safe="")
            )

            status, _ = self.client.request("DELETE", path)

            if status in (200, 404):
                print("Cleanup  : SUCCESS")
            else:
                print(f"Cleanup  : HTTP {status}")
                print("Manual cleanup may be required.")

        except Exception:
            print("Cleanup  : FAILED")
            print("Manual cleanup may be required.")

    def run(self):
        print("=" * 60)
        print("LABINVENTORY - HTTP API TESTING")
        print("=" * 60)
        print(f"AWS Region : {self.client.region}")
        print(f"Test record: {self.test_name}")

        try:
            if not self.run_case(
                1,
                "Read initial inventory",
                "GET",
                "/barang",
                200,
                validator=self.validate_inventory,
            ):
                return

            if not self.run_case(
                2,
                "Create inventory record",
                "POST",
                "/barang",
                201,
                payload=self.initial_payload,
                validator=self.validate_created,
            ):
                return

            item_path = (
                "/barang/"
                + quote(self.barang_id, safe="")
            )

            self.run_case(
                3,
                "Verify created record",
                "GET",
                "/barang",
                200,
                validator=lambda body: self.validate_record(
                    body, self.initial_payload
                ),
            )

            self.run_case(
                4,
                "Update inventory record",
                "PUT",
                item_path,
                200,
                payload=self.updated_payload,
                validator=self.validate_updated,
            )

            self.run_case(
                5,
                "Verify updated record",
                "GET",
                "/barang",
                200,
                validator=lambda body: self.validate_record(
                    body, self.updated_payload
                ),
            )

            invalid_payload = {
                **self.initial_payload,
                "jumlah": -1,
            }

            self.run_case(
                6,
                "Reject negative quantity",
                "POST",
                "/barang",
                400,
                payload=invalid_payload,
                validator=self.validate_error,
            )

            missing_id = (
                f"BRG-NOTFOUND-{uuid4().hex[:12]}"
            )

            self.run_case(
                7,
                "Reject deletion of missing record",
                "DELETE",
                f"/barang/{missing_id}",
                404,
                validator=self.validate_error,
            )

            self.run_case(
                8,
                "Delete inventory record",
                "DELETE",
                item_path,
                200,
            )

            self.run_case(
                9,
                "Verify record deletion",
                "GET",
                "/barang",
                200,
                validator=self.validate_deleted,
            )

            self.run_case(
                10,
                "Reject unauthenticated request",
                "GET",
                "/barang",
                403,
                signed=False,
            )

        finally:
            self.cleanup()
            self.print_summary()

    def print_summary(self):
        executed = self.passed + self.failed
        skipped = 10 - executed

        print("\n" + "=" * 60)
        print("HTTP API TEST SUMMARY")
        print("=" * 60)
        print("Planned tests : 10")
        print(f"Executed      : {executed}")
        print(f"Passed        : {self.passed}")
        print(f"Failed        : {self.failed}")
        print(f"Not executed  : {skipped}")

        if self.passed == 10:
            print("Overall result: PASS")
        else:
            print("Overall result: FAIL")

        print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="LabInventory HTTP API testing."
    )

    parser.add_argument(
        "--url",
        required=True,
        help="AWS Lambda Function URL.",
    )

    parser.add_argument(
        "--region",
        default="us-east-1",
        help="AWS region (default: us-east-1).",
    )

    args = parser.parse_args()

    try:
        client = APIClient(args.url, args.region)
        runner = APITestRunner(client)
        runner.run()

        return 0 if runner.passed == 10 else 1

    except Exception as error:
        print(f"Execution failed: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
