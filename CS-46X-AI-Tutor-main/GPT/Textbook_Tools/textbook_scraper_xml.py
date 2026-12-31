import os
import shutil
# Note: you might have to change 'BeautifulSoup' to beautifulSoup4 to install
from bs4 import BeautifulSoup
import lxml
import re
import pandas

# IMPORTANT GLOBAL VARIABLES

# Used to filter out titles of submodules you do not want scraped. Make sure to list them as lowercase.
TITLE_BLACKLIST = ["assignment", "discussion", "course resources", "faculty resources", "module ", "Fresh Take"]

# Used to designate the name of the directory to house scrapings
# NOTE: directory should ONLY be used for scrapings as it WILL be deleted whenever this program is run
SCRAPINGS_DIRECTORY = "textbook"

# /IMPORTANT GLOBAL VARIABLES


# Used to create a table of contents (toc) 1D array
#   where each item is the conjoined string of the title and its ID, delimited via '^'
def gather_toc_ids():
    # grab raw content from xml file
    filehandle = open("Intro-Psych-1698075151._vanilla.xml", 'r', encoding="utf8")
    raw_xml_file_contents = filehandle.read()
    filehandle.close()

    chapter_info_array = []

    raw_xml = BeautifulSoup(raw_xml_file_contents, 'xml')

    # loops through all item tags and makes the 1D toc array
    xml_item = raw_xml.find('item')
    while xml_item is not None:
        if xml_item.find('wp:post_type').get_text().lower() == "post" and "Module " in \
                str(xml_item.find('title').get_text()):
            chapter_title_and_id = str(xml_item.find('title').get_text()) + "^" + \
                                   str(xml_item.find('wp:post_id').get_text())
            chapter_info_array.append(chapter_title_and_id)

        xml_item = xml_item.find_next('item')

    # print(chapter_info_array)
    return chapter_info_array


# Used to filter out unwanted submodules
#   returns 2 if the submodule is not in the blacklist
#   returns -1 otherwise
def blacklist_filter(string_to_filter):
    for black_list_word in TITLE_BLACKLIST:
        if black_list_word.lower() in string_to_filter.lower():
            return -1
    return 2


# main function for scraping each page from the table of contents (toc)
def scrape_pages_main(parse_toc):
    # grab raw content from xml file
    filehandle = open("Intro-Psych-1698075151._vanilla.xml", 'r', encoding="utf8")
    raw_xml_file_contents = filehandle.read()
    filehandle.close()

    # makes a new directory for the textbook scrapings
    textbook_path = os.path.join(os.getcwd(), SCRAPINGS_DIRECTORY)
    backup_old_path = os.getcwd()
    try:
        os.mkdir(textbook_path)
    except OSError as error:
        # Ignore error unless something breaks, usually throws if the directory already exists
        print(error)
        # if 'textbook' directory exists, delete it and make it again
        shutil.rmtree(textbook_path)
        os.mkdir(textbook_path)

    os.chdir(textbook_path)

    chapter_title_file = ""

    raw_xml = BeautifulSoup(raw_xml_file_contents, 'xml')

    # loops through all item tags (most of which are submodules)
    xml_item = raw_xml.find('item')
    while xml_item is not None:
        if xml_item.find('wp:post_type').get_text().lower() == "post" and \
                blacklist_filter(xml_item.find('title').get_text()) == 2:
            # tells you what submodule is being scraped
            print(xml_item.find('title').get_text())

            scraped_content = scrape_submodule_helper(xml_item.find('content:encoded').get_text())
            cleaned_string = clean_up_scrapings(str(scraped_content))

            submodule_title = xml_item.find('title')
            submodule_parent = xml_item.find('wp:post_parent')
            submodule_menu_order = xml_item.find('wp:menu_order')

            save_scraping(parse_toc, submodule_title.get_text(), cleaned_string, submodule_parent.get_text(),
                          submodule_menu_order.get_text())

        xml_item = xml_item.find_next('item')

    # restore path
    os.chdir(backup_old_path)

    return


