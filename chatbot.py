
import tkinter as tk
from tkinter import scrolledtext
import threading
import os
import webbrowser
import queue

from urllib.parse import quote_plus, urlparse
from groq import Groq


# ==================================================
# 1. GROQ CONFIGURATION
# ==================================================

API_KEY = os.environ.get("GROQ_API_KEY")

MODEL = "openai/gpt-oss-20b"

client = None

if API_KEY:
    client = Groq(
        api_key=API_KEY,
        timeout=45.0,
        max_retries=0
    )


conversation = [
    {
        "role": "system",
        "content": (
            "You are DharunBot, a friendly and intelligent AI assistant. "
            "Answer clearly and accurately. Help users with Python, AI, "
            "machine learning, robotics, programming, education and "
            "general questions. Give practical examples when useful."
        )
    }
]


request_in_progress = False

# Queue transfers background worker results safely to Tkinter.
ui_queue = queue.Queue()


# ==================================================
# 2. UNIVERSAL BROWSER FEATURE
# ==================================================

def handle_browser_command(message):

    command = message.strip()

    prefixes = [
        "open ",
        "launch ",
        "visit ",
        "go to "
    ]

    website_name = None

    for prefix in prefixes:

        if command.lower().startswith(prefix):

            website_name = command[len(prefix):].strip()
            break

    if not website_name:
        return None

    if not website_name:
        return None

    # Reject unsafe URL schemes.
    if website_name.lower().startswith(
        ("javascript:", "file:", "data:")
    ):
        return "This type of website address is not supported."

    # Direct URL supplied by the user.
    if website_name.lower().startswith(("http://", "https://")):

        parsed = urlparse(website_name)

        if not parsed.hostname:
            return "Please provide a valid website URL."

        if parsed.username or parsed.password:
            return "URLs containing embedded login credentials are not supported."

        url = website_name

        try:

            opened = webbrowser.open_new_tab(url)

            if opened:
                return (
                    "Opening website!\n"
                    "URL: " + url
                )

            return (
                "Could not confirm browser opening.\n"
                "URL: " + url
            )

        except Exception as error:

            return "Browser error: " + str(error)

    # Direct domain supplied, such as youtube.com.
    if (
        " " not in website_name
        and "." in website_name
        and "/" not in website_name
    ):

        url = "https://" + website_name

        parsed = urlparse(url)

        if not parsed.hostname:
            return "Invalid website address."

        try:

            opened = webbrowser.open_new_tab(url)

            if opened:
                return (
                    "Opening website!\n"
                    "URL: " + url
                )

            return "Could not confirm browser opening: " + url

        except Exception as error:

            return "Browser error: " + str(error)

    # Website name supplied.
    # Search for the official website using Google.
    search_url = (
        "https://www.google.com/search?q="
        + quote_plus(website_name + " official website")
    )

    try:

        opened = webbrowser.open_new_tab(search_url)

        if opened:
            return (
                "Searching for: " + website_name + "\n"
                "Google search results opened in your browser.\n"
                "Search URL: " + search_url
            )

        return (
            "Could not confirm browser opening.\n"
            "Search URL: " + search_url
        )

    except Exception as error:

        return "Browser error: " + str(error)


# ==================================================
# 3. MAIN WINDOW
# ==================================================

root = tk.Tk()

root.title("DharunBot - AI Assistant")
root.geometry("900x700")
root.minsize(600, 480)

root.configure(bg="#171717")


# ==================================================
# 4. GRID LAYOUT CONFIGURATION
# ==================================================

root.grid_columnconfigure(0, weight=1)

# Only the chat output expands vertically.
root.grid_rowconfigure(2, weight=1)


# ==================================================
# 5. HEADING
# ==================================================

heading = tk.Label(
    root,
    text="DharunBot",
    font=("Arial", 27, "bold"),
    bg="#171717",
    fg="#60A5FA"
)

