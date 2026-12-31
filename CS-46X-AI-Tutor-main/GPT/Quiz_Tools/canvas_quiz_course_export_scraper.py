import os
# Note: you might have to change 'BeautifulSoup' to beautifulSoup4 to install
from bs4 import BeautifulSoup
import re

# IMPORTANT GLOBAL VARIABLES

# Used to designate the name of the directory to house scrapings
# NOTE: directory should ONLY be used for __quiz__ scrapings as it WILL be deleted whenever this program is run
SCRAPINGS_DIRECTORY = "quiz_scrapings"

# Used to store the filepath of where the course export directory is (once it has been converted from imscc to zip and unzipped)
COURSE_EXPORT_DIRECTORY_NAME = "general-psychology-psy-201-001-f2022-export"

# Used to designate the delimiter used to differentiate between when the answer ends and
#   when its respective feedback/explanation begins
DELIMITER = "^__^"

# /IMPORTANT GLOBAL VARIABLES

# Scrapes the imsmanifest.xml file Canvas includes in the course export
#       which serves as a organizational file for the entire export folder
def scrape_manifest_file():
    # grab raw content from manifest xml file
    filehandle = open( COURSE_EXPORT_DIRECTORY_NAME + "/imsmanifest.xml", 'r', encoding="utf8")
    raw_manifest_contents = filehandle.read()
    filehandle.close()

    question_bank_name_array = []

    raw_xml = BeautifulSoup(raw_manifest_contents, 'xml')

    # loops through all item tags and makes the 1D toc (table of contents) array
    xml_resource = raw_xml.find('resource')
    while xml_resource is not None:
        try:
            # searches resource's href for Regex expression that only question bank files have
            # credit on how to use Regex to find occurences in a string:
            #       https://www.guru99.com/python-regular-expressions-complete-tutorial.html
            if re.search('non_cc_assessments.*?\.xml\.qti', xml_resource['href']):
                question_bank_name_array.append(xml_resource['href'])
        except KeyError:
            pass

        xml_resource = xml_resource.find_next_sibling('resource')

    scrape_question_bank_files_main(question_bank_name_array)

    return


# Cycles through all question banks (qb) in question_bank_name_array
def scrape_question_bank_files_main(question_bank_name_array):
    for qb_file_path in question_bank_name_array:
        scrape_question_bank_files_helper(qb_file_path)
    return


# cleans up scraped content by removing []'s and Non-breaking spaces
def clean_up_scrapings(string_to_clean):
    # this is done to reduce memory usage and to make conversions easier
    clean_a = string_to_clean

    # removes double spaces
    old_no_extra_spaces = clean_a
    new_no_extra_spaces = re.sub('  ', " ", old_no_extra_spaces)
    while re.sub('  ', " ", new_no_extra_spaces) != old_no_extra_spaces:
        copy = new_no_extra_spaces
        new_no_extra_spaces = re.sub('  ', " ", new_no_extra_spaces)
        old_no_extra_spaces = copy

    clean_b = new_no_extra_spaces
    clean_a = clean_b

    # removes dangling periods ' .'
    clean_b = re.sub(' \.', ".", clean_a)
    clean_a = clean_b

    # removes excess newlines
    clean_b = re.sub('\n', "", clean_a)
    clean_a = clean_b

    # removes double dashes
    old_no_extra_dashes = clean_a
    new_no_extra_dashes = re.sub('--', "-", old_no_extra_dashes)
    while re.sub('--', "-", new_no_extra_dashes) != old_no_extra_dashes:
        copy = new_no_extra_dashes
        new_no_extra_dashes = re.sub('--', "-", new_no_extra_dashes)
        old_no_extra_dashes = copy

    clean_b = new_no_extra_dashes
    clean_a = clean_b

    # removes triple underscores
    #   I don't know if 1 vs 2 underscores matter? But, better to collapse 3+ to 2 at least
    old_no_extra_underscore = clean_a
    new_no_extra_underscore = re.sub('___', "__", old_no_extra_underscore)
    while re.sub('___', "__", new_no_extra_underscore) != old_no_extra_underscore:
        copy = new_no_extra_underscore
        new_no_extra_underscore = re.sub('___', "__", new_no_extra_underscore)
        old_no_extra_underscore = copy

    clean_b = new_no_extra_underscore
    clean_a = clean_b

    return clean_a


