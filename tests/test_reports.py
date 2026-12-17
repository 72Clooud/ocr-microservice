from unittest.mock import MagicMock, patch
from urllib.parse import parse_qs, urlparse

import boto3
import pandas as pd
from botocore.config import Config

from reports import generate_invoices_report


@patch("reports.pd.read_sql", return_value=pd.DataFrame(columns=["invoice_id"]))
def test_report_download_url_is_presigned_and_expires(mock_read_sql):
    presign_client = boto3.client(
        "s3",
        endpoint_url="http://localhost:9000",
        aws_access_key_id="user",
        aws_secret_access_key="secret",
        region_name="us-east-1",
        config=Config(signature_version="s3v4"),
    )
    result = generate_invoices_report(engine=MagicMock(), s3_client=MagicMock(), presign_client=presign_client)

    url = urlparse(result["download_url"])
    query = parse_qs(url.query)
    assert f"{url.scheme}://{url.netloc}" == "http://localhost:9000"
    assert url.path == f"/reports/{result['file_path']}"
    assert query["X-Amz-Expires"] == ["300"]
    assert "X-Amz-Signature" in query


@patch("reports.pd.read_sql", return_value=pd.DataFrame(columns=["invoice_id"]))
def test_report_without_public_minio_address_has_no_download_url(mock_read_sql):
    result = generate_invoices_report(engine=MagicMock(), s3_client=MagicMock(), presign_client=None)
    assert result["download_url"] is None
