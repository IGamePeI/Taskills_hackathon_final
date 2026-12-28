from typing import Any
from urllib.parse import quote

import aioboto3
from botocore.client import Config
from botocore.exceptions import ClientError

from config import settings


class S3Client:
    def __init__(self) -> None:
        self.session = aioboto3.Session()
        boto_config = Config(
            signature_version="s3v4",
            connect_timeout=5,
            read_timeout=30,
            retries={"max_attempts": 2},
        )
        self.config: dict[str, Any] = {
            "service_name": "s3",
            "endpoint_url": settings.S3_ENDPOINT_URL,
            "aws_access_key_id": settings.S3_ACCESS_KEY,
            "aws_secret_access_key": settings.S3_SECRET_KEY,
            "config": boto_config,
            "region_name": "us-east-1",
        }
        self.public_config: dict[str, Any] = {
            **self.config,
            "endpoint_url": settings.S3_PUBLIC_URL,
        }
        self.bucket: str = settings.S3_BUCKET_NAME

    async def ensure_bucket(self) -> None:
        async with self.session.client(**self.config) as s3:
            try:
                await s3.head_bucket(Bucket=self.bucket)
            except ClientError as exc:
                error_code = exc.response.get("Error", {}).get("Code")
                if error_code in ("404", "NoSuchBucket"):
                    await s3.create_bucket(Bucket=self.bucket)
                else:
                    raise

    async def upload_file(
        self, file_obj: Any, object_name: str, content_type: str
    ) -> str:
        async with self.session.client(**self.config) as s3:
            await s3.upload_fileobj(
                file_obj,
                self.bucket,
                object_name,
                ExtraArgs={"ContentType": content_type},
            )
        return object_name

    async def delete_file(self, object_name: str) -> None:
        async with self.session.client(**self.config) as s3:
            await s3.delete_object(Bucket=self.bucket, Key=object_name)

    async def get_presigned_url(
        self,
        object_name: str,
        expires_in: int = 3600,
        download_filename: str | None = None,
    ) -> str:
        params: dict[str, Any] = {"Bucket": self.bucket, "Key": object_name}
        if download_filename:
            encoded = quote(download_filename)
            params["ResponseContentDisposition"] = (
                f"attachment; filename*=UTF-8''{encoded}"
            )
        async with self.session.client(**self.public_config) as s3:
            return await s3.generate_presigned_url(
                "get_object",
                Params=params,
                ExpiresIn=expires_in,
            )

s3_client = S3Client()
