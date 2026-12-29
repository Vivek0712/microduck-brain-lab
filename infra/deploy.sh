#!/bin/sh
# Puts Brain Lab online.   AWS_PROFILE=... ZONE=<Route 53 zone id> sh infra/deploy.sh [all|site]
set -eu
cd "$(dirname "$0")/.."; export AWS_REGION=us-east-1; STACK=brainlab
[ "${1:-all}" = all ] && aws cloudformation deploy --stack-name $STACK --template-file infra/stack.yaml --capabilities CAPABILITY_IAM --no-fail-on-empty-changeset --parameter-overrides Zone="$ZONE"
BUCKET=$(aws cloudformation describe-stacks --stack-name $STACK --query "Stacks[0].Outputs[?OutputKey=='Bucket'].OutputValue" --output text)
aws s3 sync site "s3://$BUCKET" --delete --exclude ".DS_Store" --only-show-errors
echo "online: https://brain.sparrowdecider.com"
