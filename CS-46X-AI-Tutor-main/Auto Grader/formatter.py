import csv
import json
import re
import tiktoken
import sys
import time

# includes information regarding token statistics and execution time
debug_mode = False
if debug_mode:
    start_time = time.time()

# token stats
# tiktoken docs https://cookbook.openai.com/examples/how_to_count_tokens_with_tiktoken
# CHANGE IF USING DIFFERENT MODEL
encoding = tiktoken.encoding_for_model("gpt-3.5-turbo-0125")


def num_tokens_from_string(string: str) -> int:
    # """Returns the number of tokens in a text string."""
    # encoding = tiktoken.get_encoding(encoding_name)
    # encoding = tiktoken.encoding_for_model("gpt-3.5-turbo-0613")
    num_tokens = len(encoding.encode(string))
    return num_tokens


GRADER_PROMPT_FILE_LOCATION = "../ALA/GRADER_PROMPTS/PSY_201/FoundationsOfPsychology.txt"


# allows the program to get the grading prompt from file
def get_grader_prompt():
    # grabs api key
    filehandle = open(GRADER_PROMPT_FILE_LOCATION, 'r')
    grader_prompt = filehandle.read()
    filehandle.close()
    return grader_prompt


FONT_SIZE_AND_TYPE = [
    'You will note each ALA instructs students to use Times New Roman, 12pt font, and has a set word range',
    'Use 12 point font and Times New Roman.',
    'needs to be 12pt font and Times New Roman',
    'I just read that it has to be in 12 point font and Times New Roman']


