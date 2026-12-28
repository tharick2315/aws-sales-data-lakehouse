#!/bin/bash
# DELETES the bucket, all its data and the IAM user/role. Terminate EC2 first.
BUCKET=${1:?bucket name required}
read -p "Type the bucket name to confirm deletion: " answer
[ "$answer" = "$BUCKET" ] || exit 1
aws s3 rb "s3://$BUCKET" --force
for key in $(aws iam list-access-keys --user-name sales-onprem \
    --query 'AccessKeyMetadata[].AccessKeyId' --output text); do
  aws iam delete-access-key --user-name sales-onprem --access-key-id "$key"
done
aws iam delete-user-policy --user-name sales-onprem --policy-name bronze-upload
aws iam delete-user --user-name sales-onprem
aws iam remove-role-from-instance-profile --instance-profile-name sales-ec2 --role-name sales-ec2
aws iam delete-instance-profile --instance-profile-name sales-ec2
aws iam delete-role-policy --role-name sales-ec2 --policy-name medallion-s3
aws iam delete-role --role-name sales-ec2
