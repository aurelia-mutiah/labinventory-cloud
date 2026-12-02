
"""Penyimpanan data inventaris menggunakan Amazon S3."""

import json

from src.storage import (
    StorageError,
    StorageConflictError,
)


class S3Storage:
    """Mengelola penyimpanan JSON pada Amazon S3."""

    def __init__(
        self,
        bucket_name,
        object_key="inventory.json",
        s3_client=None,
    ):
        if not bucket_name:
            raise StorageError(
                "Nama bucket S3 belum dikonfigurasi."
            )

        self.bucket_name = bucket_name
        self.object_key = object_key

        self._etag = None
        self._object_exists = False
        self._loaded = False

        if s3_client is None:
            import boto3

            s3_client = boto3.client("s3")

        self.s3_client = s3_client

    def load(self):
        """Membaca data inventaris dan versi objek dari Amazon S3."""

        from botocore.exceptions import (
            ClientError,
            BotoCoreError,
        )

        self._etag = None
        self._object_exists = False
        self._loaded = False

        try:
            response = self.s3_client.get_object(
                Bucket=self.bucket_name,
                Key=self.object_key,
            )

            content = response["Body"].read()
            data = json.loads(content.decode("utf-8"))

            if not isinstance(data, list):
                raise StorageError(
                    "Format penyimpanan harus berupa list."
                )

            etag = response.get("ETag")

            if not etag:
                raise StorageError(
                    "ETag objek Amazon S3 tidak tersedia."
                )

            self._etag = etag
            self._object_exists = True
            self._loaded = True

            return data

        except ClientError as error:
            error_code = error.response.get(
                "Error", {}
            ).get("Code", "")

            if error_code == "NoSuchKey":
                self._etag = None
                self._object_exists = False
                self._loaded = True

                return []

            raise StorageError(
                "Gagal membaca data dari Amazon S3."
            ) from error

        except BotoCoreError as error:
            raise StorageError(
                "Gagal terhubung dengan Amazon S3."
            ) from error

        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            raise StorageError(
                "Data pada Amazon S3 bukan JSON yang valid."
            ) from error

    def save(self, data):
        """Menyimpan data dengan perlindungan conditional writes."""

        from botocore.exceptions import (
            ClientError,
            BotoCoreError,
        )

        if not isinstance(data, list):
            raise StorageError(
                "Data yang disimpan harus berupa list."
            )

        if not self._loaded:
            raise StorageError(
                "Data inventaris harus dibaca sebelum disimpan."
            )

        try:
            content = json.dumps(
                data,
                indent=4,
                ensure_ascii=False,
            ).encode("utf-8")

            parameters = {
                "Bucket": self.bucket_name,
                "Key": self.object_key,
                "Body": content,
                "ContentType": "application/json",
            }

            if self._object_exists:
                parameters["IfMatch"] = self._etag
            else:
                parameters["IfNoneMatch"] = "*"

            self.s3_client.put_object(**parameters)

        except ClientError as error:
            error_code = error.response.get(
                "Error", {}
            ).get("Code", "")

            status_code = error.response.get(
                "ResponseMetadata", {}
            ).get("HTTPStatusCode")

            if (
                error_code in (
                    "PreconditionFailed",
                    "ConditionalRequestConflict",
                    "412",
                    "409",
                )
                or status_code in (409, 412)
            ):
                raise StorageConflictError(
                    "Konflik penyimpanan: data inventaris "
                    "telah berubah. Silakan ulangi permintaan."
                ) from error

            raise StorageError(
                "Gagal menyimpan data ke Amazon S3."
            ) from error

        except BotoCoreError as error:
            raise StorageError(
                "Gagal terhubung dengan Amazon S3."
            ) from error

        except (TypeError, ValueError) as error:
            raise StorageError(
                "Data inventaris tidak dapat dikonversi ke JSON."
            ) from error

        finally:
            self._etag = None
            self._object_exists = False
            self._loaded = False
