import string
import os
import json
import nltk

'''
This script is used to chunk a chapter into smaller pieces for RAG (Retrieval Augmented Generation) model training.
It takes a chapter of data (saved into a csv) and splits it into 4 sentence long chunks. The format is as follows:
 - Two sentences before the target sentence, the target sentence, and one sentence after the target sentence.
This is to ensure that the language model has enough context to answer any prompted questions. 
'''
# Define the input filename, ie, the chapter that you want to split into chunks
# The script assumes that the file is in the same directory as the script and is a text file (.txt extension)
file_name = "chapter3"

nltk.download('punkt')  # Ensure the punkt tokenizer is downloaded, used to tokenize sentences
from nltk.tokenize import sent_tokenize

# Reads a file given a path
def read_file(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        return f.read()

# Replaces next line escape characters with spaces
def clean_newlines(input_string):
    return input_string.replace('\n', ' ')

# Splits the text into sentences and groups them with context
def split_text_with_context(text):
    sentences = sent_tokenize(text)
    chunks_with_context = []
    for i, sentence in enumerate(sentences):
        # Gather two preceding sentences if available
        preceding = sentences[max(0, i-2):i]
        # Gather one following sentence if available
        following = sentences[i+1:i+2]
        # Combine the sentences to form the chunk
        chunk = " ".join(preceding + [sentence] + following)
        chunks_with_context.append(chunk)
    return chunks_with_context

# Save the chunks to a JSON file
def save_chunks_as_json(name, chunks):
    file_path = file_name + ".json"
    data = {}
    if os.path.exists(file_path):
        with open(file_path, 'r') as file:
            data = json.load(file)
    if name in data:
        data[name].extend(chunks)  # Append new chunks to existing ones
    else:
        data[name] = chunks  # Create new entry if not exists

    # Write the updated data to the JSON file
    with open(file_path, 'w') as file:
        json.dump(data, file, indent=4)

    print(f"File saved as {file_path}")

def process_file_to_chunks(filename):
    input_string = read_file(filename)
    cleaned_string = clean_newlines(input_string)

    # Split the cleaned string into sentences with context
    sentences_with_context = split_text_with_context(cleaned_string)
    
    # The JSON file will be a file with whatever the first 
    save_chunks_as_json(file_name, sentences_with_context)

#  Change the input file to the desired text file. 
txt_file = file_name + ".txt"
process_file_to_chunks(txt_file)
