aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 423685520297.dkr.ecr.us-east-1.amazonaws.com

docker build --platform linux/amd64 --provenance=false -t repofinal .

docker tag repofinal:latest 423685520297.dkr.ecr.us-east-1.amazonaws.com/repofinal:latest

docker push 423685520297.dkr.ecr.us-east-1.amazonaws.com/repofinal:latest

