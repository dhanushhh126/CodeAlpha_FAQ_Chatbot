
// Get HTML elements
const chatBox = document.getElementById("chat-box");
const userInput = document.getElementById("user-input");
const sendButton = document.getElementById("send-btn");


// Function to display messages
function displayMessage(message, className) {

    const messageDiv = document.createElement("div");

    messageDiv.className = className;

    messageDiv.textContent = message;

    chatBox.appendChild(messageDiv);

    // Automatically scroll to latest message
    chatBox.scrollTop = chatBox.scrollHeight;
}


// Function to send user message
async function sendMessage() {

    const message = userInput.value.trim();

    // Check empty input
    if (message === "") {
        return;
    }

    // Display user message
    displayMessage(message, "user-message");

    // Clear input box
    userInput.value = "";

    try {

        // Send question to Flask backend
        const response = await fetch("/get_response", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })

        });

        // Get chatbot response
        const data = await response.json();

        // Display bot answer
        displayMessage(data.answer, "bot-message");

    }

    catch (error) {

        displayMessage(
            "Sorry, something went wrong. Please try again.",
            "bot-message"
        );

        console.error("Error:", error);
    }
}


// Send message when Enter is pressed
userInput.addEventListener("keydown", function(event) {

    if (event.key === "Enter") {
        sendMessage();
    }

});
