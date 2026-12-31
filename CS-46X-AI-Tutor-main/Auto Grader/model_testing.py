from tkinter import *
import openai
import json

output_file = "responses_fine_tuned_v3_Theo.txt"
# uses API key 2
OPENAI_API_KEY_FILE_NAME = './OpenAI_API_key.txt'
# choose "base", "few_shot", or "fine_tuned"
gpt_modes = ["fine_tuned", "base"]
# Fine-tunable OpenAI models
#       https://platform.openai.com/docs/guides/fine-tuning/what-models-can-be-fine-tuned
# 3.5 Turbo model list and comparison table
#       https://platform.openai.com/docs/models/gpt-3-5-turbo
# 0125
# 16,385 tokens context window
# improved instruction following, JSON mode, reproducible outputs, parallel function calling, and more
fine_tuned_model_ID = "ft:gpt-3.5-turbo-0125:personal::8y7K5h1L"


# retrieves Canvas API key from CANVAS_API_KEY_FILE_NAME
def get_api_key():
    # grabs api key
    filehandle = open(OPENAI_API_KEY_FILE_NAME, 'r')
    canvas_api_key = filehandle.read()
    filehandle.close()

    return canvas_api_key


# setup tkinter GUI
def tkinter_init():
    root = Tk()

    # window size    
    root.title("Psychology 101 Auto Grader")
    root.geometry('600x400')

    # labels
    text_lbl = Label(root, text="Upload ALA text")
    text_lbl.place(x=25, y=10)

    output_lbl = Label(root, text="GPT grade")
    output_lbl. place(x=325, y=10)

    # texts
    ALA_entry = Text(root, width=30, height=17)
    ALA_entry.place(x=25, y = 40)

    GPT_output = Text(root, width=30, height=17)
    GPT_output.place(x=325, y = 40)

    # button
    grade_btn = Button(root, text="Grade", fg = "black", command= lambda: call_GPT(ALA_entry.get(1.0, END), GPT_output))
    grade_btn.place(x = 280, y = 350)

    return root


def GPT_init(api_key):
    # API key 2 
    openai.api_key = api_key

# sets up global variables for get_test_data()
data_path="GPT_test_data.jsonl"
MAX_TEST_LIMIT = 3


def get_test_data():
    # Code from OpenAI's fine-tuning documentation
    # Load the dataset
    with open(data_path, 'r', encoding='utf-8') as f:
        dataset = [json.loads(line) for line in f]

    counter = 0
    for message in dataset:
        if counter >= MAX_TEST_LIMIT:
            break
        else:
            ta_rubric = message["messages"][0]['TA_rubric']
            student_prompt = message["messages"][0]['student_prompt']
            student_essay = "'''" + message["messages"][1]['student_essay'] + "'''"
            ta_grade = message["messages"][2]['TA_grade']
            ta_feedback = "'''" + message["messages"][2]['TA_feedback'] + "'''"

            # rubric_and_prompt = "<ta_rubric>" + str(ta_rubric) + "</ta_rubric>"\
            #                     "<student_prompt>" + str(student_prompt) + "</student_prompt>"

            rubric_and_prompt = "ta_rubric:=" + str(ta_rubric) + "," \
                                "student_prompt:=" + str(student_prompt)

            print("Processing Student Writing Assignment - " + str(counter+1))

            call_GPT(rubric_and_prompt, student_essay, ta_grade, ta_feedback)

            counter += 1


GRADER_PROMPT_FILE_LOCATION = "AUTO_GRADER_PROMPTS/GRADER_PROMPTS/ALA_FoundationsOfPsychology.txt"


# allows the program to get the grading prompt from file
def get_grader_prompt():
    # grabs api key
    filehandle = open(GRADER_PROMPT_FILE_LOCATION, 'r')
    grader_prompt = filehandle.read()
    filehandle.close()
    return grader_prompt


