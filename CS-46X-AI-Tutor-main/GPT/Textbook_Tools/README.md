How to Set Up:
1. Website Version:
    - Pip install 'BeautifulSoup' Python library
    - Open the "textbook_scraper_website.py" file.
    - Set global variables:
        - URL_TOC - Change this to the URL of the table of contents you want to start scraping
        - DELAY_TIME - used to artificially delay the time in between web scrapes. needed to avoid IP-blocking due to the website fearing DOS attack (random intervals between 10-15 seconds)
        - TOC_WHITELIST - Used to filter chapters you want scraped. Make sure to list them as lowercase
    - Run program

2. XML File Version:
    - Pip install 'BeautifulSoup' Python library
    - Open the "textbook_scraper_xml.py" file.
    - Set global variables:
        - TITLE_BLACKLIST - Used to filter out titles of submodules you do not want scraped. Make sure to list them as lowercase.
        - SCRAPINGS_DIRECTORY - Used to designate the name of the directory to house scrapings
          - NOTE: directory should ONLY be used for scrapings as it WILL be deleted whenever this program is run
        - TEXT_MIN - Used to specify the minimum required size of the content being scraped per submodule
    - Run program



Additional Documentation:
https://beautiful-soup-4.readthedocs.io/en/latest/