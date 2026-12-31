For both actions, make sure to adapt GRADER_PROMPT, Student_rubric, Student_essays, and TA_responses for the correct ALA you're grading.
The files to modify are "auto_grader.py" and "formatter.py"

You must download the ALA CSV files from the OneDrive or other source (such as running processALA.py and canvas_assignment_api_scraper.py)

(Note: model_testing.py has the most current code compared to auto_grader.py)

    Running the auto grader:
        1. Pip install "openai" Python library.
        2. Type your OpenAI API key in "OpenAI_API_key.txt"
        3. Open the "auto_grader.py" file.
        4. Set global variables:
            4.1. output_file - Specifies where output containing writing assignment, original TA grade and feedback, and GPT Mode(s) grade and feedback will go.
            4.2. OPENAI_API_KEY_FILE_NAME - MUST correspond to where step 2's API key is held
            4.3. gpt_modes - Choose the way(s) you want GPT to respond ("base", "few_shot", and/or "fine_tuned"):
                4.1.1. If set to fine_tuned:
                    4.1.1.1. Complete the "Training" steps 5 - 5.5 below.
                    4.1.1.2. Set the fine_tuned_model_ID to the fine_tuned_model given in the console
            4.4. data_path - Must correspond to the filepath the testing data is held. In jsonl format
            4.5. MAX_TEST_LIMIT - Specifies the number of test data/writing assignments to test from data_path
            4.6. GRADER_PROMPT_FILE_LOCATION - Specifies the filepath for where grader prompt to reference is located
        5. Open the command line and run the command "python auto_grader.py"



Formatting, validating, uploading, and training on data:
    The following describes how to create a fine-tuned model.
    It is intended to be done in the order.

    Formatting:
        0. Pip install "csv" and "tiktoken"
        1. Open the "formatter.py" file.
        2. Set the following global variables to what you desire:
            2.1. debug_mode - Boolean
                2.1.1. Used to dictate if debugging options are enabled (True) or not. Also gives token statistics and execution time
            2.2. file_list - Array of file paths
                2.2.1. Array used to hold all ALA CSV files you wish to format
                2.2.2. CSV files should be in "FILENAME,CANVASID,PROMPT,SUBMISSION,GRADE,Comment(s)" format. Recommended to use "canvas_assignment_api_scraper.py" file.
            2.3. encoding - Used by tiktoken for token analysis. Should correspond to the OpenAI model you will be using
            2.4. GRADER_PROMPT_FILE_LOCATION - Specifies the filepath for where grader prompt to reference is located
            2.5. FONT_SIZE_AND_TYPE - Array that holds strings describing what the font type and size should be for submissions. Used as most models lack the ability to tell and thus hallucination occurs.
            2.6. file_list - Array containing filepaths for CSV files that you want to format for training and test data
            2.7. JSONL_file - Filepath for where training data should be outputted to. Must be jsonl for OpenAI models
            2.8. number_to_leave_out - Specifies number of entries per file_list to leave out for test data with remaining entries used for training data. I.e. leaves out first X entries (including header)
            2.9. test_JSONL_file - Filepath for where test data should be outputted to. Must be jsonl for OpenAI models
        3. Open the command line and run the command "python formatter.py"
    
    Validating:
        1. Open the "data_valadation.py" file.
        2. Set the following global variables to what you desire:
            2.1. data_path - Filepath that should correspond to either your training (JSONL_file) or test (test_JSONL_file) data generated in "formatter.py". Must be in JSONL for OpenAI models
        3. Open the command line and run the command "python data_valadation.py"
        4. If any errors are shown, fix them.
    
    Uploading / Training:
        1. Pip install "openai"
        2. Open the "data_upload.py" file.
        3. Set the following global variables to what you desire:
            3.1. OPENAI_API_KEY_FILE_NAME - Filepath that must correspond to the file that your OpenAI API key is held
                api_key and traing_data_file_name vars.
            3.2. action - Has the following potential values:
                3.2.1. upload: uploads training data to OpenAI's servers
                3.2.2. train: has OpenAI start training a model using training data from 'upload'
                3.2.3. status: used to tell if training jobs are finished
            3.3. training_data_file_name - Filepath that should correspond to  your training (JSONL_file) data generated in "formatter.py". Must be in JSONL for OpenAI models
            3.4. training_data_ID - Output from when 'action' has a value of 'upload'
            3.5. model_ID - Output from when 'action' has a value of 'train'
        4. If running for the first time, set the "action" var to "upload", program will run through all 3 steps
        5. Open the command line and run the command "python data_upload.py"
        6. Remember (copy + paste) the console output for later.


