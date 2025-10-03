import boto3
from botocore.exceptions import ClientError

s3 = boto3.client('s3', region_name='us-east-1')
BUCKET_NAME = "lab3-snovyda-bucket"

def upload_file(file_name):
    try:
        s3.upload_file(file_name, BUCKET_NAME, file_name)
        print(f"Файл {file_name} завантажено у бакет {BUCKET_NAME}")
    except ClientError as e:
        print("Помилка:", e)

def download_file(file_name):
    try:
        s3.download_file(BUCKET_NAME, file_name, f"downloaded_{file_name}")
        print(f"Файл {file_name} завантажено назад у downloaded_{file_name}")
    except ClientError as e:
        print("Помилка:", e)

if __name__ == "__main__":
    test_file = "hello.txt"
    with open(test_file, "w") as f:
        f.write("Hello from AWS S3!")
    upload_file(test_file)
    download_file(test_file)