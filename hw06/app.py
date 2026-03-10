import hashlib
import logging
import os

import boto3
from botocore.exceptions import ClientError
from flask import Flask, redirect, render_template, request

# Logging to stdout works in all environments:
# - locally: prints to console
# - Docker: visible via `docker logs`
# - ECS: forwarded to CloudWatch automatically
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

TABLE_NAME = os.environ.get("DYNAMO_TABLE_NAME", "url-shortener")
AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")
DYNAMO_ENDPOINT = os.environ.get("DYNAMO_ENDPOINT_URL")  # used for local DynamoDB

dynamodb = boto3.resource(
    "dynamodb",
    region_name=AWS_REGION,
    endpoint_url=DYNAMO_ENDPOINT or None,
)
table = dynamodb.Table(TABLE_NAME)


def shorten(long_url: str) -> str:
    """Return first 7 characters of the MD5 hash of long_url."""
    return hashlib.md5(long_url.encode()).hexdigest()[:7]


def get_all_urls():
    """Scan the DynamoDB table and return all items."""
    try:
        response = table.scan()
        return response.get("Items", [])
    except ClientError as e:
        logger.error("DynamoDB scan failed: %s", e)
        return []


def put_url(short_id: str, long_url: str):
    """Write a short_id -> long_url mapping to DynamoDB."""
    table.put_item(Item={"short_id": short_id, "long_url": long_url})


@app.route("/", methods=["GET", "POST"])
def index():
    message = None
    short_url = None

    if request.method == "POST":
        long_url = request.form.get("long_url", "").strip()
        if long_url:
            short_id = shorten(long_url)
            put_url(short_id, long_url)
            logger.info("Generated short_id=%s for long_url=%s", short_id, long_url)
            base = request.host_url.rstrip("/")
            short_url = f"{base}/{short_id}"
            message = f"Shortened URL: {short_url}"

    items = get_all_urls()
    return render_template("index.html", message=message, short_url=short_url, items=items)


@app.route("/<short_id>")
def redirect_to_long(short_id):
    try:
        response = table.get_item(Key={"short_id": short_id})
        item = response.get("Item")
        if item:
            long_url = item["long_url"]
            logger.info("Redirecting short_id=%s to long_url=%s", short_id, long_url)
            return redirect(long_url, code=301)
    except ClientError as e:
        logger.error("DynamoDB get_item failed: %s", e)

    return "Short URL not found", 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=False)
