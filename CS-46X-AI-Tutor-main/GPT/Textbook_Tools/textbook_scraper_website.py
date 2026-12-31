import requests
import os
# Note: you might have to change 'BeautifulSoup' to beautifulSoup4 to install
from bs4 import BeautifulSoup
import time
import random


# IMPORTANT GLOBAL VARIABLES
# change this to the URL of the table of contents you want to start scraping
URL_TOC = "https://content.one.lumenlearning.com/introductiontopsychology/"

# used to artificially delay the time in between web scrapes.
#   needed to avoid IP-blocking due to website fearing DOS attack (random intervals between 10-15 seconds)
# ________IMPORTANT NOTE:__________
#   With Intro Psych by Lumen Learning, it has 526 links across the 16 modules
#       (+6 if you include the first 2 resource modules)
#       526 * 10 = 5260 seconds / 60 = 87.66 minutes / 60 = about 1.46 hours MIN to scrape everything
#       526 * 20 = 10520 seconds / 60 = 175.33 minutes / 60 = about 2.92 hours MAX to scrape everything
DELAY_TIME = 20  # in seconds

# Used to filter chapters you want scraped. Make sure to list them as lowercase.
TOC_WHITELIST = ["chapter", "module", "section"]

# /IMPORTANT GLOBAL VARIABLES


# Used to filter out unwanted chapters/modules in the table of contents (toc)
#   returns 2 if the chapter passes the whitelist
#   returns -1 otherwise
def whitelist_filter(string_to_filter):
    for white_list_word in TOC_WHITELIST:
        if white_list_word in string_to_filter.lower():
            return 2
    return -1


# Extracts the table of contents (toc) with relevant links from the raw toc page scraping
def clean_up_html(raw_string):
    raw_html = BeautifulSoup(raw_string, 'html.parser')

    # grabs the first instance of the html class that is part of the toc
    toc = raw_html.find(class_='toc__part')

    final_toc = []
    array_toc = []

    # runs until the last chapter is hit
    while toc is not None:
        if toc is not None:
            # combines the chapter/subsection name with its respective link (if available)
            #   the delimiter should be something not found in links or chapter/subsection names
            for div in toc.findAll('div'):
                name_and_link_to_append = div.text
                try:
                    if div.find('a') is not None:
                        if div.find('a')["href"] is not None:
                            name_and_link_to_append = name_and_link_to_append + "^" + div.find('a')["href"]
                except AttributeError:
                    pass
                array_toc.append(name_and_link_to_append)

            toc = toc.find_next(class_='toc__part')

            final_toc.append(array_toc)

            array_toc = []

    final_toc_copy = []

    # removes chapters not part of the toc whitelist (i.e. irrelevant chapters)
    for (x, row) in enumerate(final_toc):
        for (y, col) in enumerate(row):
            if whitelist_filter(col) == 2:
                final_toc_copy.append(row)
            break

    final_toc = final_toc_copy
    del final_toc_copy

    return final_toc


# scrapes the table of contents page
def scrape_toc_page():
    # sets the user agent and browser headers
    #   helps prevent IP ban
    # help with setting headers from https://medium.com/swlh/tutorial-creating-a-webpage-monitor-using-python-and-running-it-on-a-raspberry-pi-df763c142dac
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.95 Safari/537.36',
        'Pragma': 'no-cache', 'Cache-Control': 'no-cache'}
    response = requests.get(URL_TOC, headers=headers)

    return clean_up_html(response.text)


# main function for scraping each page from the table of contents (toc)
def scrape_pages_main(parse_toc):
    # makes a new directory for the textbook scrapings
    textbook_path = os.path.join(os.getcwd(), "textbook")
    backup_old_path = os.getcwd()
    try:
        os.mkdir(textbook_path)
    except OSError as error:
        # Ignore error unless something breaks, usually throws if the directory already exists
        print(error)

    os.chdir(textbook_path)

    chapter_title_file = ""

    # parses through the toc array, scrapes pages, and stores them
    for (x, row) in enumerate(parse_toc):
        for (y, col) in enumerate(row):
            # For the subsections (columns 1+)
            if y != 0:
                print("--Working on subsection: " + str(y))
                subsection_title, link = col.split("^")
                page = scrape_pages_helper(link)

                # needs encoding in utf-8, otherwise it breaks from random characters
                with open(chapter_title_file + ".csv", "a", encoding="utf-8") as filehandle:
                    filehandle.write('"' + str(subsection_title) + '","' + str(page) + '"\n')
                    filehandle.close()

            # For the overall chapter (column 0)
            else:
                if "^" in col:
                    chapter_title_raw, chapter_link = col.split("^")
                else:
                    chapter_title_raw = col
                chapter_title_raw = str(chapter_title_raw)
                # makes the chapter title file-name friendly
                # credit for making strings file name friendly:
                #   https://stackoverflow.com/questions/295135/turn-a-string-into-a-valid-filename
                chapter_title_file = "".join([x if x.isalnum() else "_" for x in chapter_title_raw])

                print("Scraping: '" + chapter_title_file + "'")

                # Now we save the contents to the associated chapter's file
                if not os.path.exists(chapter_title_file + ".csv"):
                    open(chapter_title_file + ".csv", 'w+').close()
        # restore path
        os.chdir(backup_old_path)
        # Forces it to only scrape chapter 1
        return


# Helper function for scrape_pages_main()
# Scrapes the desired page, extracts the contents (including image alt text), and then returns it
def scrape_pages_helper(link):
    # Force wait, to avoid IP block
    time.sleep(random.randint(10, DELAY_TIME))
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.95 Safari/537.36',
        'Pragma': 'no-cache', 'Cache-Control': 'no-cache'}
    response = requests.get(link, headers=headers)
    raw_string = response.text

    raw_html = BeautifulSoup(raw_string, 'html.parser')

    raw_entry = raw_html.find(class_='entry-content')

    whole_section_text = ''

    for section_name in raw_entry.children:
        # detects if an image is embedded in the page
        if "<img" in str(section_name):
            try:
                # detects if the embedded image has alternative text
                if section_name.find('img')["alt"] is not None:
                    section_text = ''.join(section_name.text.split('\n'))
                    if section_name.find('img')["alt"] != "":
                        whole_section_text = whole_section_text + " " + section_name.find('img')["alt"]
            except AttributeError:
                pass

        section_text = ''.join(section_name.text.split('\n'))

        if section_text != "":
            whole_section_text = whole_section_text + " " + section_text

    return whole_section_text


if __name__ == '__main__':
    random.seed(10)

    table_of_contents = scrape_toc_page()

    scrape_pages_main(table_of_contents)