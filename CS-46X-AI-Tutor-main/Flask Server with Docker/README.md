https://www.youtube.com/watch?v=eOqlLa6paCI

Build docker image:
    docker build -t <container_name> .

Test docker image:
    docker run -p <port_num>:<port_num> <container_name> flask run --host 0.0.0.0

AWS CLI download:
    https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html
Lightsail CLI download:
    https://lightsail.aws.amazon.com/ls/docs/en_us/articles/amazon-lightsail-install-software

Export docker image to AWS:
    aws lightsail push-container-image --region us-west-2 --service-name <aws_container_name> --label <what_to_name_it_in_AWS> --image <local_container_name>:<image_tag>
    
    must define envo vars:
        AWS_ACCESS_KEY_ID=<key id of a user from IAM in AWS>
        AWS_SECRET_ACCESS_KEY=<secret key of a user from IAM in AWS>
        user "export <envo var>" (or SET on windows) to set in working dir