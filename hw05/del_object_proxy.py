import json
import boto3
import logging

logger = logging.getLogger()
logger.setLevel("INFO")

def delete_object(event, context):
    s3 = boto3.client('s3')
    bucket = event["pathParameters"]["bucket-name"]
    key = event["pathParameters"]["object-name"]

    s3.delete_object(
        Bucket=bucket,
        Key=key
    )

    logger.info(f"Deleted object from bucket:{bucket}")
    logger.info(f"Object key:{key}")

    return {
        'statusCode': 200,
        'body': json.dumps({
            'message': 'Object deleted successfully', 
            'Bucket': bucket,
            'Object Key': key
        })
}
    