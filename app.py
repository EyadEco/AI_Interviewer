import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
from groq import Groq
import os
from streamlit_js_eval import streamlit_js_eval

# Load environment variables from the .env file
load_dotenv()

# Get the Groq API key from the environment variables
st.session_state.api_key = os.getenv("GROQ_API_KEY")

# Setting up the Streamlit page configuration
st.set_page_config(
    page_title="StreamlitChatMessageHistory",
    page_icon="💬"
)

# Display the title of the application
st.title("Chatbot")


# -----------------------------
# Initialize session state
# -----------------------------

# Check whether the initial setup has been completed
if "setup_complete" not in st.session_state:
    st.session_state.setup_complete = False

# Check whether feedback has been shown
if "feedback_shown" not in st.session_state:
    st.session_state.feedback_shown = False

# Check whether the interview has finished
if "chat_complete" not in st.session_state:
    st.session_state.chat_complete = False

# Store all the conversation messages
if "messages" not in st.session_state:
    st.session_state.messages = []

# Count how many messages/questions the user has sent
if "user_message_count" not in st.session_state:
    st.session_state.user_message_count = 0


# -----------------------------
# Callback functions
# -----------------------------

# Function called when the user starts the interview
def complete_setup():
    st.session_state.setup_complete = True


# Function called when the user requests feedback
def show_feedback():
    st.session_state.feedback_shown = True


# -----------------------------
# Interview setup
# -----------------------------

# Show the setup page until the user starts the interview
if not st.session_state.setup_complete:

    st.subheader("personal info")

    # Initialize the user's name
    if "name" not in st.session_state:
        st.session_state.name = ""

    # Initialize the user's experience
    if "experience" not in st.session_state:
        st.session_state.experience = ""

    # Initialize the user's skills
    if "skills" not in st.session_state:
        st.session_state["skills"] = ""

    # Text input for the user's name
    st.session_state.name = st.text_input(
        label="name",
        value=st.session_state.name,
        max_chars=40,
        placeholder="enter your name"
    )

    # Text input for the user's experience
    st.session_state.experience = st.text_input(
        label="experience",
        value=st.session_state.experience,
        max_chars=200,
        placeholder="Describe your experience"
    )

    # Text input for the user's skills
    st.session_state.skills = st.text_input(
        label="skills",
        value=st.session_state.skills,
        max_chars=200,
        placeholder="List your skills"
    )

    # Set the default interview level
    if "level" not in st.session_state:
        st.session_state["level"] = "Junior"

    # Set the default job position
    if "position" not in st.session_state:
        st.session_state["position"] = "Data Scientist"

    # Set the default company
    if "company" not in st.session_state:
        st.session_state["company"] = "Amazon"

    # Create two columns for the level and position inputs
    col_1, col_2 = st.columns(2)

    # First column: choose interview level
    with col_1:
        st.session_state["level"] = st.radio(
            "choose level",
            options=["Junior", "Mid-level", "Senior"],
            index=[
                "Junior",
                "Mid-level",
                "Senior"
            ].index(st.session_state["level"])
        )

    # Second column: choose job position
    with col_2:
        st.session_state["position"] = st.selectbox(
            "Choose a position",
            (
                "Data Scientist",
                "Data Engineer",
                "ML Engineer",
                "BI Analyst",
                "Financial Analyst"
            ),
            index=(
                "Data Scientist",
                "Data Engineer",
                "ML Engineer",
                "BI Analyst",
                "Financial Analyst"
            ).index(st.session_state["position"])
        )

    # Select the company for the interview
    st.session_state["company"] = st.selectbox(
        "Select a Company",
        (
            "Amazon",
            "Meta",
            "Udemy",
            "Nestle",
            "LinkedIn",
            "Spotify"
        ),
        index=(
            "Amazon",
            "Meta",
            "Udemy",
            "Nestle",
            "LinkedIn",
            "Spotify"
        ).index(st.session_state["company"])
    )

    # Button that starts the interview
    st.button("start interview", on_click=complete_setup)


# -----------------------------
# Interview chatbot
# -----------------------------

