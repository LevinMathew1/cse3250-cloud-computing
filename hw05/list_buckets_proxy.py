import json
import boto3
import csv
import io
import logging

logger = logging.getLogger()
logger.setLevel("INFO")

def list_buckets_csv_string(event, context):
    s3 = boto3.client('s3')
    response = s3.list_buckets()

    data = io.StringIO()
    writer = csv.writer(data)
    writer.writerow(['Bucket Name'])
    for bucket in response['Buckets']:
        writer.writerow([bucket['Name']])

    new_data = data.getvalue()
    data.close()
    logger.info(new_data)

    return {
        'statusCode': 200,
        'body': new_data
}
    