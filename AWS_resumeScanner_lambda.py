import json
import boto3
import re

# Initialize the DynamoDB and S3 clients
dynamodb = boto3.resource('dynamodb')
s3_client = boto3.client('s3')
table = dynamodb.Table('Resumes')  # Correct DynamoDB table name

def lambda_handler(event, context):
    # Extract the S3 bucket and file name from the event
    s3_bucket = event['Records'][0]['s3']['bucket']['name']
    s3_key = event['Records'][0]['s3']['object']['key']

    # Download the text file from S3
    file_obj = s3_client.get_object(Bucket=s3_bucket, Key=s3_key)
    text_content = file_obj['Body'].read().decode('utf-8')

    # Extract name using a simple pattern
    name_pattern = r"([A-Z][a-z]+(?: [A-Z][a-z]+)*)"  # Matches names like 'John Doe'
    name_match = re.search(name_pattern, text_content)
    name = name_match.group(0) if name_match else "Name not found"

    # Define a list of common skills to extract
    skill_list = [
        "Python", "R", "SQL", "Tableau", "Power BI", "Matplotlib", "Seaborn", 
        "Scikit-learn", "TensorFlow", "Keras", "Pandas", "NumPy", "Spark", 
        "JIRA", "Trello", "Agile"
    ]

    # Convert the text content to lowercase for easier matching
    lower_text = text_content.lower()

    # Extract skills by checking for keywords in the text
    extracted_skills = [skill for skill in skill_list if skill.lower() in lower_text]
    skills = ", ".join(extracted_skills) if extracted_skills else "Skills not found"

    # Upload the extracted data to DynamoDB
    table.put_item(
        Item={
            'ResumeID': s3_key,  # Unique identifier for the resume, can be the file key
            'Name': name,
            'Skills': skills
        }
    )

    return {
        'statusCode': 200,
        'body': json.dumps('Resume processed and data uploaded successfully.')
    }