# Show the chatbot only after setup is complete
# and before feedback/interview completion
if (
    st.session_state.setup_complete
    and not st.session_state.feedback_shown
    and not st.session_state.chat_complete
):

    # Display instructions to the user
    st.info(
        """
        Start by introducing yourself
        """,
        icon="👋",
    )

    # Create the Groq client using the API key
    client = Groq(api_key=st.session_state.api_key)

    # Set the default AI model
    if "model" not in st.session_state:
        st.session_state["model"] = "llama-3.3-70b-versatile"

    # Create the initial system message
    # This tells the AI how to behave as an interviewer
    if not st.session_state.messages:
        st.session_state.messages = [{
            "role": "system",
            "content": (
                f"You are an HR executive that interviews an interviewee "
                f"called {st.session_state['name']} "
                f"with experience {st.session_state['experience']} "
                f"and skills {st.session_state['skills']}. "
                f"You should interview him for the position "
                f"{st.session_state['level']} "
                f"{st.session_state['position']} "
                f"at the company {st.session_state['company']}"
            )
        }]

    # Display all previous messages except the system message
    for message in st.session_state.messages:
        if message["role"] != "system":
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    # Allow the user to answer until 6 messages have been sent
    if st.session_state.user_message_count < 6:

        # Display the chat input box
        if prompt := st.chat_input("Your response", max_chars=1000):

            # Save the user's message to session state
            st.session_state.messages.append(
                {"role": "user", "content": prompt}
            )

            # Display the user's message immediately
            with st.chat_message("user"):
                st.markdown(prompt)

            # Generate an AI response for the first 5 user messages
            if st.session_state.user_message_count < 5:

                # Display the AI response inside an assistant chat bubble
                with st.chat_message("assistant"):

                    # Send the conversation history to Groq
                    # stream=True means the response arrives in chunks
                    stream = client.chat.completions.create(
                        model=st.session_state["model"],
                        messages=[
                            {
                                "role": m["role"],
                                "content": m["content"]
                            }
                            for m in st.session_state.messages
                        ],
                        stream=True,
                    )

                    # Generator function that extracts text
                    # from each streamed Groq response chunk
                    def generate_response():
                        for chunk in stream:

                            # Make sure the chunk contains text
                            if chunk.choices[0].delta.content:

                                # Yield one piece of text at a time
                                yield chunk.choices[0].delta.content

                    # Stream the response to the Streamlit interface
                    # and store the complete response in 'response'
                    response = st.write_stream(generate_response())

                # Save the AI response to the conversation history
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": response
                    }
                )

            # Increase the number of user messages
            st.session_state.user_message_count += 1

    # Once the user has sent 6 messages, mark the interview as complete
    if st.session_state.user_message_count >= 6:
        st.session_state.chat_complete = True


# -----------------------------
# Feedback
# -----------------------------

# Show the feedback button once the interview is complete
if (
    st.session_state.chat_complete
    and not st.session_state.feedback_shown
):
    st.button("Get Feedback", on_click=show_feedback)


# Show the feedback section after the user requests feedback
if st.session_state.feedback_shown:

    st.subheader("Feedback")

    # Create another Groq client for generating feedback
    feedback_client = Groq(
        api_key=st.session_state.api_key
    )

    # Convert the conversation history into a single string
    conversation_history = "\n".join(
        [
            f"{msg['role']}: {msg['content']}"
            for msg in st.session_state.messages
        ]
    )

    # Ask Groq to evaluate the interview
    feedback_completion = feedback_client.chat.completions.create(
        model=st.session_state.model,
        messages=[
            {
                "role": "system",
                "content": """
                You are a helpful tool that provides feedback
                on an interviewee performance.

                Before the Feedback give a score of 1 to 10.

                Follow this format:

                Overal Score: //Your score
                
                Feedback: //Here you put your feedback

                Give only the feedback.
                Do not ask any additional questins.
                """
            },
            {
                "role": "user",
                "content": (
                    "This is the interview you need to evaluate. "
                    "Keep in mind that you are only a tool. "
                    "And you shouldn't engage in any conversation: "
                    f"{conversation_history}"
                )
            }
        ]
    )

    # Display the generated feedback
    st.write(
        feedback_completion.choices[0].message.content
    )


# -----------------------------
# Restart interview
# -----------------------------

    # Reload the page when the user clicks Restart Interview
    if st.button("Restart Interview", type="primary"):

        # Execute JavaScript to reload the browser page
        streamlit_js_eval(
            js_expressions="parent.window.location.reload()"
        )