Prompts Tips and Tricks:

*Theo:

    "I don't know the specifics of the current project but here's a couple steps that could improve your output:
    
    Modify the system prompt to be more direct and use "kind/polite" language as that helps improve output:
    
    (e.g) {"role": "system", "content":  "You are a teaching assistant for a university's psychology course that freshmen are taking. Please help provide constructive feedback for the students on their writing assignment based on their rubric."}
    Reasoning behind modifications: Instead of "Your task", you should use "Please help" as this promotes a better response from ChatGPT. Also you should specify the response, instead of "provide a response", you will likely get a better response with "provide constructive feedback". I also will move the other content to seperate messages.
    
    Use descriptive language for length rather than numeric ones as ChatGPT struggles with word count
    
    e.g. instead of "at least 200 words of written feedback" we can use "detailed feedback based on each criteria of the rubric"
    Reasoning: LLMs are build on the basis of "chunks" which aren't neccessarily whole words and so it doesn't have the concept of words but rather chunks, thus asking it to provide a detailed and lengthy explaination will likely give a longer response than using just numbers
    
    Split messages into chunks and reserve the system message for the general theme of the model and move requests to user prompts
    
    (e.g) [{"role": "system", "content":  "You are a teaching assistant for a university's psychology course that freshmen are taking. Please help provide constructive feedback for the students on their writing assignment based on their rubric."},{"role": "user", "content": "Can you help provide detailed feedback for my writing assignment based on the rubric?"}] 
    Use chain of thought reasoning so you don't overload ChatGPT with the number or steps it needs
    
    (e.g) [{"role": "system", "content":  "You are a teaching assistant for a university's psychology course that freshmen are taking. Please help provide constructive feedback for the students on their writing assignment based on their rubric."},{"role": "user", "content": "Can you help provide detailed feedback for my writing assignment based on the rubric? I'll first provide you the rubric:\n\n" + RUBRIC_TEXT}]
    
    Simulate a response in the message history
    
    {"role": "system", "content": "Of course! I'll help provide constructive feedback on your writing assignment based on the rubric!  Could you provide me with the writing assignment?"}
    
    {"role": "user", "content": "Here is my writing assignment: \n\n" + WRITING_ASSIGNMENT}
    
    Get the response from ChatGPT here
    
    {"role": "user", "content": "Based on your feedback, can you provide me with the grade you give for each section of the rubric for my assignment?"}
    
    Get the response from ChatGPT here
    
    Use ChatGPT4-turbo (Or Claude 3) if available since it's better with following instructions and chain of thought prompting
    All together, the initial prompt would look something like this:
    [{"role": "system", "content":  "You are a teaching assistant for a university's psychology course that freshmen are taking. Please help provide constructive feedback for the students on their writing assignment based on their rubric."},{"role": "user", "content": "Can you help provide detailed feedback for my writing assignment based on the rubric? I'll first provide you the rubric:\n\n" + RUBRIC_TEXT},{"role": "system", "content": "Of course! I'll help provide constructive feedback on your writing assignment based on the rubric!  Could you provide me with the writing assignment?"},{"role": "user", "content": "Here is my writing assignment: \n\n" + WRITING_ASSIGNMENT}]
    
    Followed by appending response from ChatGPT
    Then appending {"role": "user", "content": "Based on your feedback, can you provide me with the grade you give for each section of the rubric for my assignment?"}
    
    Given RUBRIC_TEXT = the rubric in text form
    WRITING_ASSIGNMENT = the student's writing assignment in text
    oh i didn't mention this but adding newline characters helps improve the formatting and clarity for ChatGPT as well
    Theo — Yesterday at 7:22 PM
    This is a good idea for higher intelligence models like ChatGPT4/Gemini 1.5 Pro/Claude 3 Sonnet (and above) but for lower tiers they aren't consistent in following instructions or the formatting, especially in high context single messages
    "