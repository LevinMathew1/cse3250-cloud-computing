# TA HW06 Instructions

## Run the app locally (without Docker)

```bash
cd hw06
pip install -r requirements.txt
python app.py
# Visit http://localhost:8000
```

## Run the app locally (with Docker)

```bash
docker run -v ~/.aws/credentials:/root/.aws/credentials:ro -p 8000:8000 hw06-python-flask-mathew-levin-lgm19004
```

## Docker Commands

### Login to ECR
```bash
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 411984915796.dkr.ecr.us-east-1.amazonaws.com
```

### Build the image
```bash
docker build --platform linux/amd64 -t hw06-python-flask-mathew-levin-lgm19004 .
```

### Tag the image for ECR
```bash
docker tag hw06-python-flask-mathew-levin-lgm19004:latest 411984915796.dkr.ecr.us-east-1.amazonaws.com/hw06-app-repo:latest
```

### Push the image to ECR
```bash
docker push 411984915796.dkr.ecr.us-east-1.amazonaws.com/hw06-app-repo:latest
```

## ECS Details
- Cluster: `hw06-cluster`
- Service: `hw06-service`
- Task Definition: `hw06-url-shortener`
- ECR Repo: `411984915796.dkr.ecr.us-east-1.amazonaws.com/hw06-app-repo`

## Notes
- AWS credentials must be refreshed from Learner Lab before running any AWS commands.
- The app runs on port 8000.
- DynamoDB table: `hw06-urls` (partition key: `key`)
