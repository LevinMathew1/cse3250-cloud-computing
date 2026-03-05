import json
import boto3
import logging

logger = logging.getLogger()
logger.setLevel("INFO")

def hw05_list_buckets_proxy(event, context):
    s3 = boto3.client('s3')
    response = s3.list_buckets()
    bucket_names = [bucket['Name'] for bucket in response.get('Buckets', [])]
    logger.info(f"Listed buckets in account")
    logger.info(f"Bucket count: {len(bucket_names)}")
    return {
        'statusCode': 200,
        'body': json.dumps({
            'count': len(bucket_names),
            'buckets': bucket_names
        })
    }
