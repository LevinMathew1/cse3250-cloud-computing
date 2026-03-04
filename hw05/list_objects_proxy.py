import json
import boto3
import csv
import io
import logging

logger = logging.getLogger()
logger.setLevel("INFO")

def list_objects_csv_string(event, context):
    s3 = boto3.client('s3')
    bucket = event["pathParameters"]["bucket-name"]
    response = s3.list_objects_v2(Bucket=bucket)

    data = io.StringIO()
    writer = csv.writer(data)
    writer.writerow(['Object Key'])
    for obj in response.get('Contents', []):
        writer.writerow([obj['Key']])

    new_data = data.getvalue()
    data.close()
    logger.info(new_data)

    return {
        'statusCode': 200,
        'body': new_data
}
    