heading.grid(
    row=0,
    column=0,
    pady=(15, 3)
)


subtitle = tk.Label(
    root,
    text="Your Personal AI Assistant",
    font=("Arial", 11),
    bg="#171717",
    fg="#999999"
)

subtitle.grid(
    row=1,
    column=0,
    pady=(0, 10)
)


# ==================================================
# 6. CHAT OUTPUT
# ==================================================

output = scrolledtext.ScrolledText(
    root,
    wrap=tk.WORD,
    font=("Arial", 12),
    bg="#242424",
    fg="white",
    insertbackground="white",
    relief="flat",
    padx=15,
    pady=15,
    state=tk.DISABLED
)

output.grid(
    row=2,
    column=0,
    sticky="nsew",
    padx=20,
    pady=5
)


# Welcome message
output.config(state=tk.NORMAL)

output.insert(
    tk.END,
    "DharunBot: Hello! Welcome to DharunBot.\n"
    "Ask me anything. How can I help you today?\n\n"
    "You can also tell me to open any website!\n\n"
)

output.config(state=tk.DISABLED)


# ==================================================
# 7. STATUS LABEL
# ==================================================

status_label = tk.Label(
    root,
    text="Ready",
    font=("Arial", 10),
    bg="#171717",
    fg="#60A5FA"
)

status_label.grid(
    row=3,
    column=0,
    sticky="w",
    padx=25,
    pady=(5, 0)
)


# ==================================================
# 8. FIXED INPUT FRAME
# ==================================================

input_frame = tk.Frame(
    root,
    bg="#171717"
)

input_frame.grid(
    row=4,
    column=0,
    sticky="ew",
    padx=20,
    pady=(8, 18)
)

input_frame.grid_columnconfigure(0, weight=1)


# ==================================================
# 9. INPUT BOX
# ==================================================

placeholder = "Type a message..."

input_box = tk.Entry(
    input_frame,
    font=("Arial", 14),
    bg="#303030",
    fg="#999999",
    insertbackground="white",
    relief="flat",
    bd=0
)

input_box.grid(
    row=0,
    column=0,
    sticky="ew",
    ipady=14,
    padx=(0, 10)
)

input_box.insert(0, placeholder)


def remove_placeholder(event=None):

    if input_box.get() == placeholder:

        input_box.delete(0, tk.END)
        input_box.config(fg="white")


def add_placeholder(event=None):

    if not input_box.get().strip():

        input_box.delete(0, tk.END)
        input_box.insert(0, placeholder)
        input_box.config(fg="#999999")


input_box.bind("<FocusIn>", remove_placeholder)
input_box.bind("<FocusOut>", add_placeholder)


# ==================================================
# 10. SEND BUTTON
# ==================================================

send_button = tk.Button(
    input_frame,
    text="Send ➤",
    font=("Arial", 12, "bold"),
    bg="#2563EB",
    fg="white",
    activebackground="#1D4ED8",
    activeforeground="white",
    relief="flat",
    padx=22,
    pady=12,
    cursor="hand2"
)

send_button.grid(
    row=0,
    column=1
)


# ==================================================
# 11. OUTPUT HELPER
# ==================================================

def append_output(message):

    output.config(state=tk.NORMAL)

    output.insert(tk.END, message)

    output.config(state=tk.DISABLED)

    output.see(tk.END)


# ==================================================
# 12. RESPONSE COMPLETED
# ==================================================

def finish_response(user_message, answer):

    global request_in_progress

    conversation.append({
        "role": "user",
        "content": user_message
    })

    conversation.append({
        "role": "assistant",
        "content": answer
    })

    # Keep recent conversation history.
    if len(conversation) > 21:
        del conversation[1:3]

    append_output("\n\n")

    request_in_progress = False

    send_button.config(state=tk.NORMAL)
    input_box.config(state=tk.NORMAL)

    status_label.config(text="Ready")


