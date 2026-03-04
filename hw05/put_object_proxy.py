import json
import boto3
import csv
import io
import logging

logger = logging.getLogger()
logger.setLevel("INFO")

def place_object(event, context):
    s3 = boto3.client('s3')
    bucket = event["pathParameters"]["bucket-name"]
    key = event["pathParameters"]["object-name"]
    body = event.get("body", "")

    s3.put_object(
        Bucket=bucket, 
        Key=key, 
        Body=body,
        ContentType='application/json'
        )

    logger.info(f"Object key:{key}")
    logger.info(f"Object Body:{body}")

    return {
        'statusCode': 200,
        'body': json.dumps({
            'message': 'Object placed successfully', 
            'Bucket': bucket,
            'Object Key': key
        })
}
    