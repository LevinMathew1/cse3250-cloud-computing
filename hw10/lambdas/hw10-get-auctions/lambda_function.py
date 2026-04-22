import json
import boto3
from decimal import Decimal

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('auctions')

CORS_HEADERS = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Allow-Methods': 'OPTIONS,POST,GET',
}

class DecimalEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, Decimal):
            if o == int(o):
                return int(o)
            return float(o)
        return super().default(o)

def convert_auction(item):
    result = {
        'auctionId': item.get('auctionId'),
        'itemName': item.get('itemName'),
        'reserve': item.get('reserve'),
        'description': item.get('description'),
        'auctionStatus': item.get('auctionStatus'),
        'winningUserId': item.get('winningUserId') if item.get('winningUserId') else None,
    }
    return result

def lambda_handler(event, context):
    try:
        path_params = event.get('pathParameters') or {}
        auction_id = path_params.get('auctionId')

        if auction_id:
            resp = table.get_item(Key={'auctionId': auction_id})
            item = resp.get('Item')
            if not item:
                return {
                    'statusCode': 404,
                    'headers': CORS_HEADERS,
                    'body': json.dumps({'error': 'auction not found'})
                }
            return {
                'statusCode': 200,
                'headers': CORS_HEADERS,
                'body': json.dumps(convert_auction(item), cls=DecimalEncoder)
            }
        else:
            resp = table.scan()
            items = [convert_auction(i) for i in resp.get('Items', [])]
            return {
                'statusCode': 200,
                'headers': CORS_HEADERS,
                'body': json.dumps(items, cls=DecimalEncoder)
            }
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': CORS_HEADERS,
            'body': json.dumps({'error': str(e)})
        }
