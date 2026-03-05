import json
import boto3
import logging

logger = logging.getLogger()
logger.setLevel("INFO")

def hw05_put_object_nonproxy(event, context):
    s3 = boto3.client('s3')
    bucket = event["bucket-name"]
    key = event["object-name"]
    body = event.get('body', '{}')
    if isinstance(body, dict):
        body = json.dumps(body)
    try:
        s3.put_object(
            Bucket=bucket,
            Key=key,
            Body=body,
            ContentType='application/json'
        )
        logger.info(f"Uploaded object to bucket: {bucket}")
        logger.info(f"Object key: {key}")
        return f"Success: Object {key} uploaded to {bucket}"
    except Exception as e:
        logger.error(f"Error uploading object {key} to bucket {bucket}: {str(e)}")
        return f"Error: Failed to upload object {key} to {bucket}. {str(e)}"
