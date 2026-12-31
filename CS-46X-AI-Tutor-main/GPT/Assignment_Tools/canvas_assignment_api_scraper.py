import requests
import time
import pandas as pd

# IMPORTANT GLOBAL VARIABLES

# Used to store the filename of where your Canvas API key is located
CANVAS_API_KEY_FILE_NAME = "canvas_api_key.txt"

# Used to store the Canvas API key
CANVAS_API_KEY = ""

# Used to access the correct course via API. VERIFY THAT THIS MATCHES THE DESIRED COURSE
COURSE_ID = "1937847"

# Used to access the correct assignment via API. VERIFY THAT THIS MATCHES THE DESIRED ASSIGNMENT
ASSIGNMENT_ID = "9334936"

# Should contain filepath to where the processed CSV file is located
#   For Windows users: Change \ -> /
CSV_TO_READ = '1937847-F23/F23_Week10_ALA_ApplyingClassToLife/PROCESSED_SUBMISSIONS_F23_Week10_ALA_ApplyingClassToLife.csv'

# Should contain filepath to where the CSV with comments file should be saved
#   For Windows users: Ensure all \'s are changed to: /
CSV_OUTPUT_COMMENTS = "1937847-F23/F23_Week10_ALA_ApplyingClassToLife/COMMENTS_F23_Week10_ALA_ApplyingClassToLife.csv"

# /IMPORTANT GLOBAL VARIABLES


# retrieves Canvas API key from CANVAS_API_KEY_FILE_NAME
def get_api_key():
    # grabs api key
    filehandle = open(CANVAS_API_KEY_FILE_NAME, 'r')
    canvas_api_key = filehandle.read()
    filehandle.close()

    return canvas_api_key


# Use this to ensure that your CANVAS_API_KEY works
#   Response (200) should include your ID and Name
def test_api_call():
    url = 'https://canvas.oregonstate.edu/api/v1/users/self'
    headers = {
        'Authorization': 'Bearer ' + CANVAS_API_KEY,
        'Content-Type': 'application/json'
    }

    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        pass
    else:
        print(response)
        print(response.text)
        print("API KEY INVALID. Please ensure you have it entered correctly and that it's located in: "
              + CANVAS_API_KEY_FILE_NAME)
    return


# Goes through all submission pages of the URL, passing each page to  get_assignment_details_helper()
#       so that all submissions per page can be processed for comments
def get_assignment_details_main():
    # test call to start loop
    url = 'https://canvas.oregonstate.edu/api/v1/courses/1906587/' \
          'assignments/9077387/submissions?include=submission_comments&page=1'
    headers = {
        'Authorization': 'Bearer ' + CANVAS_API_KEY,
        'Content-Type': 'application/json'
    }
    response = requests.get(url, headers=headers)

    # Check CSV file encoding via Notepad++ (says at the bottom right)
    csv_copy = pd.read_csv(CSV_TO_READ, encoding="ANSI")
    # csv_copy = pd.read_csv(CSV_TO_READ, encoding="utf-8")
    # csv_copy = pd.read_csv(CSV_TO_READ, encoding="ISO-8859-1")
    # credit on how to add a column by:
    #       https://youtu.be/4LUxo2T3iRc
    csv_copy['Comment(s)'] = ""

    page_number = 1
    while response.json():
        print("PAGE: " + str(page_number))

        url = 'https://canvas.oregonstate.edu/api/v1/courses/' + str(COURSE_ID) + '/' \
              'assignments/' + str(ASSIGNMENT_ID) + '/submissions?include=submission_comments&page=' + str(page_number)
        headers = {
            'Authorization': 'Bearer ' + CANVAS_API_KEY,
            'Content-Type': 'application/json'
        }
        response = requests.get(url, headers=headers)

        attempts = 0
        while response.status_code != 200:
            # executes if page does not exist
            if response.status_code == 404:
                print(response)
                print(response.text)
                return
            # executes if rate limited (403) but delays still don't refresh rate limit or if unauthorized to view page
            elif attempts >= 4:
                print(response)
                print(response.text)
                return
            # executes if rate limit has been exceeded by current API key
            #   attempts to wait for rate limit to refresh before retrying API call
            else:
                print("TIMEOUT: Attempt " + str(attempts))
                attempts += 1
                # waits a second to let rate limit refresh before trying again
                time.sleep(1)
                response = requests.get(url, headers=headers)
        # executes if response's status code is good (200)
        get_assignment_details_helper(response, csv_copy)
        page_number += 1

        # used for debugging +++++++++++++++++++++++++++++++++++++++++++++++++++++++
        # csv_copy.to_csv("test.csv", index=False)
        # return
    csv_copy.to_csv(CSV_OUTPUT_COMMENTS, index=False)
    return


# Adds submission_comments to csv_copy based on the submission_id
def add_submission_comments(submission_id, submission_comments, csv_copy):
    # credit for how to edit a specific row's column by:
    #       https://towardsdatascience.com/a-really-simple-way-to-edit-row-by-row-in-a-pandas-dataframe-75d339cbd313
    csv_copy.loc[csv_copy["CANVASID"] == submission_id, 'Comment(s)'] = submission_comments

    return


# Used to get details on the assignment submissions (such as comments)
def get_assignment_details_helper(response, csv_copy):
    submissions_list = response.json()

    # loops through all submissions per API call (10 max per page)
    for individual_submission in submissions_list:
        # this will be used to join the submission's comment(s) with the CSV's CANVASID
        submission_user_id = individual_submission['user_id']
        print(submission_user_id)

        submission_comments = []
        # loop that adds all comments to submission_comments
        if individual_submission['submission_comments'] is not None:
            for comment_idx in individual_submission['submission_comments']:
                submission_comments.append(comment_idx['comment'])
            if len(submission_comments) >= 1:
                # send comments to add_submission_comments so that they can be added to the csv
                add_submission_comments(submission_user_id, str(submission_comments), csv_copy)

        # used for debugging +++++++++++++++++++++++++++++++++++++++++++++++++++++++
        # return
    return


if __name__ == '__main__':
    CANVAS_API_KEY = get_api_key()

    test_api_call()

    get_assignment_details_main()
