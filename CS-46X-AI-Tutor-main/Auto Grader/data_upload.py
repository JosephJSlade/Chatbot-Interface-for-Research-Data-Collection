import openai
import time


# retrieves Canvas API key from CANVAS_API_KEY_FILE_NAME
def get_api_key():
    # grabs api key
    filehandle = open(OPENAI_API_KEY_FILE_NAME, 'r')
    canvas_api_key = filehandle.read()
    filehandle.close()

    return canvas_api_key


# Uses API key 2
OPENAI_API_KEY_FILE_NAME = './OpenAI_API_key.txt'
api_key = get_api_key()
openai.api_key = api_key

# possible values for 'action':
#   upload: uploads training data to OpenAI's servers
#   train: has OpenAI start training a model using training data from 'upload'
#   status: used to tell if training jobs are finished
action = "status"
training_data_file_name = "GPT_training_data.jsonl"
# obtained through return value from 'upload' step
training_data_ID = "file-NmhXUhDLUM5NtbPill5XlcBu"
# obtained through return value from 'train' step
model_ID = "ftjob-Hoy2jU8kB7iQvyf4K1fFuzYv"


# upload file for training
if action == "upload":
    file_id = openai.files.create(
        file=open(training_data_file_name, "rb"),
        purpose="fine-tune"
    )
    print("file_id:" + str(file_id))
    training_data_ID = file_id

# start the training
#   assumes that after uploading, user will want to immediately start training model
if action == "upload" or action == "train":
    model_id = openai.fine_tuning.jobs.create(
        training_file=training_data_ID,
        model='gpt-3.5-turbo-0125'
    )
    print("model_id:" + str(model_id))
    model_ID = model_id

# checks with OpenAI if model is finished being trained, will continue to loop until training finishes
#      assumes that after uploading/starting training, user will want to immediately check if model is finished
if action == "upload" or action == "train" or action == "status":
    status = "running"
    while status == "running":
        status = openai.fine_tuning.jobs.retrieve(model_ID).status
        print(f"status = {status}", flush=True)
        if status == "running":
            time.sleep(10)
    
    # show model ID
    print("status completed:")
    print(openai.fine_tuning.jobs.list())
