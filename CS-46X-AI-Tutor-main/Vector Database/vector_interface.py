from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams
from qdrant_client.http.models import PointStruct
import json
import os
import argparse
from tqdm.auto import tqdm  # this is our progress bar
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()

'''
USAGE:
ADDING CHUNKS TO VECTOR DATABASE
1. Create chunks with text_processing.py
2. insert those chunks into the collection with vector_interface.py using the following command:
python vector_interface.py insert textbook_data chapter8

If you would like to re-upload a chapter, maybe you changed chunking you can delete the collection and re-insert the chunks:
python vector_interface.py delete textbook_data
python vector_interface.py insert textbook_data chapter8
NOTE: This will delete all data in the collection and re-insert the chunks, so if you also have chapter3, 4, 5, etc. you will need to re-insert those as well.
'''

client = QdrantClient("localhost", port=6333)

MODEL = "text-embedding-ada-002"
COLLECTION_NAME = "textbook_data"

openai_client = OpenAI(
    api_key=os.environ['OPENAI_API_KEY']
)

def create_collection(collection_name, size):
    print(f"Creating collection: {collection_name} with size {size}")

def insert_chunks_to_collection(collection_name, chapter):
    print(f"Inserting {chapter} into collection: {collection_name}")

def delete_collection(collection_name):
    print(f"Deleting collection: {collection_name}")

def query_collection(query):
    print(f"Querying collection for: {query}")

# Argument Parser for Command Line Interface
parser = argparse.ArgumentParser(description='Interact with the collection system.')
subparsers = parser.add_subparsers(dest='command')

# Create subcommand for create_collection
create_parser = subparsers.add_parser('create', help='Create a new collection.')
create_parser.add_argument('collection_name', type=str, help='Name of the collection.')
create_parser.add_argument('size', type=int, help='Size of the collection.')

# Create subcommand for insert_chunks_to_collection
insert_parser = subparsers.add_parser('insert', help='Insert chunks to a collection.')
insert_parser.add_argument('collection_name', type=str, help='Name of the collection.')
insert_parser.add_argument('chapter', type=str, help='Chapter to insert.')

# Create subcommand for delete_collection
delete_parser = subparsers.add_parser('delete', help='Delete a collection.')
delete_parser.add_argument('collection_name', type=str, help='Name of the collection.')

# Create subcommand for query_collection
query_parser = subparsers.add_parser('query', help='Query the collection.')
query_parser.add_argument('query', type=str, help='Query to run.')

# Parse the arguments
args = parser.parse_args()
print(args)

# Helper Functions

def read_list_from_json(key): # Reads a specific key's list of strings from data.json and returns them
    try:
        filename = args.chapter + ".json"
        print(filename)
        with open(filename, 'r') as file:
            data = json.load(file)
            return data.get(key)
    except FileNotFoundError:
        print(f"The file {filename} was not found.")
    except json.JSONDecodeError:
        print(f"Error decoding JSON from {filename}.")
    except Exception as e:
        print(f"An error occurred: {e}")
    return None

# Qdrant Setup

# Create a collection in Qdrant with specified name and vector configuration.
def create_collection(input_collection_name, collection_size):
    operation = client.create_collection(
        collection_name=input_collection_name,
        vectors_config=VectorParams(size=collection_size, distance=Distance.DOT),
    )
    print(operation)
    return

def delete_collection(input_collection_name):
    operation = client.delete_collection(collection_name=input_collection_name)
    print(operation)

def insert_chunks_to_collection(input_collection_name, json_key, batch_size=32):
    chunks = read_list_from_json(json_key)
    if chunks is None:
        print("No chunks to insert. Please check the JSON file and the key provided.")
        return
    for i in tqdm(range(0, len(chunks), batch_size)):
        # Set end position of batch
        i_end = min(i + batch_size, len(chunks))
        # Get batch of lines and IDs
        lines_batch = chunks[i:i_end]
        ids_batch = [n for n in range(i, i_end)]
        # Create embeddings
        res = openai_client.embeddings.create(input=lines_batch, model=MODEL)
        embeds = [record.embedding for record in res.data]
        # Prepare metadata
        meta = [{json_key: line} for line in lines_batch]
        # Prepare points for upsert to Qdrant
        points_to_upsert = [
            PointStruct(id=id, vector=embed, payload=metadata)
            for id, embed, metadata in zip(ids_batch, embeds, meta)
        ]
        operation_info = client.upsert(
            collection_name=input_collection_name,
            wait=True,
            points=points_to_upsert
        )
        print(operation_info)
    return

# Embed the given text with OpenAI's Ada API
def embed_text(text):
    res = openai_client.embeddings.create(input=text, model=MODEL)
    return res.data[0].embedding

# Test the embedding function, ie if i embedded chapter8, I could query that specific
# chapter for a question using this function.
def query_collection(input_question):
    embedded_question = embed_text(input_question)
    search_result = client.search(
        collection_name=COLLECTION_NAME, query_vector=embedded_question, limit=5
    )

    print(search_result[0].payload["chapter8"])
    return

# This makes sure that the collection exists or creates it if it does not
def ensure_and_create_collection(input_collection_name, collection_size):
    # Check existing collections
    existing_collections = client.get_collections()
    collection_names = [collection.name for collection in existing_collections.collections]
    if input_collection_name in collection_names:
        print(f"Collection '{input_collection_name}' already exists.")
    else:
        create_collection(input_collection_name, collection_size)

    return

if args.command == 'create':
    ensure_and_create_collection(args.collection_name, 1536)
elif args.command == 'insert':
    ensure_and_create_collection(args.collection_name, 1536)
    insert_chunks_to_collection(args.collection_name, args.chapter)
elif args.command == 'delete':
    delete_collection(args.collection_name)
elif args.command == 'query':
    query_collection(args.query)
else:
    parser.print_help()