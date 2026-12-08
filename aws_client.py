
import boto3
import os

AWS_REGION = "eu-north-1"
ENDPOINT_NAME = "imvex-image-endpoint"

def get_sagemaker_client():
    return boto3.client(
        "sagemaker-runtime",
        region_name=AWS_REGION
    )
