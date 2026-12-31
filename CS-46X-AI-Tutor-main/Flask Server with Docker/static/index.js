// Element References
const chatBox = document.getElementById('chat-box');
const userInput = document.getElementById('user-prompt');

//
const CUSTOM_SYSTEM_PROMPT = "You are a helpful introduction to psychology tutor for students. Try to make responses as readable as possible, using bullet points and white space where applicable. "

// User Cache
var messageCache = [];
let lastMessageBox = {
  "object": null,
  "last_message": null
}
var generating_response = false;
var user_uuid = uuid;
var converter = new showdown.Converter();
var currently_generating = false;

// SocketIO
document.addEventListener('DOMContentLoaded', (event) => {
  var socket = io.connect();
  socket.on('connect', function () {
    console.log("UUID: " + user_uuid);
    socket.emit('authenticate', { id: user_uuid }); // Send the UUID to the server
  });

  socket.on('reply', function (data) {
    if (data.newReply) {
      lastMessageBox["last_message"] = data.message;
    } else {
      const existingText = lastMessageBox["last_message"];
      currentText = existingText + data.message;

      lastMessageBox["last_message"] = currentText;
      var htmlContent = converter.makeHtml(currentText);
      lastMessageBox["object"].innerHTML = htmlContent;
    }
  });
});

// Qualtrics redirect
async function redirectToSurvey() {
  setTimeout(() => {
    const timesUpDiv = document.createElement('div');
    timesUpDiv.className = 'message';
    timesUpDiv.textContent = "Sorry, we're out of time! Redirecting you to the post-assessment..."
    chatBox.appendChild(timesUpDiv);

    setTimeout(() => {
      window.location.href = "https://oregonstate.qualtrics.com/jfe/form/SV_2lSEaYu2207Ghim"
    }, 5000);

  }, 2700000);
}

// Function that creates the chat message entity
function createChatMessage(text, sender) {
  const messageBubbleDiv = document.createElement('div');
  if (sender == "user") {
    messageBubbleDiv.className = 'user-message right-tail';
    messageBubbleDiv.textContent = text;
  } else {
    messageBubbleDiv.className = 'ai-message left-tail';
    messageBubbleDiv.innerHTML = text;
  }
  chatBox.appendChild(messageBubbleDiv);
  return messageBubbleDiv;
}

function addTypingAnimation() {
  lastMessageBox["object"] = createChatMessage(
    `<div class="spinner">
    <div class="bounce1"></div>
    <div class="bounce2"></div>
    <div class="bounce3"></div>
  </div>`, 'tutor');
}

async function sendMessage() {
  // Get the user message from the chatbox
  const userMessage = userInput.value.trim();

  // Don't send the message if messagebox is empty
  if (userMessage === '' || currently_generating) return;

  // Generate a message box for the user
  createChatMessage(userMessage, "user");
  userInput.value = '';

  // Store the user message into cache
  messageCache.push(
    { "role": "user", "content": userMessage },
  )

  // If generated, set this flag to true to disable sending additional messages
  currently_generating = true;

  // Get AI Tutor response
  const aiResponseText = await getTextReply(userMessage);
  currently_generating = false;

  // Store the tutor response into cache
  messageCache.push(
    { "role": "assistant", "content": aiResponseText }
  )

  chatBox.scrollTop = chatBox.scrollHeight;
}

// Get a response from the AI Tutor. input_message is the user's message and default prompt are custom instructions that can be loaded in
async function getTextReply(input_message) {
  // Display a typing animation as the response is fetched
  addTypingAnimation();

  // Determine if the vector database should be used
  use_vector_data = "False"
  if (window.location.pathname != "/home") {
    use_vector_data = "True"
  }

  const data_package = {
    uuid: user_uuid,
    query: input_message,
    message_log: messageCache,
    use_vector_database: use_vector_data
  }

  const response = await fetch('/get-chat-reply', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(data_package)
  });
  if (!response.ok) {
    console.error(`Error: ${response.statusText}`);
    return '';
  }
  const data = await response.json();
  console.log(data);

  return data.reply;
}

// Sends the user message in the chatbox when enter is pressed
userInput.addEventListener("keypress", function (event) {
  if (event.key === "Enter") {
    event.preventDefault();
    sendMessage();
  }
});