import json
import uuid
import boto3
from decimal import Decimal

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('users')

CORS_HEADERS = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Allow-Methods': 'OPTIONS,POST,GET',
}

def lambda_handler(event, context):
    try:
        body = json.loads(event.get('body') or '{}')
        name = body.get('name')
        acct_balance = body.get('acctBalance')
        user_id = body.get('userId', str(uuid.uuid4()))

        if not name or acct_balance is None:
            return {
                'statusCode': 400,
                'headers': CORS_HEADERS,
                'body': json.dumps({'error': 'name and acctBalance are required'})
            }

        item = {
            'userId': user_id,
            'name': name,
            'acctBalance': Decimal(str(acct_balance)),
        }
        table.put_item(Item=item)

        return {
            'statusCode': 200,
            'headers': CORS_HEADERS,
            'body': json.dumps({'message': 'User created successfully'})
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': CORS_HEADERS,
            'body': json.dumps({'error': str(e)})
        }
