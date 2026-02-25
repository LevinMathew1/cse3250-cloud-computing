"""
HW04 Integration Tests
- Uploads real files to S3 using boto3
- Waits for the write_dynamo Lambda to be triggered
- Asserts on both S3 contents and DynamoDB contents
- No mocks used (boto3 only)
"""

import boto3
import json
import time
import uuid
import os
import pytest
from boto3.dynamodb.conditions import Key

# ── Config from environment variables set in the GHA workflow ──────────────────
BUCKET   = os.environ.get('HW04_BUCKET', 'hw04-lgm19004')
TABLE    = os.environ.get('HW04_TABLE',  'hw04-lgm19004')
REGION   = os.environ.get('AWS_REGION',  'us-east-1')

# ── AWS clients ────────────────────────────────────────────────────────────────
s3        = boto3.client('s3', region_name=REGION)
dynamodb  = boto3.resource('dynamodb', region_name=REGION)
table     = dynamodb.Table(TABLE)


# ── Helper ─────────────────────────────────────────────────────────────────────
def wait_for_dynamo_item(file_name: str, timeout: int = 30, interval: int = 2):
    """Poll DynamoDB until the item appears or timeout is reached."""
    elapsed = 0
    while elapsed < timeout:
        response = table.query(
            KeyConditionExpression=Key('file_name').eq(file_name)
        )
        items = response.get('Items', [])
        if items:
            return items[0]
        time.sleep(interval)
        elapsed += interval
    return None


# ── Fixtures ───────────────────────────────────────────────────────────────────
@pytest.fixture(scope='module')
def uploaded_file():
    """Upload one test file to S3 before tests, delete it after."""
    unique_id    = str(uuid.uuid4())[:8]
    file_key     = f"test_upload_{unique_id}.json"
    file_content = json.dumps({"test": "hw04", "id": unique_id})
    file_bytes   = file_content.encode('utf-8')

    s3.put_object(
        Bucket=BUCKET,
        Key=file_key,
        Body=file_bytes,
        ContentType='application/json'
    )
    print(f"\n[fixture] Uploaded s3://{BUCKET}/{file_key}")

    yield {
        'file_key':   file_key,
        'file_bytes': file_bytes,
        'file_size':  len(file_bytes),
    }

    # Cleanup S3 after all tests in this module finish
    try:
        s3.delete_object(Bucket=BUCKET, Key=file_key)
        print(f"[fixture] Deleted s3://{BUCKET}/{file_key}")
    except Exception as e:
        print(f"[fixture] Warning – could not delete S3 object: {e}")


# ── S3 Tests ───────────────────────────────────────────────────────────────────
class TestS3Upload:

    def test_file_exists_in_s3(self, uploaded_file):
        """The file we uploaded should actually be in the bucket."""
        response = s3.head_object(Bucket=BUCKET, Key=uploaded_file['file_key'])
        assert response['ResponseMetadata']['HTTPStatusCode'] == 200, \
            f"Expected HTTP 200 from S3 head_object, got {response['ResponseMetadata']['HTTPStatusCode']}"

    def test_s3_file_size_is_correct(self, uploaded_file):
        """S3 should report the same byte count we uploaded."""
        response = s3.head_object(Bucket=BUCKET, Key=uploaded_file['file_key'])
        assert response['ContentLength'] == uploaded_file['file_size'], (
            f"Size mismatch: uploaded {uploaded_file['file_size']} bytes "
            f"but S3 reports {response['ContentLength']} bytes"
        )


# ── DynamoDB Tests ─────────────────────────────────────────────────────────────
class TestDynamoDBRecord:

    def test_dynamo_item_was_created(self, uploaded_file):
        """Lambda should have written a record to DynamoDB within 30 seconds."""
        item = wait_for_dynamo_item(uploaded_file['file_key'], timeout=30)
        assert item is not None, (
            f"No DynamoDB item found for '{uploaded_file['file_key']}' after 30 seconds. "
            "Check that the S3 trigger is configured and the Lambda ran without errors."
        )

    def test_dynamo_file_name_matches(self, uploaded_file):
        """file_name in DynamoDB should match the S3 object key."""
        item = wait_for_dynamo_item(uploaded_file['file_key'])
        assert item is not None
        assert item['file_name'] == uploaded_file['file_key'], \
            f"file_name mismatch: expected '{uploaded_file['file_key']}', got '{item['file_name']}'"

    def test_dynamo_file_size_matches(self, uploaded_file):
        """file_size in DynamoDB should match the number of bytes uploaded."""
        item = wait_for_dynamo_item(uploaded_file['file_key'])
        assert item is not None
        assert str(item['file_size']) == str(uploaded_file['file_size']), (
            f"file_size mismatch: expected '{uploaded_file['file_size']}', "
            f"got '{item['file_size']}'"
        )

    def test_dynamo_bucket_arn_is_correct(self, uploaded_file):
        """bucket_arn should be a valid S3 ARN containing our bucket name."""
        item = wait_for_dynamo_item(uploaded_file['file_key'])
        assert item is not None
        arn = item.get('bucket_arn', '')
        assert arn.startswith('arn:aws:s3:::'), \
            f"bucket_arn does not look like a valid S3 ARN: '{arn}'"
        assert BUCKET in arn, \
            f"Expected bucket name '{BUCKET}' inside ARN, got: '{arn}'"

    def test_dynamo_upload_datetime_present(self, uploaded_file):
        """upload_datetime should be a non-empty string."""
        item = wait_for_dynamo_item(uploaded_file['file_key'])
        assert item is not None
        dt = item.get('upload_datetime', '')
        assert dt, "upload_datetime is missing or empty in DynamoDB item"

    def test_dynamo_etag_present(self, uploaded_file):
        """etag should be a non-empty string."""
        item = wait_for_dynamo_item(uploaded_file['file_key'])
        assert item is not None
        etag = item.get('etag', '')
        assert etag, "etag is missing or empty in DynamoDB item"

    def test_dynamo_all_five_fields_present(self, uploaded_file):
        """All 5 required fields must exist in the DynamoDB item."""
        required = ['file_name', 'file_size', 'upload_datetime', 'bucket_arn', 'etag']
        item = wait_for_dynamo_item(uploaded_file['file_key'])
        assert item is not None
        for field in required:
            assert field in item, f"Required field '{field}' is missing from DynamoDB item"


# ── Multiple-file Test ─────────────────────────────────────────────────────────
class TestMultipleUploads:

    def test_two_separate_files_both_recorded(self):
        """Upload two different files and verify both land in DynamoDB."""
        uid   = str(uuid.uuid4())[:8]
        keys  = [f"multi_{uid}_one.json", f"multi_{uid}_two.json"]

        for key in keys:
            body = json.dumps({"file": key}).encode('utf-8')
            s3.put_object(Bucket=BUCKET, Key=key, Body=body)

        for key in keys:
            item = wait_for_dynamo_item(key, timeout=30)
            assert item is not None, \
                f"DynamoDB item for '{key}' not found within 30 seconds"
            assert item['file_name'] == key, \
                f"file_name mismatch for '{key}': got '{item['file_name']}'"

        # Cleanup
        for key in keys:
            try:
                s3.delete_object(Bucket=BUCKET, Key=key)
            except Exception:
                pass