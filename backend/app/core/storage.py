import io
from datetime import timedelta

from minio import Minio
from minio.error import S3Error

from app.core.config import get_settings


class MediaStorage:
    def __init__(self) -> None:
        settings = get_settings()
        self.bucket = settings.minio_bucket
        self.client = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=settings.minio_secure,
        )

    def ensure_bucket(self) -> None:
        if not self.client.bucket_exists(self.bucket):
            self.client.make_bucket(self.bucket)

    def upload_bytes(self, object_key: str, data: bytes, content_type: str) -> str:
        self.ensure_bucket()
        self.client.put_object(
            self.bucket,
            object_key,
            io.BytesIO(data),
            length=len(data),
            content_type=content_type,
        )
        return object_key

    def download_bytes(self, object_key: str) -> bytes:
        response = self.client.get_object(self.bucket, object_key)
        try:
            return response.read()
        finally:
            response.close()
            response.release_conn()

    def presigned_url(self, object_key: str | None) -> str | None:
        if not object_key:
            return None
        try:
            return self.client.presigned_get_object(
                self.bucket, object_key, expires=timedelta(hours=2)
            )
        except S3Error:
            return None

    def ping(self) -> bool:
        try:
            self.client.list_buckets()
            return True
        except Exception:
            return False


storage = MediaStorage()
