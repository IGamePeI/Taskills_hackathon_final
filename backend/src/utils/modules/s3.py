from typing import Any

import aioboto3
from botocore.client import Config
from botocore.exceptions import ClientError

from config import settings


class S3Client:
    def __init__(self):
        self.session = aioboto3.Session()
        self.config: dict[str, str | Any] = {
            "service_name": "s3",
            "endpoint_url": settings.S3_ENDPOINT_URL,
            "aws_access_key_id": settings.S3_ACCESS_KEY,
            "aws_secret_access_key": settings.S3_SECRET_KEY,
            "config": Config(signature_version="s3v4"),
            "region_name": "us-east-1",
        }
        self.public_config: dict[str, str | Any] = {
            **self.config,
            "endpoint_url": settings.S3_PUBLIC_URL,
        }
        self.bucket: str = settings.S3_BUCKET_NAME

    async def ensure_bucket(self) -> Any:
        async with self.session.client(**self.config) as s3:
            try:
                await s3.head_bucket(Bucket=self.bucket)
            except ClientError:
                await s3.create_bucket(Bucket=self.bucket)

    # pyrefly: ignore[implicit-any-parameter]
    async def upload_file(
        self, file_obj, object_name: str, content_type: str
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
        self, object_name: str, expires_in: int = 3600
    ) -> str:
        async with self.session.client(**self.public_config) as s3:
            return await s3.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.bucket, "Key": object_name},
                ExpiresIn=expires_in,
            )


s3_client = S3Client()
