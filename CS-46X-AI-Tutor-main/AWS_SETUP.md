# AWS Setup
This document describes how to setup the AWS environment that hosts our website, vector database, and SQL database.

## Step 1: IAM Users
For our case, an IAM User is created to enable us to push Docker Containers to the Lightsail instance.  
The steps are as follows:
1. **Navigate to IAM:**  
    Open the IAM application from the AWS home screen search bar.  

2. **Creating a Policy:**     
    Click on "Policies" then "Create policy"  
    In the "Select a service" drop down menu, select Lightsail.  
    Under the "Write" permissions, check the boxes:  

	- "CreateContainerServiceRegistryLogin"  
	- "RegisterContainerImage"  

    Select "Next"  
    Name the policy then click "Create policy"  

3. **Create a User:**  
    From the homepage, click on "Users" then "Create user"  
    Check the "Provide user access to the AWS Management Console - optional" box then click on "I want to create an IAM user"  
    Click on "Next"  

    First click on "Create group"  
    Search for the policy you just made and select it.  
    Click on "Create user group" then "Next" then "Create user"  
    Download the user credentials .csv file for later.  

    Click on the user you just created.  
    Go into the "Groups" section.  
    Select "Add user to groups" and select the group you just made.  

4. **Create Kyes:**  
    Go to the new user you just created.  
    Click on "Create access key"  
    Select the "Command Line Interface (CLI)" option then "Next"  
    Name the key then "Create access key"  
    Write the "Access key" and "Secret access key" down for later.  


## Step 2: Lightsail
These instructions tell you how to set up the SQL database, Vector database (Qdrant), and website.  
First, go to the main AWS homepage. Open the Lightsail application from the search bar.  

### SQL "chat log" Database:
1. **AWS Database Set up:**  
    Click on the "Databases" section then "Create database"  
    The default settings are fine.  
    The smallest data plan is suitable for this application.  
    name your database then click "Create database"  

    Once the database has finished initialization, open it.  
    Save the username, password, and endpoint for later.  
    Click on the "Networking" tab and enable "Public mode"  
    This can be turned off later but is needed for the next step.  

2. **AWS Workspace Set up:**
    Install and open MySQl Workbench or your preferred database manager tool (steps may vary for other tools).  
    Click on the plus (+) symbol within a circle.  
    Name the connection anything you would like.  
    The "Hostname" input field is the AWS endpoint.  
    The "Port" input field is the AWS port.  
    The "Username" input field the AWS username.  
    For the password, select "Store in Vault" then input the AWS password.  

    To create the "chat_logs" table, right click on "Tabels" then "Create new Table"  
    Click "Apply" then copy and paste this table outline:  

    ```
    CREATE TABLE `chat_logs` (
        `id_chat_logs` int NOT NULL AUTO_INCREMENT,
        `user_id` int NOT NULL,
        `user_input` varchar(5000) NOT NULL,
        `gpt_response` varchar(5000) NOT NULL,
        `timestamp` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
        `custom_tutor` tinyint NOT NULL,
        PRIMARY KEY (`id_chat_logs`)
    );
    ``` 

    Then select "Apply"  
    It will throw an error message but ignore it.  
    Right click on the "Tables" icon then "Refresh all"  
    To view the log entries, right click "chat_logs" then "select rows" and then the lightning bolt icon.

### Vector Database, Qdrant:
1. **AWS Bucket Set up:**  
    Click on the "Storage" section then "Create bucket"  
    Choose the storage size that fits your needs, the cheapest size is likely suitable for this application.  
    Name your bucket.  
    Then choose "Create bucket"  

    Go into the new bucket you just created. 
    Once you have pre-processed (ran it through test_processing.py) the textbook content, upload the vector_interface.py and data.json.  
    The python script can be found in the GitHub in the "Vector Database" directory.  

    ***Complete the first block of the next section ("2. Instance Set up") then come back here.***
    Click on the "Permissions" tab in the bucket.  
    Under "Resource access" click "Attach instance"  
    Select the instance just created.  
    Click "attach"  

2. **Instance Set up:**  
    Click on the "Instances" section then "Create instance"  
    For platform, select Linux/Unix.  
	For blueprint, select "Operating System (OS) only" then Ubuntu 22.04.  
    The cheapest size is suitable for this application.  
    Name your instance then click "Create instance"  
    Once the instance has finished initialization, open it.  
    ***Go back to the previous section ("1. AWS Bucket Set up") and finish it.***  

    Click on "Connect using SSH"  
    Run the following commands:  

    ```
    sudo apt-get update
    sudo apt-get install ca-certificates curl

    sudo snap refresh
    sudo snap install docker

    sudo apt-get install python3-pip
    pip install docker

    sudo groupadd docker
    sudo usermod -aG docker $(whoami)
    ```

    Close the current SSH terminal.  
    Click on the "Reboot" button.  
    Click on "Connect using SSH" again once the reboot is finished.  
    Run `"sudo docker version"` to make sure docker installed. If so, proceed.  

    This section follows the README.md in the "Vector Database" directory of the GitHub.  
    Run the following commands:  
    *Note*: Any <> indicate that the section needs to be replaced by whatever is inside of the marks.

    ```
    sudo apt install awscli
    aws s3api get-object --bucket <bucket name> --key vector_interface.py vector_interface.py
    aws s3api get-object --bucket <bucket name> --key data.json <new local name>
    ```

    To get Qdrant installed and working, run the following commands:  

    ```
    docker pull qdrant/qdrantl
    sudo docker run -d -p 6333:6333 qdrant/qdrant
    ```

    To add the vector embeddings to Qdrant, run the following commands:  

    ```
    pip install nltk
    pip install qdrant-client
    pip install tqdm
    pip install openai
    pip install python-dotenv
    export OPENAI_API_KEY=<your open ai api key>
    python3 vector_interface.py
    ```

3. **Website Set up:**  
    Click on the "Containers" section of the Lightsail homepage then "Create container service"  
    Choose the service capacity. For this, Nano is likely fine.  
    Name the service then click "Create container service"  
    Wait for the container to be created.  

    Follow the steps in the "Flask Server with Docker" README.md to upload an image to the container.  
    Open the new Lightsail container.  
    Click the "Deployments" tab and "Create your first deployment"  
    Give the container a name.  
    Select the image you just uploaded.  
    Under launch configuration type "flask run --host 0.0.0.0"  
    Select "Add environment variables" and add the following:  

    - SQL_USERNAME, <your SQL username from 2.1.1 or the lightsail UI>  
    - FLASK_APP, app.py  
    - SQL_ENDPOINT, <your SQL ip from 2.1.1 or the lightsail UI>  
    - OPENAI_API_KEY, <your OpenAI api key>  
    - SQL_PASSWORD, <your SQL password from 2.1.1 or the lightsail UI>  
    - QDRANT_IP, <your Private IPV4 Qdrant IP from 2.2.2 from the lightsail UI>  
    - SOCKETIO_KEY, Temp  

    Select "Add open ports" and write port number 5000 and select the HTTP Protocol.  
    Under public endpoint, select the container name from the drop down.  
    Click "Save and deploy"  
    If all is done right, you can now access the website with Qdrant support and the SQL database.  