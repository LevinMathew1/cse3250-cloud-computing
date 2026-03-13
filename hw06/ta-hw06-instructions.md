# HW06 TA Instructions

**Run locally (no Docker)**
```
pip install -r requirements.txt
python app.py
```
Visit http://localhost:8000

**Run locally (Docker)**
```
docker run -v ~/.aws/credentials:/root/.aws/credentials:ro -p 8000:8000 hw06-python-flask-mathew-levin-lgm19004
```

**Build and push to ECR**
```
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 411984915796.dkr.ecr.us-east-1.amazonaws.com
docker build --platform linux/amd64 -t hw06-python-flask-mathew-levin-lgm19004 .
docker tag hw06-python-flask-mathew-levin-lgm19004:latest 411984915796.dkr.ecr.us-east-1.amazonaws.com/hw06-app-repo:latest
docker push 411984915796.dkr.ecr.us-east-1.amazonaws.com/hw06-app-repo:latest
```

Cluster: hw06-cluster | Service: hw06-service | Task: hw06-url-shortener | Port: 8000 | DynamoDB: hw06-urls (key: key)
