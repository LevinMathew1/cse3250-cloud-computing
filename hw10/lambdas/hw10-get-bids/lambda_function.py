import json
import boto3
from decimal import Decimal
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('bids')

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

def lambda_handler(event, context):
    try:
        params = event.get('queryStringParameters') or {}
        auction_id = params.get('auctionId')

        if not auction_id:
            return {
                'statusCode': 400,
                'headers': CORS_HEADERS,
                'body': json.dumps({'error': 'auctionId query parameter is required'})
            }

        resp = table.query(
            KeyConditionExpression=Key('auctionId').eq(auction_id),
            ScanIndexForward=False
        )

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