# Cleans up text, such by fixing broken characters or by removing unnecessary mentions of font size and type
def text_cleanup(raw_text):
    clean_a = raw_text

    # removes dangling periods ' .'
    clean_b = re.sub(' \.', ".", clean_a)
    clean_a = clean_b

    # removes dangling commas ' ,'
    clean_b = re.sub(' ,', ",", clean_a)
    clean_a = clean_b

    # removes instances of FONT_SIZE_AND_TYPE from text
    for font_rule in FONT_SIZE_AND_TYPE:
        if 'You will note each ALA instructs students to use Times New Roman, 12pt font, and has a set word range' in font_rule:
            clean_b = re.sub('use Times New Roman, 12pt font, and has', "meet", clean_a)
            clean_a = clean_b
        # catch all
        else:
            clean_b = re.sub(font_rule, "", clean_a)
            clean_a = clean_b

    # remove instances of emails, especially _____@oregonstate.edu
    # credit to ChatGPT
    # (?i) -makes entire expression case-insensitive
    # \b   -This matches a word boundary, ensuring that the email address is preceded by a space.
    # [a-z0-9._%+-]+   - matches the entire portion of the username/mail server
    # [a-z]{2,} - matches the domain of the email, must be at least 2 letters
    clean_b = re.sub(r"(?i)\b[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}\b", "", clean_a)
    clean_a = clean_b

    # remove new lines
    clean_b = re.sub(r'.\\n', ' ', clean_a)
    clean_a = clean_b

    clean_b = re.sub('\n', ' ', clean_a)
    clean_a = clean_b

    # look for \u
    # clean_b = re.sub('\u00e2\u20ac\u0153', ' ', clean_a)
    # represents opening quotation marks
    # [a-z0-9]
    # re.findall(r'[^a-zA-Z0-9.:,\'"_/()\[\]?\n\s -\-@=|!]')
    #   switched with apostrophe to prevent bugs with jsonl format
    clean_b = re.sub('\u00e2\u20ac\u0153', "'", clean_a)
    clean_a = clean_b

    # represents closing quotation marks
    clean_b = re.sub('\u00e2\u20ac\u009d', "'", clean_a)
    clean_a = clean_b

    # cleans up combined dashes and tabs
    clean_b = re.sub('\u00a5\t', "- ", clean_a)
    clean_a = clean_b
    clean_b = re.sub('-\t', "- ", clean_a)
    clean_a = clean_b

    # represents apostrophes
    clean_b = re.sub('\u00d5', "'", clean_a)
    clean_a = clean_b
    clean_b = re.sub('\u00e2\u20ac\u2122', "'", clean_a)
    clean_a = clean_b

    # opening apostrophe
    clean_b = re.sub('\u00e2\u20ac\u02dc', "'", clean_a)
    clean_a = clean_b

    # # represents —
    clean_b = re.sub('\u00e2\u20ac\u201d', "-", clean_a)
    clean_a = clean_b
    # –
    clean_b = re.sub('\u00e2\u20ac\u201c', "-", clean_a)
    clean_a = clean_b

    # represents non-breaking space in word
    clean_b = re.sub('\u00c2\u00a0', " ", clean_a)
    clean_a = clean_b

    # represents £ (now represented as \u00a31)
    clean_b = re.sub('\u00c2\u00a3', "£", clean_a)
    clean_a = clean_b

    # represents 2/3
    clean_b = re.sub('\u00e2\u2026\u201d', "2/3", clean_a)
    clean_a = clean_b

    # reps 3/4
    clean_b = re.sub('\u00c2\u00be', "3/4", clean_a)
    clean_a = clean_b

    # reps 1/4
    clean_b = re.sub('\u00c2\u00bc', "1/4", clean_a)
    clean_a = clean_b

    # reps é
    clean_b = re.sub('\u00c3\u00a9', "e", clean_a)
    clean_a = clean_b

    # reps ñ
    clean_b = re.sub('\u00c3\u00b1', "n", clean_a)
    clean_a = clean_b

    # reps ū
    clean_b = re.sub('\u00c5\u00ab', "u", clean_a)
    clean_a = clean_b

    # reps è
    clean_b = re.sub('\u00c3\u00a8', "e", clean_a)
    clean_a = clean_b

    # reps 'ffi'
    clean_b = re.sub('\u00ef\u00ac\u0192', "ffi", clean_a)
    clean_a = clean_b

    # no idea, some weird hollow, vertical, black rectangle in word?
    clean_b = re.sub('\u00e2\u20ac\u0152', " ", clean_a)
    clean_a = clean_b

    # reps …
    clean_b = re.sub('\u00e2\u20ac\u00a6', "...", clean_a)
    clean_a = clean_b

    # represents 'fi' for some reason?
    clean_b = re.sub('\u00ef\u00ac\u0081', "fi", clean_a)
    clean_a = clean_b
    clean_b = re.sub('\u00ef\u00bf\u00bdnd', "find", clean_a)
    clean_a = clean_b

    # represents 'ff'
    clean_b = re.sub('\u00ef\u00ac\u20ac', "ff", clean_a)
    clean_a = clean_b
    # reps 'fl'
    clean_b = re.sub('\u00ef\u00ac\u201a', "fl", clean_a)
    clean_a = clean_b
    # reps 'ft'
    clean_b = re.sub('o\u00ef\u00bf\u00bd', "oft", clean_a)
    clean_a = clean_b

    clean_b = re.sub('\u00ef\u00bf\u00bd', "ff", clean_a)
    clean_a = clean_b

    # represents ●
    clean_b = re.sub('\u00e2\u2014\u008f', "*", clean_a)
    clean_a = clean_b

    # reps ➢
    clean_b = re.sub('\u00e2\u017e\u00a2', "*", clean_a)
    clean_a = clean_b

    # reps � (emoji bullet point)
    clean_b = re.sub('\u00f0\u0178\u203a\u2018', "*", clean_a)
    clean_a = clean_b

    # reps •
    clean_b = re.sub('\u00e2\u20ac\u00a2', "*", clean_a)
    clean_a = clean_b

    # reps opening quotation mark/apostrophe?
    clean_b = re.sub('\u201c', "'", clean_a)
    clean_a = clean_b
    # closing quotation mark/apostrophe?
    clean_b = re.sub('\u201d', "'", clean_a)
    clean_a = clean_b

    # represents apostrophe
    clean_b = re.sub('\u2019', "'", clean_a)
    clean_a = clean_b

    # supposed to remove all  \u___'s
    misc_pattern = r'[^a-zA-Z0-9.:,\'"_/()\[\]?\n\s -\-@¼¢\\…=´`–½~³‰|!;£]'
    misc_symbols = re.findall(misc_pattern, clean_a)
    if misc_symbols:
        print(misc_symbols)

    clean_b = re.sub(misc_pattern, '', clean_a)
    # clean_b = re.sub(r'(\\u[a-zA-Z0-9]{4})+', "", clean_a)
    clean_a = clean_b

    # removes double spaces
    old_no_extra_spaces = clean_a
    new_no_extra_spaces = re.sub('  ', " ", old_no_extra_spaces)
    while re.sub('  ', " ", new_no_extra_spaces) != old_no_extra_spaces:
        copy = new_no_extra_spaces
        new_no_extra_spaces = re.sub('  ', " ", new_no_extra_spaces)
        old_no_extra_spaces = copy

    clean_b = new_no_extra_spaces
    clean_a = clean_b

    return clean_a


