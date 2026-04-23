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
            return float(o)
        return super().default(o)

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
                'body': json.dumps(item, cls=DecimalEncoder)
            }
        else:
            resp = table.scan()
            return {
                'statusCode': 200,
                'headers': CORS_HEADERS,
                'body': json.dumps(resp.get('Items', []), cls=DecimalEncoder)
            }
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': CORS_HEADERS,
            'body': json.dumps({'error': str(e)})
        }
