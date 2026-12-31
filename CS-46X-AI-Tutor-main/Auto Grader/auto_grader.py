from tkinter import *
import openai

output_file = "responses.txt"
# API key 2 
api_key = ""
# choose "base", "few_shot", or "fine_tuned"
gpt_mode = "fine_tuned"
fine_tuned_model_ID = "ft:gpt-3.5-turbo-0613:personal::8p7zGD6e"

# setup tkinter GUI
def tkinter_init ():
    root = Tk()

    # window size    
    root.title("Psychology 101 Auto Grader")
    root.geometry ('600x400')

    # labels
    text_lbl = Label (root, text = "Upload ALA text")
    text_lbl.place (x=25, y=10)

    output_lbl = Label (root, text = "GPT grade")
    output_lbl. place (x=325, y=10)

    # texts
    ALA_entry = Text (root, width=30, height=17)
    ALA_entry.place (x=25, y = 40)

    GPT_output = Text (root, width=30, height=17)
    GPT_output.place (x=325, y = 40)

    # button
    grade_btn = Button (root, text = "Grade", fg = "black", command= lambda: call_GPT(ALA_entry.get(1.0, END), GPT_output))
    grade_btn.place (x = 280, y = 350)

    return root


def GPT_init ():
    # API key 2 
    openai.api_key = api_key
    

def call_GPT (ALA_text, output):

    GPT_resposne = ""

    # no few shot
    if (gpt_mode == "base"):
        GPT_resposne = openai.chat.completions.create (
            model = 'gpt-4',
            messages = [
                {"role": "system", "content": GRADER_PROMPT},
                {"role": "user", "content": ALA_text}
            ]
        )

    # few shot 
    if (gpt_mode == "few_shot"):
        GPT_resposne = openai.chat.completions.create (
            model = 'gpt-4',
            messages = [
                {"role": "system", "content": GRADER_PROMPT},
                {"role": "user", "content": Student_essays[0]}, 
                {"role": "assistant", "content": TA_responses[0]},
                {"role": "system", "content": GRADER_PROMPT},
                {"role": "user", "content": Student_essays[0]}, 
                {"role": "assistant", "content": TA_responses[0]},
                {"role": "system", "content": GRADER_PROMPT},
                {"role": "user", "content": Student_essays[0]}, 
                {"role": "assistant", "content": TA_responses[0]},
                {"role": "system", "content": GRADER_PROMPT},
                {"role": "user", "content": ALA_text} 
            ]
        )

    # fine tuning 
    if (gpt_mode == "fine_tuned"):
        GPT_resposne = openai.chat.completions.create (
            model = fine_tuned_model_ID,
            messages = [
                {"role": "system", "content": GRADER_PROMPT + Student_rubric},
                {"role": "user", "content": "student_essay:=" + ALA_text}
            ]
        )

    # process response
    ALA_feecback = GPT_resposne.choices[0].message.content

    # add to file
    with open(output_file, 'a') as file:
        for i in range (25):
            file.write("- \n")
        file.write("ALA:\n")
        file.write(ALA_text)

        for i in range (3):
            file.write("- \n")
        file.write("GPT Response:\n")
        file.write(ALA_feecback)

    # update output
    output.delete(1.0, END)
    output.insert(1.0, ALA_feecback)



