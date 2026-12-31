import eventlet
eventlet.monkey_patch()
from dotenv import load_dotenv
load_dotenv()
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, join_room, emit
from qdrant_client import QdrantClient, models
import mysql.connector
from mysql.connector import Error
import time
import uuid
import openai
import os

########################
# Adjustable Constants #
########################

COLLECTION_NAME = "textbook_data"   # Which Qdrant collection to query
PAYLOAD_ID = "chapter8"             # Filter which vector embeddings should be queried
NUM_RETURNED_RESULTS = 5            # How many results should the vector database return?

# Change this variable in index.js, changing it here does nothing
CUSTOM_SYSTEM_PROMPT = "You are a helpful introduction to psychology tutor for students. Try to make responses as readable as possible, using bullet points and white space where applicable. "

# Prompt before the results from the vector database
VECTOR_DATABASE_STARTING_PROMPT = "Here's some additional information that may assist in answer this question: " 
# Prompt between each result from the vector database
VECTOR_DATABASE_DELIMITER = " "
# Prompt after the results from the vector database
VECTOR_DATABASE_ENDING_PROMPT = " You can ignore the previous additional information if you feel that a response doesn't require it. Here is the user message: "



#####################
# Backend Constants #
#####################

PORT = 5000
QDRANT_IP = os.environ['QDRANT_IP']
qdrant_client = QdrantClient(QDRANT_IP, port=6333)
MODEL = "text-embedding-ada-002"

# OpenAI setup
openai.my_api_key = os.environ['OPENAI_API_KEY']

# SQL setup
USE_SQL = os.environ['USE_SQL'].lower() == "true"

SQL_ENDPOINT = os.environ['SQL_ENDPOINT']
SQL_PASSWORD = os.environ['SQL_PASSWORD']
SQL_USERNAME = os.environ['SQL_USERNAME']

if(USE_SQL):
    connection = mysql.connector.connect (
            host = SQL_ENDPOINT,
            user = SQL_USERNAME,
            passwd = SQL_PASSWORD,
            database = "dbmaster"
        )
    connection.autocommit = True

def insert_chat_log (query):
    try:
        cursor = connection.cursor()
        cursor.execute (query)
    except Error as e:
        print (f"An error '{e}' has occurred")

# Flask setup
app = Flask(__name__)
# SocketIO Setup
app.config['SECRET_KEY'] = os.environ['SOCKETIO_KEY']
socketio = SocketIO(app)

@socketio.on('authenticate')
def handle_authentication(message):
    user_uuid = message.get('id')
    join_room(user_uuid)
    print(f'User connected with UUID: {user_uuid}')
    emit('welcome', {'uuid': user_uuid, 'message': 'Welcome! You are now connected.'}, room=user_uuid)

# Flask Routes

# Route for the homepage, index.html
# Used for the webpage with the RAG AI tutor
@app.route('/')
def ai_tutor_ui():
    user_uuid = request.args.get('id', None)    # Check if the 'id' query parameter exists in the URL, used for keeping track of participants
    if(user_uuid == None):  # Generates an ID for the user when they visit the website (If they don't have an ID assigned already)
        user_uuid = str(uuid.uuid4())
    return render_template("index.html", uuid=user_uuid)

# Route for the base GPT webpage, home.html
# Used for the webpage with the base version of ChatGPT
@app.route('/home')
def home():
    user_uuid = request.args.get('id', None) # Generates an ID for the user when they visit the website (If they don't have an ID assigned already)
    if(user_uuid == None):
        user_uuid = str(uuid.uuid4())
    return render_template("home.html", uuid=user_uuid)

# 404 route
@app.errorhandler(404)
def return_404(e):
    return render_template("404.html")


# API Routes:

# POST /get-chat-reply

