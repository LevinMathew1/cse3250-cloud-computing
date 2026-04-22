import json
import boto3
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource('dynamodb')
bids_table = dynamodb.Table('bids')

def lambda_handler(event, context):
    records = event if isinstance(event, list) else event.get('Records', [])

    for record in records:
        if record.get('eventName') == 'MODIFY':
            new_image = record.get('dynamodb', {}).get('NewImage', {})
            old_image = record.get('dynamodb', {}).get('OldImage', {})

            old_status = old_image.get('auctionStatus', {}).get('S', '')
            new_status = new_image.get('auctionStatus', {}).get('S', '')

            if old_status == 'open' and new_status == 'closed':
                auction_id = new_image.get('auctionId', {}).get('S', 'unknown')
                winning_user_id = new_image.get('winningUserId', {}).get('S', 'unknown')
                item_name = new_image.get('itemName', {}).get('S', 'unknown')

                bid_amt = 'unknown'
                try:
                    resp = bids_table.query(
                        KeyConditionExpression=Key('auctionId').eq(auction_id),
                        ScanIndexForward=False,
                        Limit=1
                    )
                    if resp.get('Items'):
                        bid_amt = str(resp['Items'][0]['bidAmt'])
                except Exception:
                    pass

                print(f"Auction {auction_id} has is now closed. User {winning_user_id} wins {item_name} with a bid of {bid_amt}")

    return {
        'statusCode': 200,
        'body': json.dumps('Logged successfully')
    }
