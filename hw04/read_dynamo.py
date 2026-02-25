import json
import boto3
import logging
import os
from boto3.dynamodb.conditions import Key
from decimal import Decimal

# Set up logger - sends output to CloudWatch automatically
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Connect to DynamoDB
dynamodb = boto3.resource('dynamodb')

# Table name from environment variable
TABLE_NAME = os.environ.get('DYNAMO_TABLE_NAME')


class DecimalEncoder(json.JSONEncoder):
    """DynamoDB returns numbers as Decimal - this converts them to strings for JSON."""
    def default(self, obj):
        if isinstance(obj, Decimal):
            return str(obj)
        return super().default(obj)


def read_from_dynamo(event, context):
    """
    Invoked via Lambda Function URL in the browser.
    - With ?name=filename  --> queries DynamoDB for that specific file
    - With no query string --> scans and returns all items
    """
    table = dynamodb.Table(TABLE_NAME)

    logger.info("Lambda triggered. Full event:")
    logger.info(json.dumps(event))

    # Safely get query string parameters
    query_params = event.get('queryStringParameters') or {}
    name = query_params.get('name')

    if name:
        # --- QUERY: look up a specific file by file_name ---
        logger.info(f"Query mode: searching for file_name = '{name}'")
        response = table.query(
            KeyConditionExpression=Key('file_name').eq(name)
        )
        items = response.get('Items', [])
        logger.info(f"Query returned {len(items)} item(s)")
    else:
        # --- SCAN: return everything in the table ---
        logger.info("Scan mode: returning all items in the table")
        response = table.scan()
        items = response.get('Items', [])
        logger.info(f"Scan returned {len(items)} item(s)")

    # Build the response in the exact required format
    formatted_items = []
    for item in items:
        formatted_items.append({
            'bucket_arn':       item.get('bucket_arn', ''),
            'eTag':             item.get('etag', ''),
            'file_name':        item.get('file_name', ''),
            'upload_datetime':  item.get('upload_datetime', ''),
            'file_size':        str(item.get('file_size', ''))
        })

    result = {'items': formatted_items}
    logger.info(f"Returning {len(formatted_items)} item(s) to caller")

    return {
        'statusCode': 200,
        'headers': {
            'Content-Type': 'application/json'
        },
        'body': json.dumps(result, cls=DecimalEncoder, indent=2)
    }