# cleans up scraped content by removing []'s and Non-breaking spaces
def clean_up_scrapings(string_to_clean):
    # this is done to reduce memory usage and to make conversions easier
    clean_a = string_to_clean

    # Help on how to remove []'s by:
    #   https://stackoverflow.com/questions/14596884/remove-text-between-and
    clean_b = re.sub("[\[].*?[\]]", "", clean_a)
    clean_a = clean_b

    # Removes all instances of 'You can view the transcript for ___ here (opens in new window).'
    #   Reason: Not needed since the model won't watch the video.
    clean_b = re.sub("You can view the transcript for.*?here.*?\.", " ", clean_a)
    clean_a = clean_b

    # Breaks up most words accidentally attached to links
    clean_b = re.sub("([0-9])([A-Z])([a-z])", r"\1 \2\3", clean_a)
    clean_a = clean_b

    # Adds space between a ending character and the start of the new sentence
    clean_b = re.sub("([.,?,!])([A-Z])([a-z])", r"\1 \2\3", clean_a)
    clean_a = clean_b

    # Splits most words
    clean_b = re.sub("([a-z])([a-z])([a-z])([A-Z])([a-z])([a-z])", r"\1\2\3 \4\5\6", clean_a)
    clean_a = clean_b

    # Removes all links
    #   Note: Might lose some words, but loss should be negligible and worth
    #       the improved accuracy of not including links
    clean_b = re.sub("http.*? ", " ", clean_a)
    clean_a = clean_b


    # Help on how to remove non-breaking spaces by:
    #   https://stackoverflow.com/questions/61300904/removing-narrow-no-break-space-unicode-characters-u00a0-in-python-nlp
    clean_b = re.sub(r'\s', " ", clean_a)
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

    # removes dangling periods ' .'
    clean_b = re.sub(' \.', ".", clean_a)
    clean_a = clean_b

    # doubles up quotation marks. prevents content leaking into adjacent cells
    # thanks to Wikipedia for the quick fix
    #   https://en.wikipedia.org/wiki/Delimiter-separated_values
    clean_b = re.sub('"', '""', clean_a)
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
    #   I dont know if 1 vs 2 underscores matter? But, better to collapse 3+ to 2 at least
    old_no_extra_underscore = clean_a
    new_no_extra_underscore = re.sub('___', "__", old_no_extra_underscore)
    while re.sub('___', "__", new_no_extra_underscore) != old_no_extra_underscore:
        copy = new_no_extra_underscore
        new_no_extra_underscore = re.sub('___', "__", new_no_extra_underscore)
        old_no_extra_underscore = copy

    clean_b = new_no_extra_underscore
    clean_a = clean_b

    return clean_a


# saves the scraping to its respective file (or Misc_scrapings.csv if it can't be found in the toc)
def save_scraping(parse_toc, submodule_title, cleaned_string, submodule_parent_id, submodule_menu_id):
    for (x, row) in enumerate(parse_toc):
        # split each index
        module_title, module_id = row.split("^")

        if submodule_parent_id == module_id:
            # makes the chapter title file-name friendly
            # credit for making strings file name friendly:
            #   https://stackoverflow.com/questions/295135/turn-a-string-into-a-valid-filename
            chapter_title_file = "".join([x if x.isalnum() else "_" for x in module_title])

            # needs encoding in utf-8, otherwise it breaks from random characters
            with open(str(chapter_title_file) + ".csv", "a", encoding="utf-8") as filehandle:
                filehandle.write('"' + str(submodule_title) + '","' + str(cleaned_string) +
                                 '","' + str(submodule_menu_id) + '"\n')
                filehandle.close()
            return

    # executes if submodule_title is not in toc
    with open("Misc_scrapings.csv", "a", encoding="utf-8") as filehandle:
        filehandle.write('"' + str(submodule_title) + '","' + str(cleaned_string) + '"\n')
        filehandle.close()

    return


# Helper function for scrape_pages_main()
# Scrapes the desired submodule, extracts the contents (including image alt text), and then returns it
def scrape_submodule_helper(raw_contents):
    raw_html = BeautifulSoup(raw_contents, 'html.parser')

    whole_section_text = ''

    for section_name in raw_html.children:
        # return as soon as "Contribute!" is reached (marks the end of useful content)
        if "Contribute!" in str(section_name):
            return whole_section_text
        # detects if an image is embedded in the page
        if "<img" in str(section_name):
            try:
                # detects if the embedded image has alternative text
                if section_name.find('img') is not None:
                    if section_name.find('img')["alt"] is not None:
                        if section_name.find('img')["alt"] != "":
                            whole_section_text = whole_section_text + " " + section_name.find('img')["alt"]
            except AttributeError:
                pass
            except KeyError:
                pass

        section_text = ''.join(section_name.text.split('\n'))

        if section_text != "":
            whole_section_text = whole_section_text + " " + section_text

    return whole_section_text


# Sorts the csv files in the SCRAPINGS_DIRECTORY based on their menu_order column
def sort_csvs():
    # credit for how to iterate over files in a directory:
    #   https://www.geeksforgeeks.org/how-to-iterate-over-files-in-directory-using-python/
    for filename in os.scandir(SCRAPINGS_DIRECTORY):
        if filename.is_file():
            # credit for how to sort csv files by column in python:
            #   https://www.geeksforgeeks.org/how-to-sort-data-by-column-in-a-csv-file-in-python/
            try:
                csvData = pandas.read_csv(filename.path, delimiter=",", header=None)
                csvData.sort_values(csvData.columns[2],
                                    axis=0,
                                    inplace=True)
                csvData.drop(csvData.columns[2],
                                    axis=1,
                                    inplace=True)
                csvData.to_csv(filename.path, header=False, index=False)
            except OSError as error:
                # Will throw an error if any of the files are currently in use by another process
                print(error)
            # ignores csv files with no menu_order columns
            except IndexError:
                pass
    return


if __name__ == '__main__':
    # Collects the table of contents (toc) from the xml file
    table_of_contents = gather_toc_ids()

    # scrapes the rest of the xml file and orders scrapings based on toc
    #   scrapings stored in the SCRAPINGS_DIRECTORY
    scrape_pages_main(table_of_contents)

    # sorts the csv files in the SCRAPINGS_DIRECTORY based on menu_order column
    sort_csvs()