# call_GPT(ta_rubric, student_prompt, student_essay, ta_grade, ta_feedback)
def call_GPT(rubric_and_prompt, student_essay, ta_grade = -1, ta_response = ""):
    # ALA_text, output
    GPT_response_array = []

    GPT_type_array = []

    GPT_response = ""

    # GRADER_PROMPT = get_grader_prompt()
    GRADER_PROMPT = rubric_and_prompt

    ta_response = "ta_grade:=" + str(ta_grade) + "," \
                                                 "ta_response:=" + str(ta_response)
                                                 # "<ta_response>" + str(ta_response) + "</ta_response>"


    # # no few shot
    # # if "base" in gpt_modes:
    # print("  -ChatGPT 4 Turbo 0125-preview - No Few Shot")
    # GPT_response = openai.chat.completions.create(
    #     model = 'gpt-4-0125-preview',
    #     messages = [
    #         {"role": "system", "content": GRADER_PROMPT},
    #         {"role": "user", "content": student_essay}
    #     ]
    # )
    # GPT_response_array.append(GPT_response.choices[0].message.content)
    # GPT_type_array.append("ChatGPT 4 Turbo 0125-preview - No Few Shot")
    #
    # # few shot
    # # if "few_shot" in gpt_modes:
    # print("  -ChatGPT 4 Turbo 0125-preview - Few Shot")
    # GPT_response = openai.chat.completions.create(
    #     model = 'gpt-4-0125-preview',
    #     messages = [
    #         {"role": "system", "content": GRADER_PROMPT},
    #         {"role": "user", "content": student_essay},
    #         {"role": "assistant", "content": ta_response},
    #         {"role": "system", "content": GRADER_PROMPT},
    #         {"role": "user", "content": student_essay},
    #         {"role": "assistant", "content": ta_response},
    #         {"role": "system", "content": GRADER_PROMPT},
    #         {"role": "user", "content": student_essay},
    #         {"role": "assistant", "content": ta_response},
    #         {"role": "system", "content": GRADER_PROMPT},
    #         {"role": "user", "content": student_essay}
    #     ]
    # )
    # GPT_response_array.append(GPT_response.choices[0].message.content)
    # GPT_type_array.append("ChatGPT 4 Turbo 0125-preview - Few Shot")

    # fine tuning - Ungrouped Original
    # if "fine_tuned" in gpt_modes:
    print("  -ChatGPT 3.5 Turbo 0613 - Ungrouped Original")
    GPT_response = openai.chat.completions.create(
        # model = fine_tuned_model_ID,
        model='ft:gpt-3.5-turbo-0613:personal::8p7zGD6e',
        messages = [
            {"role": "system",
             "content": "You are a teaching assistant for a university's psychology course that freshmen are taking. Please help provide constructive feedback for the students on their writing assignment based on their rubric."},
            {"role": "user",
             "content": "Can you help provide detailed feedback for my writing assignment based on the rubric? I'll first provide you the rubric:\n\n" + GRADER_PROMPT},
            {"role": "system",
             "content": "Of course! I'll help provide constructive feedback on your writing assignment based on the rubric!  Could you provide me with the writing assignment?"},
            {"role": "user", "content": "Here is my writing assignment: \n\n" + student_essay}
        ]
    )
    print(GPT_response)
    GPT_response_array.append(GPT_response.choices[0].message.content)
    GPT_type_array.append("ChatGPT 3.5 Turbo 0613 - Ungrouped Original")

    # fine-tuning - Grouped - V1 (1 system message per 'messages' array)
    # if "fine_tuned" in gpt_modes:
    print("  -ChatGPT 3.5 Turbo 0125 - Grouped - V1 (1 system message per 'messages' array)")
    GPT_response = openai.chat.completions.create(
        # model = fine_tuned_model_ID,
        model='ft:gpt-3.5-turbo-0125:personal::8y7K5h1L',
        messages=[
            # {"role": "system",
            #  # "content": GRADER_PROMPT + "'''Note_About_Feedback:= You MUST provide feedback to the user of at least 200 words, regardless of the grade you give the user's writing. You MUST also provide a grade in accordance with the TA rubric.'''"},
            # "content": "You are a teaching assistant for a university's psychology course that freshmen are taking. Your task is to provide a response for student writing assignments in accordance to the following ta_rubric with the associated student_prompt for reference:" + GRADER_PROMPT + "Your response should fit the following criteria: 1) a numeric grade in accordance with the ta_rubric; and 2) at least 200 words of written feedback explaining why you assigned the numeric grade in accordance with the ta_rubric"},
            # {"role": "user", "content": "student_essay:=" + student_essay}
            {"role": "system",
             "content": "You are a teaching assistant for a university's psychology course that freshmen are taking. Please help provide constructive feedback for the students on their writing assignment based on their rubric."},
            {"role": "user", "content": "Can you help provide detailed feedback for my writing assignment based on the rubric? I'll first provide you the rubric:\n\n" + GRADER_PROMPT},
            {"role": "system",
             "content": "Of course! I'll help provide constructive feedback on your writing assignment based on the rubric!  Could you provide me with the writing assignment?"},
            {"role": "user", "content": "Here is my writing assignment: \n\n" + student_essay}
        ]
    )
    print(GPT_response)
    GPT_response_array.append(GPT_response.choices[0].message.content)
    GPT_type_array.append("ChatGPT 3.5 Turbo 0125 - Grouped - V1 (1 system message per 'messages' array)")

    # process response
    # ALA_feedback = GPT_response.choices[0].message.content

    # add to file
    with open(output_file, 'a') as file:
        file.write("Student_essay:\n")
        file.write(str(student_essay) + "\n")
        # student_essay

        # formatting
        file.write("\n")
        # --------------------------------------------------
        for i in range(50):
            file.write("-")
        file.write("\n")
        file.write("ALA:\n")
        file.write("-ta_grade = " + str(ta_grade) + "\n")
        file.write("-ta_feedback = " + str(ta_response) + "\n")

        for (row_idx, row) in enumerate(GPT_response_array):
            file.write("\n")
            # ++++++++++++++++++++++++++++++++++++++++++++++++++
            for i in range(50):
                file.write("+")
            file.write("\n")
            file.write(str(GPT_type_array[row_idx]) + "\n")
            file.write(row)
            file.write("\n")
            file.write("\n")
        # **************************************************
        for i in range(50):
            file.write("*")
        file.write("\n")
        file.write("\n")

    # # update output
    # output.delete(1.0, END)
    # output.insert(1.0, ALA_feedback)


if __name__ == "__main__":
    # grab openai key
    api_key = get_api_key()

    GPT_init(api_key)

    # uses test data
    get_test_data()

    # uncomment to be able to use custom text
    # root = tkinter_init ()
    # root.mainloop()

