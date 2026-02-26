import json
import boto3
import logging
from datetime import datetime, timezone
import os 
# Set up logger - this sends output to CloudWatch automatically
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Connect to DynamoDB
dynamodb = boto3.resource('dynamodb')


TABLE_NAME = os.environ.get('DYNAMO_TABLE_NAME')


def write_to_dynamo(event, context):
    """
    Triggered by S3 'ObjectCreated' events.
    Reads file metadata from the event and writes it to DynamoDB.
    """
    table = dynamodb.Table(TABLE_NAME)

    logger.info("Lambda triggered. Full event received from S3:")
    logger.info(json.dumps(event))

    for record in event.get('Records', []):

        # --- Extract metadata from the S3 event ---
        bucket_name = record['s3']['bucket']['name']
        object_key  = record['s3']['object']['key']
        file_size   = str(record['s3']['object'].get('size', 0))
        etag        = record['s3']['object'].get('eTag', '').replace('"', '')
        event_time  = record.get('eventTime', datetime.now(timezone.utc).isoformat())
        bucket_arn  = f"arn:aws:s3:::{bucket_name}"

        # --- Build the item to write to DynamoDB ---
        item = {
            'file_name':        object_key,
            'file_size':        file_size,
            'upload_datetime':  event_time,
            'bucket_arn':       bucket_arn,
            'etag':             etag
        }

        # --- Log to CloudWatch (required by assignment) ---
        logger.info("Writing the following metadata to DynamoDB:")
        logger.info(f"  file_name:       {object_key}")
        logger.info(f"  file_size:       {file_size} bytes")
        logger.info(f"  upload_datetime: {event_time}")
        logger.info(f"  bucket_arn:      {bucket_arn}")
        logger.info(f"  etag:            {etag}")

        # --- Write to DynamoDB ---
        table.put_item(Item=item)

        logger.info(f"SUCCESS: Item for '{object_key}' written to table '{TABLE_NAME}'")

    return {
        'statusCode': 200,
        'body': json.dumps('Metadata written to DynamoDB successfully.')
    }