# Scrapes the given question bank (qb) given its file path
# Exports the resulting scrapings to a CSV file corresponding to the qb's name
def scrape_question_bank_files_helper(qb_file_path):
    # grab raw content from qb xml file
    filehandle = open(COURSE_EXPORT_DIRECTORY_NAME + "/" + qb_file_path, 'r', encoding="utf8")
    raw_manifest_contents = filehandle.read()
    filehandle.close()

    raw_xml = BeautifulSoup(raw_manifest_contents, 'xml')

    print(qb_file_path)

    # first <fieldlabel> should have value 'bank_title' with <fieldentry> having the name of the qb
    # check each <item> for each question
    # finds name of the qb (if any)
    qb_name = 'No_Name'
    xml_resource = raw_xml.find('qtimetadatafield')
    while xml_resource is not None:
        try:
            if xml_resource.find('fieldlabel') and 'bank_title' in xml_resource.find('fieldlabel').string \
                    and xml_resource.find('fieldentry'):
                qb_name = xml_resource.find('fieldentry').string
                break
        except KeyError:
            pass
        xml_resource = xml_resource.find_next_sibling('qtimetadatafield')

    # makes the qb name file-name friendly
    # credit for making strings file name friendly:
    #   https://stackoverflow.com/questions/295135/turn-a-string-into-a-valid-filename
    qb_name = "".join([x if x.isalnum() else "_" for x in qb_name])
    print("qb_name:" + qb_name)

    # Create Excel sheet, have its name be qb_name with its file name be its unique identifier
    #       (used to avoid duplicate qbs with the same name)
    # exctract qb_file_path's unique identifier
    # ex: non_cc_assessments/g03129db049eb1ab176ea22e260efc85b.xml.qti
    #   => [non_cc_assessments/g03129db049eb1ab176ea22e260efc85b, xml, qti]
    qb_file_path_split_periods = qb_file_path.split(".")
    qb_file_path_split_slashes = qb_file_path_split_periods[0].split("/")
    excel_name = SCRAPINGS_DIRECTORY + "/" + qb_name + "_" + qb_file_path_split_slashes[1] + ".csv"
    print("excel_name: " + excel_name)

    # see if file exists, overwrite if so
    if not os.path.exists(excel_name):
        open(excel_name, 'w+').close()
    else:
        open(excel_name, 'w').close()

    # keeps track of the max possible answers
    max_possible_answers = 0

    # loops through all questions (each <item> corresponds to a question object)
    xml_item = raw_xml.find('item')
    while xml_item is not None:
        # get base question
        # first <mattext> SHOULD have the question
        xml_base_question = xml_item.find('mattext')

        # process the xml_base_question's contents through a html parser since it might have html tags
        base_question_parsed = BeautifulSoup(xml_base_question.get_text(), 'html.parser')

        # clean up base_question_parsed
        base_question_cleaned = clean_up_scrapings(base_question_parsed.get_text())
        print(base_question_cleaned)

        # gather answer ids
        xml_qtimetadatafield = xml_item.find('qtimetadatafield')
        singular_question_id_array = []
        while xml_qtimetadatafield is not None:
            try:
                # only the <qtimetadatafield> with a <fieldlabel> that contains 'original_answer_ids'
                #       will have the answer ids
                #       break when found
                if xml_qtimetadatafield.find('fieldlabel') \
                        and 'original_answer_ids' in xml_qtimetadatafield.find('fieldlabel').string \
                        and xml_qtimetadatafield.find('fieldentry'):
                    singular_question_id_array_raw = xml_qtimetadatafield.find('fieldentry').string
                    # credit for showing how to split a string into a list by:
                    #    https://stackoverflow.com/questions/7844118/how-to-convert-comma-delimited-string-to-list-in-python
                    singular_question_id_array_split = singular_question_id_array_raw.split(',')

                    break
            except KeyError:
                pass
            xml_qtimetadatafield = xml_qtimetadatafield.find_next_sibling('qtimetadatafield')

        # gather actual answers
        xml_presentation = xml_item.find('presentation')
        xml_response_label = xml_presentation.find('response_label')
        while xml_response_label is not None:
            # gathers 'ident' (aka answer ID) of the current response_label (aka answer object)
            answer_id = xml_response_label.get('ident')

            # gathers 'mattext', which is the answer object's text
            answer_text = xml_response_label.find('mattext').get_text()

            # checks to see if answer is an image
            # check to see if the image has alt text, give a warning if so
            if 'img src=' in answer_text:
                if 'alt=' in answer_text:
                    base_question_parsed = BeautifulSoup(answer_text, 'html.parser')

                    answer_text = base_question_parsed.find('img').get('alt')
                else:
                    print("WARNING: NO ALT TEXT GIVEN FOR IMAGE")
                    answer_text = '.'

            # add possible answer text into array
            answer_idx = singular_question_id_array_split.index(answer_id)
            singular_question_id_array_split[answer_idx] = answer_id + DELIMITER + answer_text

            xml_response_label = xml_response_label.find_next_sibling('response_label')

        # go through each <respcondition> to find which <varequal> has a sibling
        #       <setvar> (which denotes score for correct answers)
        # <resprocessing> contains all scores
        # <respcondition> contains a answer id and its score (if correct, otherwise None)
        # find which answer id has a <setvar>/score
        #   correlates to the correct answer(s)
        xml_resprocessing = xml_item.find('resprocessing')
        xml_respcondition = xml_resprocessing.find('respcondition')
        while xml_respcondition is not None:
            # only check the ids of the <respcondition> with <setvar> as it has the correct answer ids
            if xml_respcondition.find('setvar'):
                # <varequal> has the answer id
                answer_id = xml_respcondition.find('varequal').get_text()

                for (row_idx, row) in enumerate(singular_question_id_array_split):
                    # split each index
                    array_id, array_text, *optional_arr = row.split(DELIMITER)

                    if answer_id == array_id:
                        singular_question_id_array_split[row_idx] = "Correct" + DELIMITER + row
                    else:
                        singular_question_id_array_split[row_idx] = "Incorrect" + DELIMITER + row

            xml_respcondition = xml_respcondition.find_next_sibling('respcondition')

        # gather feedback for each possible answer
        # <itemfeedback> has the feedback in its child <mattext>
        xml_itemfeedback = xml_item.find('itemfeedback')
        while xml_itemfeedback is not None:
            # xml_itemfeedback's ident format is 'ID_fb'
            # get just ID
            feedback_id, *_ = xml_itemfeedback.get('ident').split('_')
            feedback_text = xml_itemfeedback.find('mattext').get_text()

            for (row_idx, row) in enumerate(singular_question_id_array_split):
                # split each index
                array_correctness, array_id, array_text, *_ = row.split(DELIMITER)

                if feedback_id == array_id:
                    singular_question_id_array_split[row_idx] = \
                        array_correctness + DELIMITER + \
                        array_id + DELIMITER + \
                        array_text + DELIMITER + \
                        feedback_text
                    break

            xml_itemfeedback = xml_itemfeedback.find_next_sibling('itemfeedback')
        print(singular_question_id_array_split)

        # merge all singular_question_id_array_split into one string, delimited by ,'s
        excel_all_answers = ""
        for possible_answer in singular_question_id_array_split:
            # split current possible_answer and remove ID field
            possible_answer_correctness, possible_answer_id, *_ = possible_answer.split(DELIMITER)
            possible_answer = possible_answer_correctness
            for possible_answer_part in _:
                possible_answer = possible_answer + DELIMITER + possible_answer_part

            if excel_all_answers == "":
                excel_all_answers = '"' + possible_answer
            else:
                excel_all_answers = excel_all_answers + '","' + possible_answer

        # add to Excel sheet
        # add new line when done
        # needs encoding in utf-8, otherwise it breaks from random characters
        with open(excel_name, "a", encoding="utf-8") as filehandle:
            filehandle.write('"' + str(base_question_cleaned) + '",' + str(excel_all_answers) +
                             '"\n')
            filehandle.close()

        xml_item = xml_item.find_next_sibling('item')

        # see if length of question array is longer than max_possible_answers
        if len(singular_question_id_array_split) > max_possible_answers:
            max_possible_answers = len(singular_question_id_array_split)

    # add header to qb_name csv, taking into account max_possible_answers
    csv_header = ""
    for idx in range(max_possible_answers):
        if csv_header == "":
            csv_header = "Question,Possible_Answer" + str(idx+1) \
                        + ": (In)Correct" + DELIMITER \
                        + "Text" + DELIMITER \
                        + "Feedback(Optional)"
        else:
            csv_header = csv_header + ",Possible_Answer" + str(idx+1) \
                        + ": (In)Correct" + DELIMITER \
                        + "Text" + DELIMITER \
                        + "Feedback(Optional)"

    # credit on how to easily add line to beginning of a file by:
    #       https://stackoverflow.com/a/49546923
    with open(excel_name, 'r', encoding='UTF-8') as contents:
        save = contents.read()
    with open(excel_name, 'w') as contents:
        contents.write(csv_header)
        contents.write("\n")
        contents.write(save)
    return


if __name__ == '__main__':
    scrape_manifest_file()
