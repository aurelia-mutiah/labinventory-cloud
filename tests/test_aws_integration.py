
"""Pengujian integrasi AWS LabInventory secara lokal."""

import io
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import boto3
from botocore.stub import Stubber
from botocore.response import StreamingBody

from src.s3_storage import S3Storage
from src.storage import (
    JsonStorage,
    StorageError,
    StorageConflictError,
)
from src.lambda_function import lambda_handler


class TestS3Storage(unittest.TestCase):
    """Pengujian penyimpanan S3 menggunakan Stubber."""

    def setUp(self):
        self.bucket_name = "labinventory-test"
        self.object_key = "inventory.json"
        self.etag = '"inventory-version-1"'

        self.client = boto3.client(
            "s3",
            region_name="us-east-1",
            aws_access_key_id="testing",
            aws_secret_access_key="testing",
        )

        self.stubber = Stubber(self.client)
        self.stubber.activate()

        self.addCleanup(self.stubber.deactivate)
        self.addCleanup(
            self.stubber.assert_no_pending_responses
        )

        self.storage = S3Storage(
            bucket_name=self.bucket_name,
            object_key=self.object_key,
            s3_client=self.client,
        )

        self.sample_data = [
            {
                "id_barang": "BRG001",
                "nama_barang": "Arduino Uno",
                "kategori": "Mikrokontroler",
                "jumlah": 15,
                "kondisi": "Baik",
            }
        ]

    def stub_get(self, data, etag=None):
        """Menyiapkan simulasi pembacaan objek S3."""

        content = json.dumps(data).encode("utf-8")

        body = StreamingBody(
            io.BytesIO(content),
            len(content),
        )

        response = {"Body": body}

        if etag is not None:
            response["ETag"] = etag

        self.stubber.add_response(
            "get_object",
            response,
            {
                "Bucket": self.bucket_name,
                "Key": self.object_key,
            },
        )

    def stub_missing_object(self):
        """Menyiapkan simulasi objek yang belum tersedia."""

        self.stubber.add_client_error(
            "get_object",
            service_error_code="NoSuchKey",
            http_status_code=404,
            expected_params={
                "Bucket": self.bucket_name,
                "Key": self.object_key,
            },
        )

    def put_parameters(self, data, **conditions):
        """Membentuk parameter penulisan yang diharapkan."""

        return {
            "Bucket": self.bucket_name,
            "Key": self.object_key,
            "Body": json.dumps(
                data,
                indent=4,
                ensure_ascii=False,
            ).encode("utf-8"),
            "ContentType": "application/json",
            **conditions,
        }

    def test_01_load_data_from_s3(self):
        self.stub_get(
            self.sample_data,
            self.etag,
        )

        result = self.storage.load()

        self.assertEqual(result, self.sample_data)

    def test_02_save_data_to_s3(self):
        self.stub_get(
            [],
            self.etag,
        )

        self.stubber.add_response(
            "put_object",
            {},
            self.put_parameters(
                self.sample_data,
                IfMatch=self.etag,
            ),
        )

        self.assertEqual(self.storage.load(), [])

        self.storage.save(self.sample_data)

    def test_03_missing_s3_object(self):
        self.stub_missing_object()

        self.assertEqual(self.storage.load(), [])

    def test_04_s3_access_denied(self):
        self.stubber.add_client_error(
            "get_object",
            service_error_code="AccessDenied",
            http_status_code=403,
            expected_params={
                "Bucket": self.bucket_name,
                "Key": self.object_key,
            },
        )

        with self.assertRaises(StorageError):
            self.storage.load()

    def test_05_invalid_s3_json(self):
        content = b"invalid json"

        body = StreamingBody(
            io.BytesIO(content),
            len(content),
        )

        self.stubber.add_response(
            "get_object",
            {
                "Body": body,
                "ETag": self.etag,
            },
            {
                "Bucket": self.bucket_name,
                "Key": self.object_key,
            },
        )

        with self.assertRaises(StorageError):
            self.storage.load()

    # Pengujian tambahan S3 Storage Week 14

    def test_16_missing_etag(self):
        self.stub_get(self.sample_data)

        with self.assertRaisesRegex(
            StorageError, "ETag"
        ):
            self.storage.load()

    def test_17_save_without_load(self):
        with self.assertRaisesRegex(
            StorageError, "dibaca sebelum disimpan"
        ):
            self.storage.save(self.sample_data)

    def test_18_create_missing_object(self):
        self.stub_missing_object()

        self.stubber.add_response(
            "put_object",
            {},
            self.put_parameters(
                self.sample_data,
                IfNoneMatch="*",
            ),
        )

        self.assertEqual(self.storage.load(), [])

        self.storage.save(self.sample_data)

    def test_19_precondition_failed(self):
        self.stub_get(
            [],
            self.etag,
        )

        self.stubber.add_client_error(
            "put_object",
            service_error_code="PreconditionFailed",
            http_status_code=412,
            expected_params=self.put_parameters(
                self.sample_data,
                IfMatch=self.etag,
            ),
        )

        self.storage.load()

        with self.assertRaises(StorageConflictError):
            self.storage.save(self.sample_data)

    def test_20_conditional_request_conflict(self):
        self.stub_get(
            [],
            self.etag,
        )

        self.stubber.add_client_error(
            "put_object",
            service_error_code="ConditionalRequestConflict",
            http_status_code=409,
            expected_params=self.put_parameters(
                self.sample_data,
                IfMatch=self.etag,
            ),
        )

        self.storage.load()

        with self.assertRaises(StorageConflictError):
            self.storage.save(self.sample_data)

    def test_21_recovery_after_conflict(self):
        new_etag = '"inventory-version-2"'

        concurrent_data = [
            {
                "id_barang": "BRG002",
                "nama_barang": "Raspberry Pi",
                "kategori": "Komputer Mini",
                "jumlah": 5,
                "kondisi": "Baik",
            }
        ]

        merged_data = (
            concurrent_data + self.sample_data
        )

        self.stub_get(
            [],
            self.etag,
        )

        self.stubber.add_client_error(
            "put_object",
            service_error_code="PreconditionFailed",
            http_status_code=412,
            expected_params=self.put_parameters(
                self.sample_data,
                IfMatch=self.etag,
            ),
        )

        self.stub_get(
            concurrent_data,
            new_etag,
        )

        self.stubber.add_response(
            "put_object",
            {},
            self.put_parameters(
                merged_data,
                IfMatch=new_etag,
            ),
        )

        self.storage.load()

        with self.assertRaises(StorageConflictError):
            self.storage.save(self.sample_data)

        with self.assertRaises(StorageError):
            self.storage.save(self.sample_data)

        latest_data = self.storage.load()

        self.assertEqual(
            latest_data,
            concurrent_data,
        )

        self.storage.save(
            latest_data + self.sample_data
        )

    def test_22_s3_write_access_denied(self):
        self.stub_get(
            [],
            self.etag,
        )

        self.stubber.add_client_error(
            "put_object",
            service_error_code="AccessDenied",
            http_status_code=403,
            expected_params=self.put_parameters(
                self.sample_data,
                IfMatch=self.etag,
            ),
        )

        self.storage.load()

        with self.assertRaises(StorageError) as error:
            self.storage.save(self.sample_data)

        self.assertNotIsInstance(
            error.exception,
            StorageConflictError,
        )

    def test_23_invalid_s3_storage_format(self):
        self.stub_get(
            {"invalid": "data"},
            self.etag,
        )

        with self.assertRaises(StorageError):
            self.storage.load()

    def test_24_save_requires_new_load(self):
        self.stub_get(
            [],
            self.etag,
        )

        self.stubber.add_response(
            "put_object",
            {},
            self.put_parameters(
                self.sample_data,
                IfMatch=self.etag,
            ),
        )

        self.storage.load()
        self.storage.save(self.sample_data)

        with self.assertRaises(StorageError):
            self.storage.save(self.sample_data)


