# CSE 3250 — Cloud Computing @ UConn

Assignments from my cloud computing class. We started with basic Python stuff and worked our way up to building serverless apps on AWS. By the end it was pretty involved — full serverless backends with multiple Lambda functions, DynamoDB, API Gateway, the whole thing.

## What I used

- **Python** — everything is in Python
- **Flask** — used for a couple of the web-facing assignments
- **boto3** — AWS SDK, used constantly once we got into cloud stuff
- **AWS Lambda** — serverless functions for the later assignments
- **AWS DynamoDB** — the go-to database for most of the backend work
- **AWS S3** — file storage and static site hosting
- **AWS Step Functions** — used for an orchestration assignment (banking state machine)
- **Docker + ECS** — containerized and deployed a Flask app
- **AWS SAM** — infrastructure-as-code for spinning up the serverless stack
- **API Gateway** — wired up to Lambda for the REST API assignments
- **pytest** — testing in the SAM assignment

## Assignments

- **HW01** — Python calculator, just getting warmed up
- **HW02** — Flask app for file uploads with metadata tracking
- **HW03** — S3 basics: uploading, listing, and downloading objects with boto3
- **HW04** — DynamoDB: reading and writing data, basic querying
- **HW05** — S3 + API Gateway proxy integration
- **HW06** — URL shortener built with Flask and DynamoDB, containerized with Docker and pushed to ECS
- **HW07** — S3 bucket policies and locking things down
- **HW08** — Step Functions state machine for a banking app (deposits/withdrawals) backed by DynamoDB
- **HW09** — Full SAM project: Lambda functions, DynamoDB table, S3 static site, API Gateway, tests
- **HW10** — Serverless auction platform with 7 Lambda functions handling users, auctions, and bids on DynamoDB

## Branches

Each assignment has its own feature branch (`feature-hw01` through `feature-hw10`). The `main` branch tracks what was merged throughout the semester.
