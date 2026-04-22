import json

def lambda_handler(event, context):
    # EventBridge Pipes sends records as a list directly
    records = event if isinstance(event, list) else event.get('Records', [])
    
    for record in records:
        if record.get('eventName') == 'MODIFY':
            new_image = record.get('dynamodb', {}).get('NewImage', {})
            old_image = record.get('dynamodb', {}).get('OldImage', {})

            old_status = old_image.get('auctionStatus', {}).get('S', '')
            new_status = new_image.get('auctionStatus', {}).get('S', '')

            if old_status == 'OPEN' and new_status == 'CLOSED':
                auction_id = new_image.get('auctionId', {}).get('S', 'unknown')
                winning_user_id = new_image.get('winningUserId', {}).get('S', 'unknown')
                item_name = new_image.get('itemName', {}).get('S', 'unknown')

                # Get the winning bid amount from the bids table
                print(f"Auction {auction_id} has is now closed. User {winning_user_id} wins {item_name} with a bid of N/A")

    return {
        'statusCode': 200,
        'body': json.dumps('Logged successfully')
    }