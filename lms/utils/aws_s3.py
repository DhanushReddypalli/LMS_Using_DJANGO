"""AWS S3 upload and presigned URL helpers."""

from django.conf import settings


def get_s3_client():
    import boto3

    kwargs = {"region_name": settings.AWS_S3_REGION_NAME}
    if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
        kwargs["aws_access_key_id"] = settings.AWS_ACCESS_KEY_ID
        kwargs["aws_secret_access_key"] = settings.AWS_SECRET_ACCESS_KEY
    return boto3.client("s3", **kwargs)


def build_object_key(prefix: str, filename: str) -> str:
    safe = filename.replace(" ", "_").replace("\\", "/").split("/")[-1]
    return f"{prefix.strip('/')}/{safe}"


def upload_fileobj(file_obj, key: str, content_type: str | None = None) -> None:
    if not settings.AWS_STORAGE_BUCKET_NAME:
        raise RuntimeError("AWS_STORAGE_BUCKET_NAME is not configured")
    client = get_s3_client()
    extra_args = {"ContentType": content_type} if content_type else None
    if extra_args:
        client.upload_fileobj(
            file_obj, settings.AWS_STORAGE_BUCKET_NAME, key, ExtraArgs=extra_args
        )
    else:
        client.upload_fileobj(file_obj, settings.AWS_STORAGE_BUCKET_NAME, key)


def presigned_get_url(key: str, expires_in: int = 3600) -> str:
    if not settings.AWS_STORAGE_BUCKET_NAME:
        raise RuntimeError("AWS_STORAGE_BUCKET_NAME is not configured")
    client = get_s3_client()
    return client.generate_presigned_url(
        "get_object",
        Params={"Bucket": settings.AWS_STORAGE_BUCKET_NAME, "Key": key},
        ExpiresIn=expires_in,
    )
