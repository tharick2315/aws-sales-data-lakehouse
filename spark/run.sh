#!/bin/bash
# Usage: bash spark/run.sh <bucket>
set -e
BUCKET=${1:?bucket name required}
for job in bronze_to_silver silver_to_gold; do
  spark-submit --packages org.apache.hadoop:hadoop-aws:3.3.4 \
    "$(dirname "$0")/$job.py" "$BUCKET"
done
