import json
import boto3
import logging

logger = logging.getLogger()
logger.setLevel("INFO")

def hw05_list_objects_proxy(event, context):
    s3 = boto3.client('s3')
    bucket = event["pathParameters"]["bucket-name"]
    response = s3.list_objects_v2(Bucket=bucket)
    object_names = [obj['Key'] for obj in response.get('Contents', [])]
    logger.info(f"Listed objects in bucket: {bucket}")
    logger.info(f"Object count: {len(object_names)}")
    return {
        'statusCode': 200,
        'body': json.dumps({
            'count': len(object_names),
            'objects': object_names
        })
    }
