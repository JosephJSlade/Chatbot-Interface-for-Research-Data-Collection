Canvas Quiz Scraper

    How to export Canvas course:
        1. Follow this guide, ensuring you export Course and not Quiz https://community.canvaslms.com/t5/Instructor-Guide/How-do-I-export-a-Canvas-course/ta-p/785
        2. In case guide goes offline:
            2.1. Log into Canvas
            2.2. Open the desired Canvas course
            2.3. In Course Navigation, click the Settings link.
            2.4. Click the Export Course Content link.
            2.5. In the Export Type heading
                2.5.1. Select "Course"
                2.5.2. Click the "Create Export" button.
            2.6. Wait for course export to finalize
            2.7. Click "New Export" to download if on same page as 2.6.
                2.7.1. If not on the same page, navigate back to 2.5. and click "Course Export from Y ago"
            2.8. Once export has been downloaded, change the file extension from ".imscc" to ".zip"
                2.8.1. To see file extensions on Windows, select 'View' tab in File Explorer and enable "File Name Exentions" Show/Hide group
            2.9. Ensure you have 7-Zip downloaded https://www.7-zip.org/ (or any other decent file extractor as default Windows will not be able to extract all)
            2.10. Right click file and select "7-Zip > Extract files..."
                2.10.1. Keep note of this new directory for the next step

    How to Run:
        1. Pip install "BeautifulSoup" Python library.
        2. Open the "canvas_quiz_course_export_scraper.py" file.
        3. Set global variables:
            3.1. SCRAPINGS_DIRECTORY - Creates new directory in designated filepath to house quiz scrapings output. 
                3.1.1. Directory should ONLY be used for **quiz** scrapings as it WILL be deleted whenever this program is run
            3.2. COURSE_EXPORT_DIRECTORY_NAME - Contains filepath for unzipped extracted course. This should be for the base directory
            3.2. DELIMITER - Custom string used to designate the delimiter used to differentiate between when the answer ends and when its respective feedback/explanation begins
        4. Run program
        5. Remember to save quiz_scrapings directory somewhere if you want the scrapings for later