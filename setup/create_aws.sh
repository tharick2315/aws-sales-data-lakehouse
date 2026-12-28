#!/bin/bash
# Run from the project folder with admin AWS credentials: bash setup/create_aws.sh <bucket>
set -e
BUCKET=${1:?bucket name required}
aws s3api create-bucket --bucket "$BUCKET" --region ap-south-1 \
  --create-bucket-configuration LocationConstraint=ap-south-1

policy() { sed "s/BUCKET_NAME/$BUCKET/g" "iam/$1"; }

aws iam create-user --user-name sales-onprem
aws iam put-user-policy --user-name sales-onprem --policy-name bronze-upload \
  --policy-document "$(policy onprem-policy.json)"

aws iam create-role --role-name sales-ec2 \
  --assume-role-policy-document file://iam/ec2-trust.json
aws iam put-role-policy --role-name sales-ec2 --policy-name medallion-s3 \
  --policy-document "$(policy ec2-policy.json)"
aws iam create-instance-profile --instance-profile-name sales-ec2
aws iam add-role-to-instance-profile --instance-profile-name sales-ec2 --role-name sales-ec2
