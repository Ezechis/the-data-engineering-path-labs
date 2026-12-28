"""Two tools that think our depot is Amazon's. (Second reading. It needs: pip install boto3==1.45.8)

    python3 other_tools.py boto     Amazon's own library for Python
    python3 other_tools.py duck     DuckDB, which fetches its part for depots the first time
"""

import os
import sys

ADDRESS = os.environ.get("DEPOT", "http://127.0.0.1:8929")
# The depot asks for no password, but the tools insist on having one. These two words open nothing.
KEY, SECRET, REGION = "nobody", "nothing", "us-east-1"


def boto() -> None:
    import boto3
    from botocore.config import Config
    from botocore.exceptions import ClientError

    s3 = boto3.client("s3", endpoint_url=ADDRESS, region_name=REGION, aws_access_key_id=KEY, aws_secret_access_key=SECRET,
                      config=Config(s3={"addressing_style": "path"}))
    s3.put_object(Bucket="naija", Key="letters/first.txt", Body=b"Good morning, depot.")
    print(s3.get_object(Bucket="naija", Key="letters/first.txt", Range="bytes=5-11")["Body"].read())
    try:
        s3.put_object(Bucket="naija", Key="letters/first.txt", Body=b"Good night.", IfNoneMatch="*")
    except ClientError as error:
        print(error.response["ResponseMetadata"]["HTTPStatusCode"], error.response["Error"]["Message"])
    listed = s3.list_objects_v2(Bucket="naija", Prefix="large/", Delimiter="/")
    print([folder["Prefix"] for folder in listed["CommonPrefixes"]])


def duck() -> None:
    import duckdb

    duckdb.sql("INSTALL httpfs")
    duckdb.sql("LOAD httpfs")
    duckdb.sql(f"""CREATE SECRET (TYPE s3, KEY_ID '{KEY}', SECRET '{SECRET}', REGION '{REGION}',
                   ENDPOINT '{ADDRESS.removeprefix("http://")}', USE_SSL false, URL_STYLE 'path')""")
    print(duckdb.sql("""
        SELECT symbol, sum(quantity) AS shares
        FROM read_parquet('s3://naija/large/*/*.parquet', hive_partitioning = true)
        WHERE month = '2026-03'
        GROUP BY symbol ORDER BY shares DESC LIMIT 3"""))


if __name__ == "__main__":
    {"boto": boto, "duck": duck}[sys.argv[1]]()
