# Serverless Architecture Automation Graded Assignment

This repository contains Python Boto3 scripts and a detailed step-by-step manual guide to complete the Serverless Architecture graded assignment. 

For the grading requirements, **4 tasks** have been implemented and documented:
1. **Assignment 1**: Automated Instance Management (EC2 Tag-Based Power Control)
2. **Assignment 2**: Automated S3 Bucket Cleanup (Aged-Based Object Deletion)
3. **Assignment 3**: Monitor Unencrypted S3 Buckets (SSE Auditing)
4. **Assignment 14**: Monitor EC2 Instance State Changes (EventBridge + Lambda + SNS Alerts)

---

## Folder Structure

The project code is organized as follows:
* **[assignment_1_ec2_management/lambda_function.py](file:///Users/techmero/.gemini/antigravity/scratch/aws-serverless-assignments/assignment_1_ec2_management/lambda_function.py)**: Start/stop EC2 instances by tag.
* **[assignment_2_s3_cleanup/lambda_function.py](file:///Users/techmero/.gemini/antigravity/scratch/aws-serverless-assignments/assignment_2_s3_cleanup/lambda_function.py)**: Auto-cleanup files older than 30 days.
* **[assignment_3_s3_encryption/lambda_function.py](file:///Users/techmero/.gemini/antigravity/scratch/aws-serverless-assignments/assignment_3_s3_encryption/lambda_function.py)**: Detect unencrypted S3 buckets.
* **[assignment_14_ec2_state_sns/lambda_function.py](file:///Users/techmero/.gemini/antigravity/scratch/aws-serverless-assignments/assignment_14_ec2_state_sns/lambda_function.py)**: Trigger SNS emails on EC2 state transitions.

---

## Detailed Step-by-Step Manual Setup Guides

Follow these instructions to configure, run, and document each assignment manually on the AWS Management Console.

---

### 1. Automated Instance Management (Assignment 1)

Automate the starting of EC2 instances tagged with `Action: Auto-Start` and stopping of instances tagged with `Action: Auto-Stop`.

#### Step 1.1: Create EC2 Instances
1. Open the **AWS Management Console** and navigate to the **EC2 Dashboard**.
2. Click **Launch Instance** (do this twice, or launch two instances at once):
   - **Name**: `Auto-Start-Test-Instance` and `Auto-Stop-Test-Instance`.
   - **AMI**: Amazon Linux 2023.
   - **Instance Type**: `t2.micro` (or `t3.micro`, depending on free-tier availability).
   - **Key Pair**: Select "Proceed without a key pair" (not needed for this test).
   - **Network**: Default settings (allow SSH from anywhere or leave default).
3. Once launched, navigate to the **Instances** screen.
4. Select the first instance, click the **Tags** tab, and select **Manage Tags**:
   - Add Tag: Key = `Action`, Value = `Auto-Stop`.
5. Select the second instance, click the **Tags** tab, and select **Manage Tags**:
   - Add Tag: Key = `Action`, Value = `Auto-Start`.
6. Ensure that the first instance is currently **Running**, and the second instance is **Stopped**.

#### Step 1.2: Create the IAM Role for Lambda
1. Navigate to the **IAM Dashboard** -> **Roles** -> **Create Role**.
2. Select **AWS Service** as the trusted entity and choose **Lambda**. Click **Next**.
3. Search for and check the **AmazonEC2FullAccess** policy. (Note: For production, you should restrict this to `StartInstances`, `StopInstances`, and `DescribeInstances` actions only).
4. Click **Next**. Name the role `LambdaEC2PowerManagementRole`.
5. Click **Create Role**.

#### Step 1.3: Deploy the Lambda Function
1. Navigate to the **Lambda Dashboard** -> **Create function**.
2. Choose **Author from scratch**:
   - **Function Name**: `EC2-Auto-Power-Manager`.
   - **Runtime**: `Python 3.12` (or current 3.x version).
   - **Permissions**: Expand "Change default execution role" -> choose "Use an existing role" -> Select `LambdaEC2PowerManagementRole`.
3. Click **Create function**.
4. In the **Code source** editor, replace the default code with the contents of [assignment_1_ec2_management/lambda_function.py](file:///Users/techmero/.gemini/antigravity/scratch/aws-serverless-assignments/assignment_1_ec2_management/lambda_function.py).
5. Click **Deploy**.

#### Step 1.4: Manually Test and Verify
1. In the Lambda console, click the **Test** tab or the dropdown arrow next to **Test** -> **Configure test event**.
2. Give it an event name (e.g. `MockEvent`), leave the event JSON as default `{}` (empty JSON), and click **Save**.
3. Click the **Test** button.
4. Go back to the **EC2 Dashboard**:
   - Confirm the instance tagged `Action: Auto-Stop` has transitioned to `Stopping` or `Stopped`.
   - Confirm the instance tagged `Action: Auto-Start` has transitioned to `Pending` or `Running`.

#### 📸 Verification Screenshots for Assignment 1:
* **EC2 Instances Created with Tags**:
  ![EC2 Instances Created](screenshots/Assignment_1_EC2_Created.png)
* **Lambda Function Created**:
  ![Lambda Function Created](screenshots/Assignment_1_Lamda_Created.png)
* **Lambda Function Successfully Tested**:
  ![Lambda Tested Successfully](screenshots/Assignment_1_Tested_Successfully.png)

---

### 2. Automated S3 Bucket Cleanup (Assignment 2)

Automatically delete objects older than 30 days in an S3 bucket to manage storage costs.

#### Step 2.1: Setup S3 Bucket and Upload Files
1. Navigate to the **S3 Dashboard** -> **Create bucket**.
2. Name the bucket (e.g., `serverless-cleanup-bucket-<your-name>`) and choose a region. Keep all default configuration options and click **Create bucket**.
3. Open the newly created bucket and upload 2 or 3 test files (e.g. text or image files).

> [!TIP]
> **Testing Tip for "Files Older Than 30 Days"**: S3 records the upload time as the object's `LastModified` date. To test the logic without waiting 30 days:
> 1. Temporarily modify the Lambda script line 25: change `timedelta(days=30)` to `timedelta(minutes=5)` or `timedelta(seconds=0)` to treat files uploaded minutes ago as expired.
> 2. Run the Lambda. It will delete your recently uploaded files.
> 3. Remember to set the time delta back to `days=30` before final submission!

#### Step 2.2: Create IAM Role for Lambda
1. Navigate to **IAM** -> **Roles** -> **Create Role**.
2. Select **Lambda** as the service trust relationship.
3. Attach the managed policy **AmazonS3FullAccess** (in production, restrict to `ListBucket` and `DeleteObject` on the specific bucket resource).
4. Name the role `LambdaS3CleanupRole` and click **Create Role**.

#### Step 2.3: Create and Configure the Lambda Function
1. Go to the **Lambda Dashboard** -> **Create function**.
   - **Function Name**: `S3-Old-Objects-Cleaner`.
   - **Runtime**: `Python 3.12`.
   - **Role**: Select `LambdaS3CleanupRole`.
2. Replace the boilerplate code with the script in [assignment_2_s3_cleanup/lambda_function.py](file:///Users/techmero/.gemini/antigravity/scratch/aws-serverless-assignments/assignment_2_s3_cleanup/lambda_function.py) and click **Deploy**.
3. Go to the **Configuration** tab -> **Environment variables** -> **Edit**:
   - Add variable: Key = `BUCKET_NAME`, Value = `<your-s3-bucket-name>`.
   - Click **Save**.

#### Step 2.4: Test and Verify
1. Create a mock test event with `{}`.
2. Click **Test** to execute the Lambda function.
3. Review the execution logs in the console or under the **Monitor** tab -> **View CloudWatch Logs**. It should print the list of deleted files.
4. Navigate to the **S3 Dashboard** and check your bucket. Verify that the files matching the age criteria have been deleted.

#### 📸 Verification Screenshots for Assignment 2:
* **S3 Bucket Created**:
  ![S3 Bucket Created](screenshots/Assignment_2_S3_Bucket_Created.png)
* **Lambda Function Tested (Logs and deletion details)**:
  ![Lambda Tested Successfully](screenshots/Assignment_2_Lamda_Tested.png)

---

### 3. Monitor Unencrypted S3 Buckets (Assignment 3)

Audit your AWS S3 resource inventory and print out warnings for any buckets that do not have Default Server-Side Encryption (SSE) configured.

#### Step 3.1: Setup S3 Buckets
1. In the **S3 Dashboard**, ensure you have at least 2 buckets.
2. *Note*: Modern AWS accounts encrypt S3 buckets by default using SSE-S3. However, checking configuration settings via the API is still the standard way to verify configurations. Ensure that you have two buckets created.

#### Step 3.2: Create IAM Role for Lambda
1. Go to **IAM** -> **Roles** -> **Create Role**.
2. Select **Lambda** as the trusted entity.
3. Attach the **AmazonS3ReadOnlyAccess** policy.
4. Name the role `LambdaS3EncryptionAuditorRole` and click **Create Role**.

#### Step 3.3: Deploy the Lambda Function
1. In the **Lambda Dashboard**, create a function named `S3-Encryption-Auditor`.
2. Select `Python 3.12` and assign the `LambdaS3EncryptionAuditorRole`.
3. Paste the python script from [assignment_3_s3_encryption/lambda_function.py](file:///Users/techmero/.gemini/antigravity/scratch/aws-serverless-assignments/assignment_3_s3_encryption/lambda_function.py) into the editor.
4. Click **Deploy**.

#### Step 3.4: Test and Inspect Logs
1. Create a test event `{}` and trigger it using **Test**.
2. Check the output response and then click the link to **View CloudWatch Logs**:
   - Inspect the logs for the `AUDIT SUMMARY` print block.
   - It will print a list of S3 buckets and output `WARNING: Bucket '<name>': NOT ENCRYPTED` or details of the encryption rules.

#### 📸 Verification Screenshots for Assignment 3:
* **S3 Buckets List**:
  ![Two S3 Buckets Created](screenshots/Assignment_3_TwoS3_Created.png)
* **Lambda Function Audit Results Log**:
  ![Lambda Tested Log Output](screenshots/Assignment_3_lamda_Tested.png)

---

### 4. Monitor EC2 Instance State Changes (Assignment 14)

Set up an automated notification pipeline: when an EC2 instance state changes (e.g. stopped, started), Amazon EventBridge catches the event, invokes AWS Lambda, which publishes a notification email via SNS.

#### Step 4.1: Setup Amazon SNS Topic and Subscription
1. Navigate to the **Simple Notification Service (SNS)** Dashboard -> **Topics** -> **Create topic**.
2. Select **Standard** type:
   - **Name**: `EC2-State-Change-Alerts`.
   - Click **Create topic**.
3. Select the created topic and click **Create subscription**:
   - **Protocol**: `Email`.
   - **Endpoint**: Enter your personal email address.
   - Click **Create subscription**.
4. Check your email inbox. You will receive an subscription confirmation email from AWS. Click **Confirm subscription**.
5. Copy the Topic **ARN** from the SNS topic details page (e.g., `arn:aws:sns:us-east-1:123456789012:EC2-State-Change-Alerts`).

#### Step 4.2: Create IAM Role for Lambda
1. Navigate to **IAM** -> **Roles** -> **Create Role** (Lambda Service Trust).
2. Attach the following policies:
   - **AmazonSNSFullAccess** (to send emails).
   - **AmazonEC2ReadOnlyAccess** (to fetch instances details).
   - **AWSLambdaBasicExecutionRole** (for CloudWatch logging).
3. Name the role `LambdaEC2StateSNSRole` and click **Create Role**.

#### Step 4.3: Create and Configure the Lambda Function
1. Go to the **Lambda Dashboard** -> **Create function**.
   - **Function Name**: `EC2-State-Change-Notifier`.
   - **Runtime**: `Python 3.12`.
   - **Role**: `LambdaEC2StateSNSRole`.
2. Paste the python script from [assignment_14_ec2_state_sns/lambda_function.py](file:///Users/techmero/.gemini/antigravity/scratch/aws-serverless-assignments/assignment_14_ec2_state_sns/lambda_function.py) and click **Deploy**.
3. Go to **Configuration** -> **Environment variables** -> **Edit**:
   - Add variable: Key = `SNS_TOPIC_ARN`, Value = `<paste-your-sns-topic-arn-here>`.
   - Click **Save**.

#### Step 4.4: Create the Amazon EventBridge Rule
1. Navigate to the **Amazon EventBridge** Dashboard -> **Rules** -> **Create rule**.
   - **Name**: `EC2-State-Change-Rule`.
   - **Rule Type**: `Rule with an event pattern`. Click **Next**.
   - **Event source**: `AWS services`.
   - **AWS Service**: `EC2`.
   - **Event type**: `EC2 Instance State-change Notification`.
   - *Detail*: Leave "Any state" and "Any instance" checked. Click **Next**.
   - **Target 1**: Select **AWS service** -> **Lambda function**.
   - **Function**: Select `EC2-State-Change-Notifier`.
   - Click **Next**, review the configuration, and click **Create rule**.

#### Step 4.5: Perform End-to-End Testing
1. Navigate to the **EC2 Dashboard** -> **Instances**.
2. Select one of your instances (e.g., `Auto-Start-Test-Instance` or any active instance) and **Stop** or **Start** it.
3. Wait 1-2 minutes.
4. Check your email inbox. You should receive an email containing details about the EC2 state change event, showing the instance ID and state.
5. Go to the Lambda function's CloudWatch log group to verify that the Lambda function successfully executed in response to the EventBridge trigger.

#### 📸 Verification Screenshots for Assignment 14:
* **SNS Topic Created**:
  ![SNS Topic Created](screenshots/Assingment_4_Topic_Created.png)
* **SNS Subscription & Email Confirmation**:
  ![Subscription Created](screenshots/Assignment_4_Subcription_Created.png)
  ![Email Confirmation Received](screenshots/Assignment_4_Email_Subcription.png)
* **IAM Role Configured**:
  ![IAM Role](screenshots/Assignment_4_IAM_role.png)
* **Lambda Function Created**:
  ![Lambda Created](screenshots/Assignment_4_Lamda%20_Created.png)
* **EventBridge Rule Setup**:
  ![EventBridge Step 1](screenshots/Assignment_4_Amazonbridge_1.png)
  ![EventBridge Step 2](screenshots/Assignment_4_Amazonbridge_2.png)
  ![EventBridge Step 3](screenshots/Assignment_4_Amazonbridge_3.png)
* **EC2 Instance State-Change Email Notifications Received**:
  ![EC2 State-Change Email notification 1](screenshots/Assignment_4_EC2_Email.png)
  ![EC2 State-Change Email notification 2](screenshots/Assignment_4_EC2_Email_2.png)

---

## Submission Checklist

Before submitting your assignment, ensure that:
1. All Python scripts are pushed to a public/private GitHub repository.
2. The folder structure matches the one specified in the repository.
3. You have compiled all instructions into your assignment submission document.
4. You have embedded the required screenshots corresponding to each task to demonstrate successful manual execution.
5. You share the public GitHub URL as the final graded submission.
