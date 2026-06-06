import boto3
import os
import json
from datetime import datetime, timezone, timedelta

def lambda_handler(event, context):
    # Initialize the S3 client
    s3 = boto3.client('s3')
    
    # 1. Retrieve the target bucket name
    # Checks environment variables first, then checks event payload
    bucket_name = os.environ.get('BUCKET_NAME')
    if not bucket_name:
        bucket_name = event.get('bucket_name')
        
    if not bucket_name:
        error_msg = "Error: S3 bucket name not specified. Set the 'BUCKET_NAME' environment variable or provide 'bucket_name' in the test event payload."
        print(error_msg)
        return {
            'statusCode': 400,
            'body': json.dumps({'error': error_msg})
        }
        
    print(f"Target S3 Bucket for cleanup: {bucket_name}")
    
    # 2. Define the threshold date (30 days ago)
    now = datetime.now(timezone.utc)
    threshold_date = now - timedelta(days=30)
    print(f"Cleanup threshold date: {threshold_date.isoformat()} (Deleting files modified before this time)")
    
    deleted_objects = []
    
    try:
        # Use paginator to handle buckets containing more than 1000 objects
        paginator = s3.get_paginator('list_objects_v2')
        pages = paginator.paginate(Bucket=bucket_name)
        
        objects_to_delete = []
        
        for page in pages:
            if 'Contents' in page:
                for obj in page['Contents']:
                    key = obj['Key']
                    last_modified = obj['LastModified']  # datetime object with tzinfo
                    
                    if last_modified < threshold_date:
                        objects_to_delete.append({'Key': key})
                        
        # S3 delete_objects API allows deleting up to 1000 objects at a time
        if objects_to_delete:
            print(f"Found {len(objects_to_delete)} objects older than 30 days.")
            
            # Batch delete in chunks of 1000
            for i in range(0, len(objects_to_delete), 1000):
                batch = objects_to_delete[i:i+1000]
                s3.delete_objects(
                    Bucket=bucket_name,
                    Delete={
                        'Objects': batch,
                        'Quiet': True
                    }
                )
                for item in batch:
                    deleted_objects.append(item['Key'])
                    print(f"Deleted: {item['Key']}")
                    
            print(f"Cleanup complete. Successfully deleted {len(deleted_objects)} objects from bucket '{bucket_name}'.")
        else:
            print(f"No objects older than 30 days found in bucket '{bucket_name}'.")
            
    except Exception as e:
        print(f"Error during S3 cleanup execution on bucket '{bucket_name}': {e}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
        
    return {
        'statusCode': 200,
        'body': json.dumps({
            'bucket_name': bucket_name,
            'deleted_count': len(deleted_objects),
            'deleted_objects': deleted_objects
        })
    }