# used to flatten submission feedback
def flatten_feedback(ta_feedback):
    copy_a = ta_feedback

    copy_b = re.sub("\['", "", copy_a)
    copy_a = copy_b

    copy_b = re.sub('\["', "", copy_a)
    copy_a = copy_b

    copy_b = re.sub("']", "", copy_a)
    copy_a = copy_b

    copy_b = re.sub('"]', "", copy_a)
    copy_a = copy_b

    copy_b = re.sub('", "', "", copy_a)
    copy_a = copy_b

    copy_b = re.sub("', '", "", copy_a)
    copy_a = copy_b

    copy_b = re.sub("', \"", "", copy_a)
    copy_a = copy_b

    copy_b = re.sub("\", '", "", copy_a)
    copy_a = copy_b

    flattened_comments = copy_a

    return flattened_comments


# remove possible names from ta_feedback using filename
def remove_names(filename, ta_feedback):
    clean_a = ta_feedback

    # credit to ChatGPT
    # clean_b = re.sub('(hi|hello)\s+[a-z]+,/gi', "", clean_a)
    clean_b = re.sub(r'(?i)(hi)\s+([a-z]+),', "", clean_a)
    clean_a = clean_b

    # grab name by splitting filename
    filename_split = filename.split("_")
    name = filename_split[0]

    # regex finds all words before a comma that are at least 3 letters long
    potential_matches = re.findall(r'\b[a-zA-Z]{3,},', clean_a, re.IGNORECASE)
    for singular_pot_match in potential_matches:
        # see if potential match is first/last name
        #       remove if so
        # clean potential match by removing comma
        cleaned_pot_match = re.sub(',', '', singular_pot_match)
        match = re.search(cleaned_pot_match, name, re.IGNORECASE)

        if match:
            clean_b = re.sub(singular_pot_match, '', clean_a)
            clean_a = clean_b

    # break up entire ta_feedback by spaces and compare each word against name
    #       remove using re.sub() if match
    # grab each word that's at least 3 letters long
    # return clean_a
    potential_matches = re.findall(r'\b[A-Z][a-z]{3,}', clean_a)
    for singular_pot_match in potential_matches:
        # [^a-zA-Z] grabs all non-letter chars
        cleaned_pot_match = re.sub(r'[^a-zA-Z]', '', singular_pot_match)
        match = re.search(cleaned_pot_match, name, re.IGNORECASE)

        # ignore if 'Just' or 'Well'

        if cleaned_pot_match != 'Just' and cleaned_pot_match != 'Well' and match:
            clean_b = re.sub(singular_pot_match, '', clean_a)
            clean_a = clean_b

    return clean_a


# setup and clean up GRADER_PROMPT
GRADER_PROMPT = text_cleanup(get_grader_prompt())

