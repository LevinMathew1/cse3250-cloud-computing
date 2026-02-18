import builtins
import importlib
import os
import sys
from contextlib import contextmanager
from io import StringIO

import boto3
import pytest
from moto import mock_aws


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

mod = importlib.import_module("main_resource_api")


@contextmanager
def mocked_inputs(responses):
    it = iter(responses)
    orig_input = builtins.input
    builtins.input = lambda _prompt="": next(it)
    try:
        yield
    finally:
        builtins.input = orig_input


@contextmanager
def capture_stdout():
    orig = sys.stdout
    sys.stdout = StringIO()
    try:
        yield sys.stdout
    finally:
        sys.stdout = orig


@mock_aws
def test_resource_api_list_upload_list_delete_and_versions(tmp_path):
    s3_res = boto3.resource("s3", region_name="us-east-1")
    s3_cli = boto3.client("s3", region_name="us-east-1")

    # Buckets + enable versioning to exercise version-related code
    bucket = "test-resource-bucket"
    s3_cli.create_bucket(Bucket=bucket)
    s3_cli.put_bucket_versioning(
        Bucket=bucket, VersioningConfiguration={"Status": "Enabled"}
    )

    # Wire module globals
    mod.s3_resource = s3_res
    mod.s3_client = s3_cli  # many helpers rely on client too
    mod.SELECTED_BUCKET = bucket

    # Upload via your interactive helper (resource path is used inside)
    local = tmp_path / "res.txt"
    local.write_text("hello resource api")
    with mocked_inputs([str(local), "res.txt"]):
        mod.upload_single_file()

    # Validate object exists via resource API
    obj = s3_res.Object(bucket, "res.txt")
    body = obj.get()["Body"].read().decode()
    assert body == "hello resource api"

    # list objects (root)
    with capture_stdout() as out, mocked_inputs([""]):
        mod.list_objects_in_bucket()
    assert "res.txt" in out.getvalue()

    # delete via interactive helper
    with mocked_inputs(["res.txt"]):
        mod.delete_object()
    resp = s3_cli.list_objects_v2(Bucket=bucket, Prefix="res.txt")
    assert resp.get("KeyCount", 0) == 0