class TestLambdaHandler(unittest.TestCase):
    """Pengujian Lambda handler tanpa koneksi AWS."""

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        file_path = (
            Path(self.temp_dir.name)
            / "inventory.json"
        )

        self.storage = JsonStorage(file_path)

        self.storage_patcher = patch(
            "src.lambda_function.S3Storage",
            return_value=self.storage,
        )

        self.storage_patcher.start()
        self.addCleanup(
            self.storage_patcher.stop
        )

        self.env_patcher = patch.dict(
            "os.environ",
            {
                "BUCKET_NAME": "labinventory-test",
                "OBJECT_KEY": "inventory.json",
            },
        )

        self.env_patcher.start()
        self.addCleanup(self.env_patcher.stop)

        self.sample_barang = {
            "nama_barang": "Arduino Uno",
            "kategori": "Mikrokontroler",
            "jumlah": 15,
            "kondisi": "Baik",
        }

    def request(self, method, path, data=None):
        event = {
            "httpMethod": method,
            "path": path,
        }

        if data is not None:
            event["body"] = json.dumps(data)

        response = lambda_handler(event, None)

        return (
            response["statusCode"],
            json.loads(response["body"]),
        )

    def test_06_create_barang(self):
        status, body = self.request(
            "POST",
            "/barang",
            self.sample_barang,
        )

        self.assertEqual(status, 201)
        self.assertIn("id_barang", body["data"])

    def test_07_get_all_barang(self):
        self.request(
            "POST",
            "/barang",
            self.sample_barang,
        )

        status, body = self.request(
            "GET",
            "/barang",
        )

        self.assertEqual(status, 200)
        self.assertEqual(body["total"], 1)

    def test_08_update_barang(self):
        _, created = self.request(
            "POST",
            "/barang",
            self.sample_barang,
        )

        id_barang = created["data"]["id_barang"]

        updated_data = {
            **self.sample_barang,
            "jumlah": 20,
        }

        status, body = self.request(
            "PUT",
            f"/barang/{id_barang}",
            updated_data,
        )

        self.assertEqual(status, 200)
        self.assertEqual(
            body["data"]["jumlah"], 20
        )
        self.assertEqual(
            body["data"]["id_barang"], id_barang
        )

    def test_09_delete_barang(self):
        _, created = self.request(
            "POST",
            "/barang",
            self.sample_barang,
        )

        id_barang = created["data"]["id_barang"]

        status, _ = self.request(
            "DELETE",
            f"/barang/{id_barang}",
        )

        self.assertEqual(status, 200)

        _, body = self.request(
            "GET",
            "/barang",
        )

        self.assertEqual(body["total"], 0)

    def test_10_invalid_request(self):
        data = {
            **self.sample_barang,
            "jumlah": -5,
        }

        status, _ = self.request(
            "POST",
            "/barang",
            data,
        )

        self.assertEqual(status, 400)

    def test_11_barang_not_found(self):
        status, _ = self.request(
            "DELETE",
            "/barang/BRG999",
        )

        self.assertEqual(status, 404)

    def test_12_invalid_endpoint(self):
        status, _ = self.request(
            "GET",
            "/unknown",
        )

        self.assertEqual(status, 404)

    def test_13_invalid_http_method(self):
        status, _ = self.request(
            "PATCH",
            "/barang",
        )

        self.assertEqual(status, 405)

    def test_14_http_api_v2_event(self):
        event = {
            "version": "2.0",
            "rawPath": "/barang",
            "requestContext": {
                "http": {
                    "method": "GET",
                    "path": "/barang",
                }
            },
        }

        response = lambda_handler(event, None)

        self.assertEqual(
            response["statusCode"], 200
        )

    def test_15_storage_error(self):
        with patch.object(
            self.storage,
            "load",
            side_effect=StorageError(
                "Simulated storage error"
            ),
        ):
            with self.assertLogs(
                "src.lambda_function",
                level="ERROR",
            ):
                status, _ = self.request(
                    "GET",
                    "/barang",
                )

        self.assertEqual(status, 500)

    # Pengujian tambahan Lambda Handler Week 14

    def test_25_storage_conflict_response(self):
        with patch.object(
            self.storage,
            "save",
            side_effect=StorageConflictError(
                "Simulated storage conflict"
            ),
        ):
            with self.assertLogs(
                "src.lambda_function",
                level="WARNING",
            ) as logs:
                status, body = self.request(
                    "POST",
                    "/barang",
                    self.sample_barang,
                )

        self.assertEqual(status, 409)

        self.assertEqual(
            body["message"],
            "Data inventaris telah berubah. "
            "Silakan ulangi permintaan.",
        )

        self.assertTrue(
            any(
                "Response: 409 Conflict" in entry
                for entry in logs.output
            )
        )

        self.assertEqual(self.storage.load(), [])

    def test_26_lambda_recovery_after_conflict(self):
        with patch.object(
            self.storage,
            "save",
            side_effect=StorageConflictError(
                "Simulated storage conflict"
            ),
        ):
            status, _ = self.request(
                "POST",
                "/barang",
                self.sample_barang,
            )

        self.assertEqual(status, 409)
        self.assertEqual(self.storage.load(), [])

        status, body = self.request(
            "POST",
            "/barang",
            self.sample_barang,
        )

        self.assertEqual(status, 201)

        created_barang = body["data"]

        status, body = self.request(
            "GET",
            "/barang",
        )

        self.assertEqual(status, 200)
        self.assertEqual(body["total"], 1)

        self.assertEqual(
            body["data"],
            [created_barang],
        )

    def test_27_success_response_logging(self):
        with self.assertLogs(
            "src.lambda_function",
            level="INFO",
        ) as logs:
            status, _ = self.request(
                "GET",
                "/barang",
            )

        self.assertEqual(status, 200)

        self.assertIn(
            "INFO:src.lambda_function:Response: 200 OK",
            logs.output,
        )

    def test_28_client_error_logging(self):
        with self.assertLogs(
            "src.lambda_function",
            level="WARNING",
        ) as logs:
            status, _ = self.request(
                "GET",
                "/unknown",
            )

        self.assertEqual(status, 404)

        self.assertIn(
            "WARNING:src.lambda_function:Response: 404 Not Found",
            logs.output,
        )

    def test_29_server_error_logging(self):
        with patch.object(
            self.storage,
            "load",
            side_effect=StorageError(
                "Simulated internal storage error"
            ),
        ):
            with self.assertLogs(
                "src.lambda_function",
                level="ERROR",
            ) as logs:
                status, body = self.request(
                    "GET",
                    "/barang",
                )

        self.assertEqual(status, 500)

        self.assertEqual(
            body["message"],
            "Terjadi kesalahan penyimpanan.",
        )

        self.assertNotIn(
            "Simulated internal storage error",
            json.dumps(body),
        )

        self.assertIn(
            "ERROR:src.lambda_function:Response: 500 Internal Server Error",
            logs.output,
        )

    def test_30_corrupted_storage_response(self):
        corrupted_barang = {
            "id_barang": "BRG001",
            **self.sample_barang,
            "jumlah": -5,
        }

        self.storage.save([corrupted_barang])

        with self.assertLogs(
            "src.lambda_function",
            level="ERROR",
        ):
            status, body = self.request(
                "GET",
                "/barang",
            )

        self.assertEqual(status, 500)

        self.assertEqual(
            body["message"],
            "Terjadi kesalahan penyimpanan.",
        )

        self.assertEqual(
            self.storage.load(),
            [corrupted_barang],
        )


if __name__ == "__main__":
    unittest.main()
