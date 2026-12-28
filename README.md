# AWS Sales Data Lakehouse

Moves sales data from an on-premises server to Amazon S3, refines it through Bronze, Silver and Gold layers with PySpark on EC2, and reports on it with Athena.

![Architecture](docs/architecture.svg)

## Tech Stack

Python, PySpark, MySQL, Amazon S3, EC2, IAM, AWS Glue Data Catalog and Athena (region `ap-south-1`).

## Structure

| Folder | Contents |
|---|---|
| `onprem/` | Source data and upload script |
| `spark/` | Bronze to Silver and Silver to Gold jobs |
| `iam/` | Least-privilege policies |
| `athena/` | Table definitions and reports |
| `setup/` | Create and clean up AWS resources |

## Run It

These services can cost money. Set an AWS Budget alert first.

### 1. Create AWS resources

Needs AWS CLI v2 signed in with admin rights. Choose a globally unique bucket name.

```bash
bash setup/create_aws.sh YOUR_BUCKET
aws iam create-access-key --user-name sales-onprem
```

Keep the key private and never commit it.

### 2. Upload from the on-prem server

```bash
mysql -u root -p < onprem/source.sql     # sample data, run once
python3 -m venv .venv && source .venv/bin/activate
pip install -r onprem/requirements.txt
aws configure --profile onprem           # enter the sales-onprem key
export BUCKET=YOUR_BUCKET MYSQL_PASSWORD=your_password
python onprem/upload_to_bronze.py
```

### 3. Transform on EC2

Launch an Ubuntu 24.04 instance (at least 4 GB RAM) with the IAM instance profile `sales-ec2`. Allow SSH from your IP only. On the instance:

```bash
sudo apt update && sudo apt install -y openjdk-17-jdk-headless python3-venv git
git clone YOUR_REPOSITORY_URL sales && cd sales
python3 -m venv .venv && source .venv/bin/activate
pip install pyspark==3.5.4
bash spark/run.sh YOUR_BUCKET
```

### 4. Query with Athena

Set a query result location such as `s3://YOUR_BUCKET/athena-results/`, then run `athena/tables.sql` one statement at a time.

### 5. Clean up

Terminate the EC2 instance, then run `bash setup/cleanup.sh YOUR_BUCKET`. In Athena, run `DROP TABLE` for both tables and then `DROP DATABASE sales`.

## Design Notes

- Bronze keeps every upload unchanged; Silver keeps the newest version of each order ID.
- Each run uploads and reprocesses the full data set, which suits a small project.
- Rows deleted at the source remain in Silver, because older uploads are kept.
- A long-term IAM key is used on-prem for simplicity. Use IAM Roles Anywhere in production.