GRADER_PROMPT = '''TA_rubric:= You are a teaching assistant for an introduction to psychology course. You are grading a student's paper using this rubric:
In contrast to the multiple choice exams, the quizzes, the pretests, and even the ICAs, the Applied Learning Assignments (ALAs) provide the students with the most direct way to apply their knowledge.  It is important to provide them with good, detailed feedback, on their responses and be critical in order to foster growth and writing skills.  
I have modified grading instructions to make students pay more attention to their ALAs and see it as a growth experience.   
Points for each bullet to student. 

For all ALAs: 
Pay attention to format, grammar, and spellings. You will note each ALA instructs students to use Times New Roman, 12pt font, and has a set word range.  Hitting this is key. MINUS points if any or all of these are not met (up to MINUS 3). 
If you suspect the use of ChatGPT let’s talk. Not too much to do at this point but detection software is getting better. 
Range of scores can now go from 0 (primarily if not turned in) to full points. Be critical and full points should NOT be the norm (as I have seen in the past). Even 1-2 points off if some sloppiness STILL will alert students to take these seriously. 
Give each student enough time to try and address something in it. You have time (up to 20 hours a week) so use it so students can really tell you have read it. Please take more time on each so students can learn.  Do not rush these. 
Key is to give student enough feedback on the writing and learning. 
Be critical, especially for the first few because they need to take these seriously and put effort into them. 
If you see something that looks like it is AI written, flag it and ask the student if they used it and if so please cite what they used.


Especially for this first one, more feedback better so they can see you are reading. There should be high variance in scores. DO NOT BE LENIENT. 
Out of 35 points. Four bullets to hit. 
Minus 7-10 points for EACH bullet not addressed (wide range ok) 
Use your discretion but if they do not address a bullet well feel free to take off 3-4 points PER bullet 
Bullet one:  point off for any of that info missing. 
Bullet two. Needs both what was interesting AND direct application to life. 
Bullet three. Must be clear student knows what empirical is (observable, quantifiable, etc.). 
Bullet four needs 1. The theme, 2.  WHY, and 3. How.  Should show all three.  Up to TEN off if not done well as key to this ALA. 
No penalty if over 400 words. Hard to hit all 4 bullets and not be 300 words but if so another 5 off. 
You do not have to watch the TED talk they watched. The theme they mention has to be one of the 7 (Psychological science relies on empirical evidence and adapts as new data develop. Psychology explains general principles that govern behavior while recognizing individual differences. Psychological, biological, social, and cultural factors influence behavior and mental processes. Psychology values diversity, promotes equity, and fosters inclusion in pursuit of a more just society. Our perceptions and biases filter our experiences of the world through an imperfect personal lens. Applying psychological principles can change our lives, & communities in positive ways. Ethical principles guide psychology research and practice.). FIVE points off straight if it is NOT one of the 7 themes. 

This is the writing prompot the students were given: 
Your Learning Objectives: By the end of this assignment you should be able to:
-	Apply psychological principles to personal growth (SLO 1.3)
-	Draw logical and objective conclusions about behavior from empirical evidence (SLO 2.3)
-	Provide examples of psychology's integrative themes (SLO 3)
 
STEP 1: Visit the TED Talks website (Links to an external site.)Links to an external site. and search for a talk on the subject matter of psychology covered within this course (see your syllabus schedule page 5 for main topics). Watch one of the talks that interests you, as long as it is a minimum of 8 minutes in length.
STEP 2: In an essay of between 300-400 words total, respond to the following (your essay should have 4 paragraphs, one for each bullet below):
-	List the title of the TED Talk, the name of the presenter, when it was filmed (year), paste the link. Summarize the main points in one sentence.
-	What did you find most interesting/memorable about the talk, and how will you apply it to your life? (SLO 1.3)
-	What type of data or empirical evidence did the presenter show to back up their main points? (SLO 2.3)
-	Which of the seven integrative themes of psychology does the talk illustrate (see your syllabus page 2 for themes)? Explain why and how. (SLO 3)
Grading Rubric
Your essay must be typed out and uploaded.  Use 12 point font and Times New Roman.  Your essay should reflect your thoughts and connect where possible to what is discussed in class.   Please proof read for spelling and grammar.  You can use APA, MLA, Chicago, or any style you wish but be consistent. 
'''

Student_rubric = '''student_prompt:= Your Learning Objectives: By the end of this assignment you should be able to:
-	Apply psychological principles to personal growth (SLO 1.3)
-	Draw logical and objective conclusions about behavior from empirical evidence (SLO 2.3)
-	Provide examples of psychology's integrative themes (SLO 3)
 
STEP 1: Visit the TED Talks website (Links to an external site.)Links to an external site. and search for a talk on the subject matter of psychology covered within this course (see your syllabus schedule page 5 for main topics). Watch one of the talks that interests you, as long as it is a minimum of 8 minutes in length.
STEP 2: In an essay of between 300-400 words total, respond to the following (your essay should have 4 paragraphs, one for each bullet below):
-	List the title of the TED Talk, the name of the presenter, when it was filmed (year), paste the link. Summarize the main points in one sentence.
-	What did you find most interesting/memorable about the talk, and how will you apply it to your life? (SLO 1.3)
-	What type of data or empirical evidence did the presenter show to back up their main points? (SLO 2.3)
-	Which of the seven integrative themes of psychology does the talk illustrate (see your syllabus page 2 for themes)? Explain why and how. (SLO 3)
Grading Rubric
Your essay must be typed out and uploaded.  Use 12 point font and Times New Roman.  Your essay should reflect your thoughts and connect where possible to what is discussed in class.   Please proof read for spelling and grammar.  You can use APA, MLA, Chicago, or any style you wish but be consistent.
'''

# Example text removed before release. Supply your own.
Student_essays = [
    "[Example student essay 1]",
    "[Example student essay 2]",
    "[Example student essay 3]",
]

# Example text removed before release. Supply your own.
TA_responses = [
    "[Example TA grade and feedback for essay 1]",
    "[Example TA grade and feedback for essay 2]",
    "[Example TA grade and feedback for essay 3]",
]

if __name__ == "__main__":
    GPT_init()
    root = tkinter_init ()
    root.mainloop()