# list of ALA csv files you want to format
file_list = ["../ALA/1893815-F22/F22_Week1_ALA_FoundationsOfPsychology/COMMENTS_F22_Week1_ALA_FoundationsOfPsychology.csv",
             "../ALA/1937847-F23/F23_Week1_ALA_FoundationsOfPsychology/COMMENTS_F23_Week1_ALA_FoundationsOfPsychology.csv",
             "../ALA/1906587-WI23/WI23_Week1_ALA_FoundationsOfPsychology/COMMENTS_WI23_Week1_ALA_FoundationsOfPsychology.csv"]
# output file ending in .jsonl
JSONL_file = "GPT_training_data.jsonl"
# leave out the first X ALA entries (including header)
#       will be used as test data
number_to_leave_out = 10

# training set
rows = []
messages = []
# test set
test_rows = []
test_messages = []
test_JSONL_file = "GPT_test_data.jsonl"

for file in file_list: 
    # read from files
    with open(file, 'r', encoding='utf-8', errors='ignore') as csvfile:
        csvreader = csv.reader (csvfile)
        counter = 0

        for row in csvreader:
            # don't train on first X essays per file
            # instead, save to test set
            if (counter < number_to_leave_out):
                if counter != 0:
                    student_prompt = text_cleanup(row[2])
                    essay = text_cleanup(row[3])
                    grade = text_cleanup(row[4])
                    ta_feedback = text_cleanup(row[5])
                    # remove possible names from ta_feedback
                    ta_feedback = remove_names(row[0], ta_feedback)

                    ta_feedback = flatten_feedback(ta_feedback)
                    test_rows.append([student_prompt, essay, grade, ta_feedback])

                counter += 1

            # row[2] = student prompt
            # row[3] = essay
            # row[4] = grade
            # row[5] = TA feedback
            else:
                student_prompt = text_cleanup(row[2])
                essay = text_cleanup(row[3])
                grade = text_cleanup(row[4])
                ta_feedback = text_cleanup(row[5])
                # remove possible names from ta_feedback
                ta_feedback = remove_names(row[0], ta_feedback)

                ta_feedback = flatten_feedback(ta_feedback)
                rows.append([student_prompt, essay, grade, ta_feedback])

if debug_mode:
    # TOKEN STATS
    # - variables
    token_num_entries = len(rows)
    # token_average_entry_tokens = 0
    token_total_entry_token_size = 0
    token_min_entry_size = sys.maxsize
    # impossible for a token size to be negative
    token_max_entry_size = -1

    # ASSUMPTION, for a ALA group, the student prompt will be the same
    # i.e. Student Prompt for FoundationsOfPsychology F22 == F23 == WI23
    # in other words row[0]} == student_prompt as it will never change for a ALA group

    # get base message template token cost
    base_message = []
    curr_message = []
    messages_system_template = {"role": "system", "content": "TA_rubric:=" + GRADER_PROMPT +
                                                        "\nstudent_prompt:=" + rows[0][0]}
    messages_system_template_end = {"role": "system", "content": "TA_rubric:=" + GRADER_PROMPT +
                                                        "\nstudent_prompt:=" + rows[2][0]}
    base_message.append(messages_system_template)
    base_message.append({"role": "user", "content": "student_essay:=" + rows[0][1]})
    base_message.append({"role": "assistant", "content": "TA_grade:=" + rows[0][2] + "\nTA_feedback:=" + rows[0][3]})
    base_message_a = {"messages": base_message}

    base_message_template_token_cost = num_tokens_from_string(str({"messages": [{"role": "system", "content": "TA_rubric:=" + GRADER_PROMPT +
                                                        "\nstudent_prompt:=" + student_prompt},
            {"role": "user", "content": "student_essay:=" + rows[0][1]},
            {"role": "assistant", "content": "TA_grade:=" + rows[0][2] + "\nTA_feedback:=" + rows[0][3]}]}))
    print("base_message_template_token_cost: " + str(base_message_template_token_cost))

