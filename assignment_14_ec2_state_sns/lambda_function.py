import boto3
import os
import json

def lambda_handler(event, context):
    # Initialize the SNS client
    sns = boto3.client('sns')
    
    # 1. Retrieve the SNS Topic ARN from environment variables or event payload
    topic_arn = os.environ.get('SNS_TOPIC_ARN')
    if not topic_arn:
        topic_arn = event.get('sns_topic_arn')
        
    if not topic_arn:
        error_msg = "Error: SNS Topic ARN not specified. Set the 'SNS_TOPIC_ARN' environment variable or provide 'sns_topic_arn' in the test event."
        print(error_msg)
        return {
            'statusCode': 400,
            'body': json.dumps({'error': error_msg})
        }
        
    # 2. Extract EC2 State-change details from EventBridge event payload
    detail = event.get('detail', {})
    instance_id = detail.get('instance-id')
    state = detail.get('state')
    region = event.get('region', 'unknown-region')
    time = event.get('time', 'unknown-time')
    
    # Handle manual test event payloads which might have slightly different names
    if not instance_id:
        instance_id = event.get('instance_id', 'i-manualtest0000000')
    if not state:
        state = event.get('state', 'running (Test)')
        
    print(f"Detected EC2 state change - Instance: {instance_id}, New State: {state}, Region: {region}, Time: {time}")
    
    # 3. Construct user-friendly SNS alert subject and body
    subject = f"AWS Alert: EC2 State changed to {state.upper()}"
    message = (
        f"Hello,\n\n"
        f"This is an automated alert notification from your Serverless Monitoring stack.\n\n"
        f"An Amazon EC2 Instance state-change event has been captured by EventBridge and processed by Lambda:\n"
        f"--------------------------------------------------\n"
        f"EC2 Instance ID : {instance_id}\n"
        f"New State       : {state.upper()}\n"
        f"AWS Region      : {region}\n"
        f"Event Timestamp : {time}\n"
        f"--------------------------------------------------\n\n"
        f"Best regards,\n"
        f"AWS Serverless Monitor"
    )
    
    try:
        # 4. Publish message to SNS Topic
        print(f"Publishing notification to SNS Topic: {topic_arn}")
        response = sns.publish(
            TopicArn=topic_arn,
            Subject=subject,
            Message=message
        )
        message_id = response.get('MessageId')
        print(f"Successfully published message to SNS Topic. MessageId: {message_id}")
        
    except Exception as e:
        print(f"Error publishing notification to SNS Topic '{topic_arn}': {e}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
        
    return {
        'statusCode': 200,
        'body': json.dumps({
            'message': 'EC2 state change notification sent successfully via SNS.',
            'message_id': message_id,
            'instance_id': instance_id,
            'state': state
        })
    }
