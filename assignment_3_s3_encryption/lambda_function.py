import boto3
from botocore.exceptions import ClientError
import json

def lambda_handler(event, context):
    # Initialize the S3 client
    s3 = boto3.client('s3')
    
    try:
        # 1. List all S3 buckets in the account
        response = s3.list_buckets()
        buckets = response.get('Buckets', [])
    except Exception as e:
        error_msg = f"Error listing S3 buckets: {e}"
        print(error_msg)
        return {
            'statusCode': 500,
            'body': json.dumps({'error': error_msg})
        }
        
    print(f"Total buckets found in account: {len(buckets)}")
    
    unencrypted_buckets = []
    encrypted_buckets = []
    error_buckets = []
    
    for bucket in buckets:
        bucket_name = bucket['Name']
        try:
            # 2. Retrieve the encryption configuration of the bucket
            enc_response = s3.get_bucket_encryption(Bucket=bucket_name)
            # If the request succeeds, encryption is configured. Log configuration details.
            rules = enc_response.get('ServerSideEncryptionConfiguration', {}).get('Rules', [])
            encrypted_buckets.append(bucket_name)
            print(f"Bucket '{bucket_name}': ENCRYPTED. Rules: {rules}")
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code')
            if error_code == 'ServerSideEncryptionConfigurationNotFoundError':
                # This specific error indicates that the bucket has no encryption configured (unencrypted)
                unencrypted_buckets.append(bucket_name)
                print(f"WARNING: Bucket '{bucket_name}': NOT ENCRYPTED.")
            elif error_code == 'AccessDenied':
                error_buckets.append({'bucket': bucket_name, 'reason': 'AccessDenied'})
                print(f"ERROR: Access Denied when checking encryption for bucket '{bucket_name}'. Ensure appropriate IAM permissions.")
            else:
                error_buckets.append({'bucket': bucket_name, 'reason': str(e)})
                print(f"ERROR: Could not fetch encryption status for bucket '{bucket_name}': {e}")
                
    # 3. Print out audit summary for logging
    print("\n================ AUDIT SUMMARY ================")
    print(f"Total Buckets Audited : {len(buckets)}")
    print(f"Encrypted Buckets     : {len(encrypted_buckets)}")
    print(f"Unencrypted Buckets   : {len(unencrypted_buckets)}")
    print(f"Failed to Audit       : {len(error_buckets)}")
    print(f"List of Unencrypted Buckets: {unencrypted_buckets}")
    print("===============================================\n")
    
    return {
        'statusCode': 200,
        'body': json.dumps({
            'total_audited': len(buckets),
            'encrypted_count': len(encrypted_buckets),
            'unencrypted_count': len(unencrypted_buckets),
            'unencrypted_buckets': unencrypted_buckets,
            'errors': error_buckets
        })
    }
