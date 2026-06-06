import boto3
import json

def lambda_handler(event, context):
    # Initialize the EC2 client
    ec2 = boto3.client('ec2')
    
    # ----------------------------------------------------
    # Part 1: Stop instances tagged with Action = Auto-Stop
    # ----------------------------------------------------
    stop_filters = [
        {
            'Name': 'tag:Action',
            'Values': ['Auto-Stop']
        }
    ]
    
    # Describe EC2 instances that match the tag
    stop_response = ec2.describe_instances(Filters=stop_filters)
    instances_to_stop = []
    
    for reservation in stop_response.get('Reservations', []):
        for instance in reservation.get('Instances', []):
            instance_id = instance['InstanceId']
            state = instance['State']['Name']
            # Only stop instances that are currently running or pending
            if state in ['running', 'pending']:
                instances_to_stop.append(instance_id)
    
    if instances_to_stop:
        print(f"Attempting to stop instances: {instances_to_stop}")
        ec2.stop_instances(InstanceIds=instances_to_stop)
        print(f"Successfully sent stop request for instances: {instances_to_stop}")
    else:
        print("No running or pending instances found with tag 'Action=Auto-Stop'.")
        
    # ----------------------------------------------------
    # Part 2: Start instances tagged with Action = Auto-Start
    # ----------------------------------------------------
    start_filters = [
        {
            'Name': 'tag:Action',
            'Values': ['Auto-Start']
        }
    ]
    
    # Describe EC2 instances that match the tag
    start_response = ec2.describe_instances(Filters=start_filters)
    instances_to_start = []
    
    for reservation in start_response.get('Reservations', []):
        for instance in reservation.get('Instances', []):
            instance_id = instance['InstanceId']
            state = instance['State']['Name']
            # Only start instances that are currently stopped or stopping
            if state in ['stopped', 'stopping']:
                instances_to_start.append(instance_id)
                
    if instances_to_start:
        print(f"Attempting to start instances: {instances_to_start}")
        ec2.start_instances(InstanceIds=instances_to_start)
        print(f"Successfully sent start request for instances: {instances_to_start}")
    else:
        print("No stopped or stopping instances found with tag 'Action=Auto-Start'.")
        
    return {
        'statusCode': 200,
        'body': json.dumps({
            'stopped_instances': instances_to_stop,
            'started_instances': instances_to_start,
            'message': 'Automated instance management executed successfully.'
        })
    }
