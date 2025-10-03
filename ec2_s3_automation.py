import time
import boto3
from botocore.exceptions import ClientError

session = boto3.session.Session()
region = session.region_name or "us-east-1"
ec2 = session.resource("ec2", region_name=region)
s3  = session.client("s3", region_name=region)
sts = session.client("sts")
account_id = sts.get_caller_identity()["Account"]

KEY_NAME = "lab"
AMI_ID = "ami-08982f1c5bf93d976"
INSTANCE_TYPE = "t2.micro"
BUCKET_NAME = f"lab7-8-s3-{account_id}"

def create_keypair():
    try:
        key = ec2.create_key_pair(KeyName=KEY_NAME)
        with open(f"{KEY_NAME}.pem", "w") as f:
            f.write(key.key_material)
        print("Ключова пара створена")
    except ClientError as e:
        if "InvalidKeyPair.Duplicate" in str(e):
            print("ℹ Ключова пара вже існує")
        else:
            raise

def create_bucket(bucket_name):
    try:
        if region == "us-east-1":
            s3.create_bucket(Bucket=bucket_name)
        else:
            s3.create_bucket(
                Bucket=bucket_name,
                CreateBucketConfiguration={"LocationConstraint": region}
            )
        print(f"S3 бакет створено: {bucket_name} ({region})")
    except ClientError as e:
        msg = str(e)
        if "BucketAlreadyOwnedByYou" in msg:
            print("ℹ Бакет вже існує у вашому акаунті")
        elif "BucketAlreadyExists" in msg:
            print("Таке ім'я зайняте глобально. Оберіть унікальне ім'я бакета.")
        else:
            raise

def create_instance():
    instance = ec2.create_instances(
        ImageId=AMI_ID, InstanceType=INSTANCE_TYPE,
        MinCount=1, MaxCount=1, KeyName=KEY_NAME
    )[0]
    print("Створюється EC2...")
    instance.wait_until_running()
    instance.reload()
    print(f"EC2 створено: {instance.id}, Public IP: {instance.public_ip_address}")
    return instance

def terminate_instance(instance_id):
    instance = ec2.Instance(instance_id)
    instance.terminate()
    print("Завершується інстанс...")
    instance.wait_until_terminated()
    print(f"Інстанс {instance_id} видалено")

def delete_bucket(bucket_name):
    try:
        resp = s3.list_objects_v2(Bucket=bucket_name)
        if "Contents" in resp:
            for obj in resp["Contents"]:
                s3.delete_object(Bucket=bucket_name, Key=obj["Key"])
        s3.delete_bucket(Bucket=bucket_name)
        print("S3 бакет видалено")
    except ClientError as e:
        print("Помилка при видаленні бакета:", e)

if __name__ == "__main__":
    create_keypair()
    create_bucket(BUCKET_NAME)
    instance = create_instance()
    time.sleep(10)
    terminate_instance(instance.id)
    delete_bucket(BUCKET_NAME)