# write in JSONL / GPT format
# for row in rows:
for (row_idx, row) in enumerate(rows):
    # row[0] = student prompt
    # row[1] = essay
    # row[2] = grade
    # row[3] = TA feedback

    # initialize starting message
    if row_idx == 0:
        messages_system_template = {"role": "system", "content": "TA_rubric:=" + GRADER_PROMPT +
                                                                 "\nstudent_prompt:=" + row[0]}
        curr_message = [messages_system_template]

    curr_row_system_template = {"role": "system", "content": "TA_rubric:=" + GRADER_PROMPT +
                                                                 "\nstudent_prompt:=" + row[0]}
    curr_row_user_template = {"role": "user", "content": "student_essay:=" + row[1]}
    curr_row_assistant_template = {"role": "assistant", "content": "TA_grade:=" + row[2] + "\nTA_feedback:=" + row[3]}

    # check if current row's student prompt matches the current message's student prompt
    #   make a new message if they don't match
    if messages_system_template == curr_row_system_template and (num_tokens_from_string(str(curr_message)) +
            num_tokens_from_string(str(curr_row_user_template)) +
            num_tokens_from_string(str(curr_row_assistant_template)) +
            num_tokens_from_string(str({"messages"}))
    ) <= 16385:
        curr_message.append(curr_row_user_template)
        curr_message.append(curr_row_assistant_template)
    elif messages_system_template != curr_row_system_template:
        messages.append({"messages": curr_message})

        messages_system_template = curr_row_system_template

        curr_message = [messages_system_template, curr_row_user_template, curr_row_assistant_template]

    else:
        messages.append({"messages": curr_message})

        messages_system_template = curr_row_system_template

        curr_message = [curr_row_user_template, curr_row_assistant_template]

    if debug_mode:
        # TOKEN STATS
        token_current_row = num_tokens_from_string(str(row))
        token_total_entry_token_size += token_current_row
        token_min_entry_size = min(token_min_entry_size, token_current_row)
        token_max_entry_size = max(token_max_entry_size, token_current_row)

# write results in a JSONL file
with open (JSONL_file, 'w') as out_file:
    for line in messages:
        jsonl_line = json.dumps(line) + '\n'
        out_file.write (jsonl_line)

# message format 
# {"messages": [{"role": "system", "content": "rubric"}, {"role": "user", "content": "student rubric, ALA"}, {"role": "assistant", "content": "grade, feedback"}]}

if debug_mode:
    # TOKEN STATS
    print("TOKEN STATS:")
    print("-Number of 'messages':" + str(len(messages)))
    # get token size of GRADER_PROMPT
    print("-GRADER_PROMPT TOKEN SIZE: " + str(num_tokens_from_string(GRADER_PROMPT)))

    token_average_entry_tokens = token_total_entry_token_size / token_num_entries
    print("-Average user + assistant token count: " + str(token_average_entry_tokens))
    print("-Total user + assistant token count: " + str(token_total_entry_token_size))
    print("-Max user + assistant token count: " + str(token_max_entry_size))
    print("-Min user + assistant token count: " + str(token_min_entry_size))
    print("-Total messages file token count (raw):" + str(num_tokens_from_string(str(messages))))

    print("-num_tokens_from_string(GRADER_PROMPT)*len(messages):" +
          str(num_tokens_from_string(GRADER_PROMPT)*(len(messages)-1))
          )

    print("-Execution time: %s seconds" % (time.time() - start_time))

# prepare test set
# write in JSONL / GPT format
for row in test_rows:
    # row[0] = student prompt
    # row[1] = essay
    # row[2] = grade
    # row[3] = TA feedback
    test_messages.append (
        {"messages": [{"role": "system", "TA_rubric": GRADER_PROMPT, "student_prompt": "'''" + row[0] + "'''"},
        {"role": "user", "student_essay": row[1]},
        {"role": "assistant", "TA_grade": row[2], "TA_feedback": row[3]}]}
    )

# write results in a JSONL file
with open (test_JSONL_file, 'w') as out_file:
    for line in test_messages:
        jsonl_line = json.dumps(line) + '\n'
        out_file.write(jsonl_line)