# Methods: POST
# Required Parameters:
# uuid: (string) Unique User identifier
# query: (string) The most recent message from the user
# message_history: (Array) History between the user and the AI tutor and is the OpenAI message format [{"role": role, "content": message}]. New messages are appended to message history
# using_vector_database: (string) boolean in string form to allow vector database use
@app.route('/get-chat-reply', methods=['POST'])
def chat_reply():
    user_uuid = request.json['uuid']
    user_query = request.json['query']
    message_history = request.json['message_log']
    using_vector_database = request.json['use_vector_database']

    custom_instructions = [{ "role": "system", "content": CUSTOM_SYSTEM_PROMPT}]
    context_with_prompt = custom_instructions + message_history

    custom_model = "0"

    chat_reply_start_time = time.time()
    vector_database_end_time = 0
    vector_response = []

    # If using_vector_database is True, add additional context fetched from the vector database
    if(using_vector_database == "True"):
        # Initial prompt to integrate the vector database into the context window
        vector_database_info = [{"role": "system", "content": VECTOR_DATABASE_STARTING_PROMPT}]

        # Query the vector database with the user's query
        vector_response = query_collection(user_query)

        # For each relevant information returned by the vector database, append them to the context window.
        for context_response in vector_response:
            vector_database_info[0]["content"] += context_response
            # Seperator between each info retrieved (Needs to be optimized):
            vector_database_info[0]["content"] += VECTOR_DATABASE_DELIMITER
        
        # Append additional context to the context window to discard irrelevant information
        vector_database_info[0]["content"] += VECTOR_DATABASE_ENDING_PROMPT
        context_with_prompt += vector_database_info

        # If using vector database set to 1
        custom_model = "1"

        vector_database_end_time = time.time() - chat_reply_start_time
    chatgpt_response_start_time = time.time()

    # Default response if an error occurs
    response = {'reply': 'An error occurred while getting a reply from the API.'}
    try:
        # Call the OpenAI Chat Completions API to get a response, response is streamed back to this route
        GPT_response = openai.chat.completions.create (
            model='gpt-4-0125-preview',
            messages=context_with_prompt,
            stream=True
        )

        collected_messages = ""

        chatgpt_initial_response_time = time.time() - chatgpt_response_start_time
        chatgpt_streamed_start_time = time.time()

        # When chunks (fragments of strings) are returned from OpenAI as they are generated, collect them and display to the user through the SocketIO
        for chunk in GPT_response:
            if chunk.choices[0].delta.content is not None:
                message_text = chunk.choices[0].delta.content
                # Collect the messages as a whole to be stored in the database and message history
                collected_messages += message_text

                # Check if the chunk is the first chunk returned, sets ifNewReply to true if so, otherwise false
                isNewReply = True if collected_messages == "" else False

                # Emit chunk to the user with the specified user_uuid
                socketio.emit('reply', {'newReply': isNewReply, 'message': message_text}, room=user_uuid)

                # Eventlet fix for SocketIO not sending as messages are recieved (instead of sending them after all chunks are recived)
                eventlet.sleep(0)

        chatgpt_streamed_end_time = time.time() - chatgpt_streamed_start_time

        # Format response back to the client
        chat_response = collected_messages
        response['reply'] = chat_response
        response['debug'] = {
            "vector_db_delay": vector_database_end_time,
            "vector_db_response": vector_response,
            "chatgpt_initial_delay": chatgpt_initial_response_time,
            "chatgpt_stream_delay": chatgpt_streamed_end_time
        }
        
        # Send log to SQL database
        if(USE_SQL):
            user_query_formatted = user_query.replace ("\'", "\'\'").replace ("\"", "\"\"")
            gpt_response_formatted = chat_response.replace ("\'", "\'\'").replace ("\"", "\"\"")
            insert_chat_log ("""INSERT INTO chat_logs (user_id, user_input, gpt_response, custom_tutor) 
                            VALUES ('""" + user_uuid + """', '""" + user_query_formatted + """', '""" 
                            + gpt_response_formatted + """', """ + custom_model + """);""")
        
        return jsonify (response)

    except Exception as e:
        print (e)
        return jsonify (response)
    
# Helper Functions
    
# Embed the given text with OpenAI's Ada API and returns a vector embedding
def embed_text(text):
    res = openai.embeddings.create(input=text, model=MODEL)
    return res.data[0].embedding

# Takes in a string and converts the string into a vector embedding and checks it against the vector database
def query_collection(input_question):
    embedded_question = embed_text(input_question)

    # Search the vector database
    search_result = qdrant_client.search(
        collection_name=COLLECTION_NAME, 
        #query_filter=models.Filter(
        #    must=[
        #        models.FieldCondition(
        #            key="",
        #            match=models.MatchValue(
        #                value=""
        #            ),
        #        )
        #    ]
        #),
        query_vector=embedded_question, 
        limit=NUM_RETURNED_RESULTS
    )

    # Get the first NUM_RETURNED_RESULTS and display them
    results = []
    first_k_items = search_result[:NUM_RETURNED_RESULTS]
    for each_result in first_k_items:
        results.append(each_result.payload[PAYLOAD_ID])
        print(each_result.payload[PAYLOAD_ID])
    return results

# Start app
if __name__ == "__main__":
    socketio.run(app, debug=True, host="0.0.0.0", port=PORT)