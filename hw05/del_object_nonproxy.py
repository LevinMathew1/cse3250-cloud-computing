import json
import boto3
import logging

logger = logging.getLogger()
logger.setLevel("INFO")

def hw05_del_object_nonproxy(event, context):
    s3 = boto3.client('s3')
    bucket = event["bucket-name"]
    key = event["object-name"]
    try:
        s3.delete_object(
            Bucket=bucket,
            Key=key
        )
        logger.info(f"Deleted object from bucket: {bucket}")
        logger.info(f"Object key: {key}")
        return f"Success: Deleted object {key} from bucket {bucket}"
    except Exception as e:
        logger.error(f"Error deleting object {key} from bucket {bucket}: {str(e)}")
        return f"Error: Failed to delete object {key} from bucket {bucket}. {str(e)}"
