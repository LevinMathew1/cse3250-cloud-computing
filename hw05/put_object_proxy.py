import json
import boto3
import logging

logger = logging.getLogger()
logger.setLevel("INFO")

def hw05_put_object_proxy(event, context):
    s3 = boto3.client('s3')
    bucket = event["pathParameters"]["bucket-name"]
    key = event["pathParameters"]["object-name"]
    body = event.get('body', '{}')
    if isinstance(body, dict):
        body = json.dumps(body)
    s3.put_object(
        Bucket=bucket,
        Key=key,
        Body=body,
        ContentType='application/json'
    )
    logger.info(f"Uploaded object to bucket: {bucket}")
    logger.info(f"Object key: {key}")
    return {
        'statusCode': 200,
        'body': json.dumps({
            'message': f"Object {key} uploaded to {bucket}"
        })
    }