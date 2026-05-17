
import json
import boto3
import os

def lambda_handler(event, context):
    dynamodb = boto3.resource('dynamodb')
    table_name = os.environ['DYNAMO_TABLE_NAME']
    table = dynamodb.Table(table_name)
    
    body = json.loads(event['body'])
    
    table.put_item(Item=body)
    
    return {
        'statusCode': 200,
        'body': json.dumps({'message': 'Item written successfully', 'item': body})
    }
