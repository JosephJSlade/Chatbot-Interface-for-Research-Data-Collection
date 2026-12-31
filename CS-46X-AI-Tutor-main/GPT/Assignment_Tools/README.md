How to Set Up:
1. Generate API Key:
    - Go to Canvas
    - Select Profile Icon
    - Select 'Settings'
    - Navigate to 'Approved Integrations:' section
    - Click '+ New Access Token'
    - Fill out 'Purpose' field (why you're making the token, will appear in the 'Approved Integrations:' list)
        - Optional: Include an expiration date in the 'Expires' field.
            - Leave empty for no expiration
    - Click 'Generate Token'
    - ___IMPORTANT: COPY STRING NEXT TO 'Token' FIELD AND SAVE IT SOMEWHERE___
        - As soon as you leave the page, you will not be able to see the token ever again. You will have to regenerate it.

2. Optional: Test API Key:
    - Use an API development platform such as Insomnia (later versions not recommended due to alleged bloat and lack of development)
        (recommended ver: v2023.2.2, https://github.com/Kong/insomnia/releases/tag/core%402023.2.2 ) or Postman.
    - Create a sample GET request for 'https://canvas.oregonstate.edu/api/v1/users/self'
        (replace 'canvas.oregonstate.edu' for your institution)
    - For Authorization/Auth, Select 'Bearer' as the authorization/token method
    - Ensure 'Enabled' field is checked
    - For Token field, paste your Canvas API key
    - Leave 'Prefix' field blank
    - Click 'Send'
    - Should receive a 200 OK response with the body containing your id, name, and other information

3. Running the program:
    - Pip install "pandas" Python library
    - Open the "canvas_assignment_api_scraper.py" file.
    - Set global variables:
        - CANVAS_API_KEY_FILE_NAME - Stores filepath of where your Canvas API key is located
        - COURSE_ID - Used to access the correct course via API. VERIFY THAT THIS MATCHES THE DESIRED COURSE.
          - This value can be found in the URL.
          - Ex: https://canvas.oregonstate.edu/courses/1958335/assignments/9582905?confetti=true 
          - 1958335 is the COURSE_ID
        - ASSIGNMENT_ID - Used to access the correct assignment via API. VERIFY THAT THIS MATCHES THE DESIRED ASSIGNMENT
          - This value can be found in the URL.
          - Ex: https://canvas.oregonstate.edu/courses/1958335/assignments/9582905?confetti=true 
          - 9582905 is the ASSIGNMENT_ID
        - CSV_TO_READ - Contains filepath to where the processed CSV file is located
          - For Windows users: Change \ -> /
        - CSV_OUTPUT_COMMENTS Should contain filepath to where the CSV with comments file should be saved
          - For Windows users: Change \ -> /
    - Run program




Documentation Used:
https://canvas.instructure.com/doc/api/submission_comments.html
https://canvas.instructure.com/doc/api/submissions.html
https://canvas.instructure.com/doc/api/file.data_service_canvas_submission.html
https://canvas.instructure.com/doc/api/quiz_questions.html
https://canvas.instructure.com/doc/api/index.html
https://learninganalytics.ubc.ca/for-students/canvas-api/
https://www.reddit.com/r/webdev/comments/162pe7n/beware_of_insomniarest_by_kong_and_their_scammy/
    (has good API development platform recommendations, use at your own risk)