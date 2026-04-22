import json
import boto3
from decimal import Decimal
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource('dynamodb')
users_table = dynamodb.Table('users')
auctions_table = dynamodb.Table('auctions')
bids_table = dynamodb.Table('bids')

CORS_HEADERS = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Allow-Methods': 'OPTIONS,PUT,GET',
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
        body = json.loads(event.get('body') or '{}')
        auction_id = body.get('auctionId')

        if not auction_id:
            return {
                'statusCode': 400,
                'headers': CORS_HEADERS,
                'body': json.dumps({'error': 'auctionId is required'})
            }

        # Get the auction
        auction_resp = auctions_table.get_item(Key={'auctionId': auction_id})
        auction = auction_resp.get('Item')

        if not auction:
            return {
                'statusCode': 404,
                'headers': CORS_HEADERS,
                'body': json.dumps({'error': 'Auction not found'})
            }

        if auction.get('auctionStatus') != 'open':
            return {
                'statusCode': 400,
                'headers': CORS_HEADERS,
                'body': json.dumps({'error': 'Auction is not open'})
            }

        # Get the highest bid
        bids_resp = bids_table.query(
            KeyConditionExpression=Key('auctionId').eq(auction_id),
            ScanIndexForward=False,
            Limit=1
        )
        bids = bids_resp.get('Items', [])

        if not bids:
            return {
                'statusCode': 400,
                'headers': CORS_HEADERS,
                'body': json.dumps({'error': 'No bids placed on this auction'})
            }

        highest_bid = bids[0]
        winning_bid_amt = highest_bid['bidAmt']
        winning_user_id = highest_bid['userId']

        # Check reserve is met
        if winning_bid_amt < auction['reserve']:
            return {
                'statusCode': 400,
                'headers': CORS_HEADERS,
                'body': json.dumps({'error': 'Reserve price not met'})
            }

        # Use a DynamoDB transaction to ensure all-or-nothing
        client = boto3.client('dynamodb')
        client.transact_write_items(
            TransactItems=[
                {
                    'Update': {
                        'TableName': 'auctions',
                        'Key': {
                            'auctionId': {'S': auction_id}
                        },
                        'UpdateExpression': 'SET auctionStatus = :closed, winningUserId = :winner',
                        'ConditionExpression': 'auctionStatus = :open',
                        'ExpressionAttributeValues': {
                            ':closed': {'S': 'closed'},
                            ':winner': {'S': winning_user_id},
                            ':open': {'S': 'open'}
                        }
                    }
                },
                {
                    'Update': {
                        'TableName': 'users',
                        'Key': {
                            'userId': {'S': winning_user_id}
                        },
                        'UpdateExpression': 'SET acctBalance = acctBalance - :amt',
                        'ConditionExpression': 'acctBalance >= :amt',
                        'ExpressionAttributeValues': {
                            ':amt': {'N': str(winning_bid_amt)}
                        }
                    }
                }
            ]
        )

        return {
            'statusCode': 200,
            'headers': CORS_HEADERS,
            'body': json.dumps({
                'message': 'Auction closed successfully',
                'winningUserId': winning_user_id
            })
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': CORS_HEADERS,
            'body': json.dumps({'error': str(e)})
        }