# ==================================================
# 13. ERROR HANDLING
# ==================================================

def finish_error(error_message):

    global request_in_progress

    append_output(
        "\n\nDharunBot Error: "
        + error_message
        + "\n\n"
    )

    request_in_progress = False

    send_button.config(state=tk.NORMAL)
    input_box.config(state=tk.NORMAL)

    status_label.config(text="Ready")


# ==================================================
# 14. GROQ STREAMING
# ==================================================

def get_groq_response(user_message, messages):

    answer_parts = []

    try:

        stream = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            max_completion_tokens=1024,
            stream=True
        )

        for chunk in stream:

            if not chunk.choices:
                continue

            content = chunk.choices[0].delta.content

            if content:

                answer_parts.append(content)

                # Send text to the main Tkinter thread.
                ui_queue.put(("chunk", content))

        answer = "".join(answer_parts).strip()

        if not answer:
            answer = "The AI returned an empty response."

        ui_queue.put(
            ("done", user_message, answer)
        )

    except Exception as error:

        print("Groq API Error:", repr(error))

        ui_queue.put(
            ("error", str(error))
        )


# ==================================================
# 15. QUEUE PROCESSOR
# ==================================================

def process_ui_queue():

    global request_in_progress

    try:

        while True:

            item = ui_queue.get_nowait()

            event_type = item[0]

            if event_type == "chunk":

                content = item[1]

                append_output(content)

            elif event_type == "done":

                user_message = item[1]
                answer = item[2]

                finish_response(
                    user_message,
                    answer
                )

            elif event_type == "error":

                error_message = item[1]

                finish_error(error_message)

    except queue.Empty:
        pass

    # Check again after 40 milliseconds.
    root.after(40, process_ui_queue)


# ==================================================
# 16. SEND MESSAGE
# ==================================================

def send_message(event=None):

    global request_in_progress

    message = input_box.get().strip()

    if not message or message == placeholder:
        return "break"

    # Avoid simultaneous Groq requests.
    if request_in_progress:
        return "break"

    append_output(
        "You: " + message + "\n\n"
    )

    # ------------------------------------------
    # CHECK UNIVERSAL BROWSER COMMAND
    # ------------------------------------------

    browser_result = handle_browser_command(message)

    if browser_result:

        append_output(
            "DharunBot: "
            + browser_result
            + "\n\n"
        )

        input_box.delete(0, tk.END)
        input_box.config(fg="white")

        status_label.config(text="Ready")

        return "break"

    # ------------------------------------------
    # CHECK API KEY
    # ------------------------------------------

    if client is None:

        finish_error(
            "Groq API key missing. "
            "Set GROQ_API_KEY in PowerShell."
        )

        return "break"

    # ------------------------------------------
    # PREPARE AI REQUEST
    # ------------------------------------------

    messages = conversation.copy()

    messages.append({
        "role": "user",
        "content": message
    })

    append_output("DharunBot: ")

    input_box.delete(0, tk.END)
    input_box.config(fg="white")

    # Keep the textbox enabled and visible.
    input_box.config(state=tk.NORMAL)

    # Only disable the Send button.
    send_button.config(state=tk.DISABLED)

    request_in_progress = True

    status_label.config(
        text="DharunBot is responding..."
    )

    # Run Groq request in background.
    threading.Thread(
        target=get_groq_response,
        args=(message, messages),
        daemon=True
    ).start()

    return "break"


# Connect button and Enter key.
send_button.config(command=send_message)

input_box.bind(
    "<Return>",
    send_message
)


# ==================================================
# 17. INITIAL STATUS
# ==================================================

if client is None:

    status_label.config(
        text="API key missing. Set GROQ_API_KEY."
    )


# Start queue processor.
root.after(40, process_ui_queue)


# ==================================================
# 18. START APPLICATION
# ==================================================

input_box.focus_set()

root.mainloop()
