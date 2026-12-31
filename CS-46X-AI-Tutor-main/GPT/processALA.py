"""
This script will copy the contents of every pdf and docx file from a folder into a csv file in a two column, filename, text format. 
In order to run this, you will need to download some libararies
pip install pdf2docx python-docx fitz
"""
import os
import sys
import csv
import glob
# import pdfplumber 
import fitz

# For converting the pdfs to docx for more accurate copy/paste
# I tried a few pdf converters, but some characters were getting distorted.
# Code for this was found here: https://stackoverflow.com/a/66108935
# Thank you simon :)
from pdf2docx import Converter
import os

from docx import Document

# ALA assignments are submitted in both pdf and docx format so we need to extract text from both
# Extract the pdf text
def extract_text_from_pdf(pdf_file):
    text = ''
    try:
        doc = fitz.open(pdf_file)
        for page_num in range(len(doc)):
            page = doc[page_num]
            text += page.get_text()
    except Exception as e:
        print(f"Error extracting text from {pdf_file}: {str(e)}")
    return text

# Extract the doc text
def extract_text_from_docx(docx_file):
    text = ''
    try:
        doc = Document(docx_file)
        for paragraph in doc.paragraphs:
            text += paragraph.text + '\n'
    except Exception as e:
        print(f"Error extracting text from {docx_file}: {str(e)}")
    return text

# create list of names
# this is to avoid having personal information in the text
def create_names_list (names): 

    # make list of names to remove
    names_list = []
    for row in names:
        # removes first two rows
        if (row[0].find(",") != -1):
            name_split = row[0].split(",")
            names_list += [name_split[0]]
            names_list += [name_split[1][1:]]
    
    # last entry is test student
    names_list.remove ("Test")
    names_list.remove ("Student")
    return names_list

# remove names from text
def remove_name (text, names):
    for name in names:
        if name in text:
            text = text.replace(name, "")
    return text

# Convert the column name (ie: "W" or "AD" to the associated index value)
# ie: 'AD' = 29
# This is used to determine which grade to pull from the grades csv file (obtained from canvas)
def excel_column_to_index(column):
    index = 0
    for char in column:
        index = index * 26 + (ord(char.upper()) - ord('A') + 1)
    return index - 1  # Adjust to make it zero-indexed

def main(folder_name, grades_file, assignment_index):
    saved_name = folder_name.split('/')[0] # This will save the name of the assignment
    # the output filename, feel free to change this to whatever you want
    csv_file_name = f"PROCESSED_" + saved_name + ".csv"
    
    # Open the CSV file for writing and the grades file for obtaining the grades.
    with open(csv_file_name, 'w', newline='', encoding='utf-8') as csv_file, open(grades_file, 'r', newline='') as grades:
        csv_writer = csv.writer(csv_file)
        csv_writer.writerow(["FILENAME", "CANVASID", "PROMPT", "SUBMISSION", 'GRADE'])  # Add a header row to the CSV

        reader = csv.reader(grades)  # reading the grades file 
        header = next(reader)  # skip column headers

        # Make list of names to remove
        names_list = create_names_list (reader)
        grades.seek(0) # We must reset the reader to the beginning
        # assignment_index = ord('W') - ord('A')

        # Process each document in the folder
        for file in glob.glob(os.path.join(folder_name, '*.*')):
            base_name, ext = os.path.splitext(file)

            # get the assignment id to match with the grade
            # stud_id = file.split("_")[3]
            stud_id = file.split('/')[-1].split("_")
            # Make sure the student id is not saved as LATE, filter this
            # Format of files:
            # Late: name_LATE_1234567_99999999_Week X ALA.pdf.docx
            # On time: name_1234567_99999999_Week X ALA.pdf.docx
            if stud_id[1] != 'LATE':
                stud_id = stud_id[1]
            else:
                stud_id = stud_id[2]

            # Reset the reader to the beginning for each document
            grades.seek(0)
            next(reader)  # skip column headers

            # get the student's grade from the grade_file, assignment will be specified with col_num
            grade = 0
            for row in reader:
                if row[1].strip() == stud_id:  # strip to remove leading/trailing whitespaces
                    # save the grade
                    grade = row[assignment_index]

            if ext.lower() == '.pdf':  # We converted to only dealing with doc files now, uncomment for pdfs
                text = extract_text_from_pdf(file)
                text = remove_name(text, names_list)
            elif ext.lower() == '.docx':
                text = extract_text_from_docx(file)
                text = remove_name (text, names_list)
            else:
                print(f"Unsupported file format: {ext}")
                continue
            
            # Write the extracted text along with the file name to the CSV
            csv_writer.writerow([os.path.basename(file), stud_id, "", text, grade])
            print(f"Extracted text from {file} and saved to {csv_file_name}")


if __name__ == '__main__':
    if len(sys.argv) != 4:
        print("Usage: python script.py folder_name grade_file.csv assignment_column_letter")
        sys.exit(1)
    print(sys.argv[1])
    folder_name = sys.argv[1]
    grades_file = sys.argv[2]
    assignment_column_index = excel_column_to_index(sys.argv[3]) # convert column letter to column index
    if os.path.exists(folder_name):
        # File exists, first convert all pdfs to docx, if it's not a pdf, ignore
        # for file in os.listdir(folder_name):
        #     if (file[-4:] == '.pdf' and not os.path.exists(folder_name + "\\" + file + ".docx")):  # Checks extension of the file, ie: last 4 characters
        #         cv = Converter(folder_name+'/'+file)
        #         cv.convert(folder_name+'/'+file+'.docx', start=0, end=None)
        #         cv.close()
        # File exists, first convert all pdfs to docx, if it's not a pdf, ignore
        # for file in os.listdir(folder_name):
        #     if file.endswith('.pdf') and not os.path.exists(os.path.join(folder_name, file + '.docx')):
        #         pdf_path = os.path.join(folder_name, file)
        #         docx_path = os.path.join(folder_name, file + '.docx')
        #         print(pdf_path)
        #         cv = Converter(pdf_path)
        #         cv.convert(docx_path, start=0, end=None)
        #         cv.close()

        #         # Remove the PDF file after conversion
        #         os.remove(pdf_path)

        # Now that its in docx format, read into a csv.
        main(folder_name, grades_file, assignment_column_index)
    else:
        print(f"Folder '{folder_name}' not found.")
