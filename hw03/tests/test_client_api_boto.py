import builtins
import importlib
import os
import sys
from contextlib import contextmanager
from io import StringIO

import boto3
import pytest
from moto import mock_aws


# Make sure we can import hw03.main_client_api when running in CI
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

mod = importlib.import_module("main_client_api")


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
def test_client_api_list_upload_list_delete_and_backup(tmp_path):
    # Wire module's global client to Moto
    s3 = boto3.client("s3", region_name="us-east-1")
    mod.s3_client = s3

    # Create bucket the app will select
    bucket = "test-client-bucket"
    s3.create_bucket(Bucket=bucket)

    # list_buckets() prints & prompts; choose "1"
    with capture_stdout() as out, mocked_inputs(["1"]):
        mod.list_buckets()
    assert f"Selected bucket: {bucket}" in out.getvalue()
    assert mod.SELECTED_BUCKET == bucket

    # list_objects_in_bucket() before upload (root prefix)
    with capture_stdout() as out, mocked_inputs([""]):
        mod.list_objects_in_bucket()
    # Either prints "No files found..." (your helper) or nothing; don't fail on wording.

    # Create a local file to upload
    f = tmp_path / "client.txt"
    f.write_text("hello client api")

    # upload_single_file(): inputs → local path, s3 key
    with mocked_inputs([str(f), "client.txt"]):
        mod.upload_single_file()

    # Verify via client
    resp = s3.list_objects_v2(Bucket=bucket, Prefix="client.txt")
    keys = [o["Key"] for o in resp.get("Contents", [])]
    assert "client.txt" in keys

    # list_objects_in_bucket() after upload
    with capture_stdout() as out, mocked_inputs([""]):
        mod.list_objects_in_bucket()
    assert "client.txt" in out.getvalue()

    # delete_object(): input → key
    with mocked_inputs(["client.txt"]):
        mod.delete_object()
    resp = s3.list_objects_v2(Bucket=bucket, Prefix="client.txt")
    assert resp.get("KeyCount", 0) == 0

    # backup_files_to_buckets(): create two files in a folder, then back them up
    folder = tmp_path / "folder"
    folder.mkdir()
    (folder / "a.txt").write_text("A")
    (folder / "b.txt").write_text("B")

    mod.SELECTED_BUCKET = bucket
    # The menu wrapper may be named backup_files_to_buckets or backup_files_to_bucket
    if hasattr(mod, "backup_files_to_buckets"):
        with mocked_inputs([str(folder)]):
            mod.backup_files_to_buckets()
    elif hasattr(mod, "backup_files_to_bucket"):
        with mocked_inputs([str(folder)]):
            mod.backup_files_to_bucket()
    else:
        # fall back to the lower-level upload(local_folder_name, bucket_name)
        mod.upload(str(folder), bucket)

    resp = s3.list_objects_v2(Bucket=bucket)
    keys = sorted([o["Key"] for o in resp.get("Contents", [])])
    assert keys == ["a.txt", "b.txt"]
