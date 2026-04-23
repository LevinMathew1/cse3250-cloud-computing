import json
import uuid
import boto3
from decimal import Decimal

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('auctions')

CORS_HEADERS = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Allow-Methods': 'OPTIONS,POST,GET',
}

def lambda_handler(event, context):
    try:
        body = json.loads(event.get('body') or '{}')
        item_name = body.get('itemName')
        reserve = body.get('reserve')
        description = body.get('description', '')

        if not item_name or reserve is None:
            return {
                'statusCode': 400,
                'headers': CORS_HEADERS,
                'body': json.dumps({'error': 'itemName and reserve are required'})
            }

        auction_id = str(uuid.uuid4())
        item = {
            'auctionId': auction_id,
            'itemName': item_name,
            'reserve': Decimal(str(reserve)),
            'description': description,
            'auctionStatus': 'OPEN',
            'winningUserId': '',
        }
        table.put_item(Item=item)

        return {
            'statusCode': 200,
            'headers': CORS_HEADERS,
            'body': json.dumps({
                'auctionId': auction_id,
                'itemName': item_name,
                'reserve': float(reserve),
                'description': description,
                'auctionStatus': 'OPEN',
                'winningUserId': '',
            })
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': CORS_HEADERS,
            'body': json.dumps({'error': str(e)})
        }
