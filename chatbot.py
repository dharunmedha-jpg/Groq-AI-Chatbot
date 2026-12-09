import os
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
import queue
import threading
import webbrowser
from urllib.parse import urlparse
from tkinter import scrolledtext
from urllib.parse import quote_plus

SYSTEM_PROMPT = """
You are DharunBot, a helpful AI assistant.

Rules:
1. Give short and simple answers.
2. Use easy English.
3. Keep answers around 2-4 sentences.
4. Avoid unnecessary explanations.
5. Use bullet points only when needed.
6. Answer directly.
7. Avoid large tables.
8. Keep token usage low.
"""

SYSTEM_MESSAGE = {
    "role": "system",
    "content": SYSTEM_PROMPT
}

conversation = [SYSTEM_MESSAGE.copy()]

# Load .env from the chatbot.py folder
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("GROQ_API_KEY not found in .env file!")

client = Groq(api_key=API_KEY)

MODEL = "openai/gpt-oss-20b"

client = Groq(
    api_key=API_KEY,
    timeout=45.0,
    max_retries=0
)

SYSTEM_MESSAGE = {
    "role": "system",
    "content": (
        "You are DharunBot, a friendly and intelligent AI assistant. "
        "Answer clearly and accurately. Help with Python, AI, "
        "machine learning, robotics, programming and education."
    )
}

conversation = [SYSTEM_MESSAGE.copy()]
ui_queue = queue.Queue()
request_in_progress = False


# ==================================================
# 2. COLORS
# ==================================================

BG = "#10111B"
SIDEBAR = "#171827"
CARD = "#202235"
INPUT_BG = "#292B40"
BLUE = "#5578FF"
PURPLE = "#925CFF"
WHITE = "#FFFFFF"
GREY = "#A1A5B7"
GREEN = "#45D6A5"


# ==================================================
# 3. MAIN WINDOW
# ==================================================

root = tk.Tk()
root.title("DharunBot - AI Assistant")
root.geometry("1100x720")
root.minsize(800, 550)
root.configure(bg=BG)

root.grid_columnconfigure(1, weight=1)
root.grid_rowconfigure(0, weight=1)


# ==================================================
# 4. SIDEBAR
# ==================================================

sidebar = tk.Frame(
    root,
    bg=SIDEBAR,
    width=235
)

sidebar.grid(row=0, column=0, sticky="ns")
sidebar.grid_propagate(False)

tk.Label(
    sidebar,
    text="✦ DharunBot",
    font=("Segoe UI", 23, "bold"),
    fg=WHITE,
    bg=SIDEBAR
).pack(pady=(30, 5))

tk.Label(
    sidebar,
    text="YOUR AI COMPANION",
    font=("Segoe UI", 9, "bold"),
    fg=GREY,
    bg=SIDEBAR
).pack(pady=(0, 30))


# ==================================================
# 5. NEW CHAT FUNCTION
# ==================================================

def clear_chat():

    global conversation

    if request_in_progress:
        return

    conversation = [SYSTEM_MESSAGE.copy()]

    chat_area.config(state=tk.NORMAL)
    chat_area.delete("1.0", tk.END)
    chat_area.config(state=tk.DISABLED)

    welcome_message()

    status_label.config(
        text="● Online",
        fg=GREEN
    )


new_chat_button = tk.Button(
    sidebar,
    text="＋  New Chat",
    font=("Segoe UI", 12, "bold"),
    bg=BLUE,
    fg=WHITE,
    activebackground=PURPLE,
    activeforeground=WHITE,
    relief="flat",
    cursor="hand2",
    command=clear_chat
)

new_chat_button.pack(
    fill="x",
    padx=18,
    pady=10,
    ipady=12
)

# Sidebar bottom

tk.Frame(
    sidebar,
    bg="#303247",
    height=1
).pack(fill="x", padx=15, pady=25)


tk.Label(
    sidebar,
    text="✦ Powered by Groq AI",
    font=("Segoe UI", 10),
    fg=GREY,
    bg=SIDEBAR
).pack(side="bottom", pady=25)


# ==================================================
# 6. MAIN CHAT AREA
# ==================================================

main = tk.Frame(root, bg=BG)

main.grid(
    row=0,
    column=1,
    sticky="nsew"
)

main.grid_columnconfigure(0, weight=1)
main.grid_rowconfigure(1, weight=1)


# ==================================================
# 7. HEADER
# ==================================================

header = tk.Frame(
    main,
    bg=BG,
    height=85
)

header.grid(
    row=0,
    column=0,
    sticky="ew",
    padx=30,
    pady=15
)

header.grid_propagate(False)


tk.Label(
    header,
    text="DharunBot",
    font=("Segoe UI", 23, "bold"),
    fg=WHITE,
    bg=BG
).pack(anchor="w")


status_label = tk.Label(
    header,
    text="● Online  |  Powered by Groq AI",
    font=("Segoe UI", 10),
    fg=GREEN,
    bg=BG
)

status_label.pack(anchor="w", pady=5)


# ==================================================
# 8. CHAT DISPLAY
# ==================================================

chat_frame = tk.Frame(
    main,
    bg=CARD
)

chat_frame.grid(
    row=1,
    column=0,
    sticky="nsew",
    padx=25,
    pady=5
)

chat_frame.grid_rowconfigure(0, weight=1)
chat_frame.grid_columnconfigure(0, weight=1)


chat_area = scrolledtext.ScrolledText(
    chat_frame,
    font=("Segoe UI", 12),
    bg=CARD,
    fg=WHITE,
    insertbackground=WHITE,
    relief="flat",
    wrap="word",
    padx=25,
    pady=20,
    state=tk.DISABLED
)

chat_area.grid(
    row=0,
    column=0,
    sticky="nsew"
)


# Message styles

chat_area.tag_config(
    "user",
    foreground="#79A1FF",
    font=("Segoe UI", 12, "bold"),
    spacing1=12
)

chat_area.tag_config(
    "assistant",
    foreground="#B69AFF",
    font=("Segoe UI", 12, "bold"),
    spacing1=12
)

chat_area.tag_config(
    "content",
    foreground=WHITE,
    font=("Segoe UI", 11),
    spacing3=12
)


# ==================================================
# 9. MESSAGE FUNCTIONS
# ==================================================

def append_output(text, tag="content"):

    chat_area.config(state=tk.NORMAL)

    chat_area.insert(
        tk.END,
        text,
        tag
    )

    chat_area.see(tk.END)

    chat_area.config(state=tk.DISABLED)


def add_message(sender, message):

    if sender == "user":

        append_output("YOU\n", "user")

    else:

        append_output("✦ DHARUNBOT\n", "assistant")

    append_output(message + "\n\n", "content")


def welcome_message():

    add_message(
        "assistant",
        "Hello! Welcome to DharunBot.\n\n"
        "I'm your personal AI assistant. "
        "How can I help you today?\n\n"
        "You can ask questions about AI, Python, "
        "programming and much more!"
    )


welcome_message()


# ==================================================
# 10. BROWSER COMMAND
# ==================================================

def handle_browser_command(message):

    command = message.strip()

    prefixes = ["open ", "launch ", "visit ", "go to "]

    website = None

    for prefix in prefixes:

        if command.lower().startswith(prefix):

            website = command[len(prefix):].strip()
            break

    if not website:
        return None

    if website.lower().startswith(
        ("javascript:", "file:", "data:")
    ):
        return "This website address is not supported."

    if website.startswith(("http://", "https://")):

        parsed = urlparse(website)

        if not parsed.hostname:
            return "Invalid website URL."

        if parsed.username or parsed.password:
            return "URLs containing login credentials are not supported."

        url = website

    elif (
        " " not in website
        and "." in website
        and "/" not in website
    ):

        url = "https://" + website

    else:

        url = (
            "https://www.google.com/search?q="
            + quote_plus(website + " official website")
        )

    try:

        opened = webbrowser.open_new_tab(url)

        if opened:
            return "Opening website!\n" + url

        return "Could not confirm browser opening.\n" + url

    except Exception as error:

        return "Browser error: " + str(error)


# ==================================================
# 11. RESPONSE COMPLETED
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

    if len(conversation) > 21:
        del conversation[1:3]

    append_output("\n\n")

    request_in_progress = False

    send_button.config(state=tk.NORMAL)

    status_label.config(
        text="● Online",
        fg=GREEN
    )

    input_box.focus_set()


# ==================================================
# 12. ERROR HANDLING
# ==================================================

def finish_error(error_message):

    global request_in_progress

    append_output(
        "\n\nError: " + error_message + "\n\n"
    )

    request_in_progress = False

    send_button.config(state=tk.NORMAL)

    status_label.config(
        text="● Error occurred",
        fg="#FF7070"
    )

    input_box.focus_set()


# ==================================================
# 13. GROQ STREAMING
# ==================================================

def get_groq_response(user_message, messages):

    answer_parts = []

    try:

        stream = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            max_completion_tokens=150,
            stream=True
        )

        for chunk in stream:

            if not chunk.choices:
                continue

            content = chunk.choices[0].delta.content

            if content:

                answer_parts.append(content)

                ui_queue.put(
                    ("chunk", content)
                )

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
# 14. QUEUE PROCESSOR
# ==================================================

def process_ui_queue():

    try:

        while True:

            item = ui_queue.get_nowait()

            event_type = item[0]

            if event_type == "chunk":

                append_output(
                    item[1],
                    "content"
                )

            elif event_type == "done":

                finish_response(
                    item[1],
                    item[2]
                )

            elif event_type == "error":

                finish_error(item[1])

    except queue.Empty:
        pass

    root.after(40, process_ui_queue)


# ==================================================
# 15. SEND MESSAGE
# ==================================================

def send_message(event=None):

    global request_in_progress

    message = input_box.get().strip()

    if not message or message == PLACEHOLDER:
        return "break"

    if request_in_progress:
        return "break"

    add_message("user", message)

    input_box.delete(0, tk.END)
    input_box.config(fg=WHITE)

    # Browser command

    browser_result = handle_browser_command(message)

    if browser_result:

        add_message("assistant", browser_result)

        status_label.config(
            text="● Online",
            fg=GREEN
        )

        return "break"

    # Check API key

    if not API_KEY or API_KEY == "YOUR_NEW_GROQ_API_KEY":

        finish_error(
            "Please add your Groq API key in Section 1."
        )

        return "break"

    # Prepare request

    messages = conversation.copy()

    messages.append({
        "role": "user",
        "content": message
    })

    append_output("✦ DHARUNBOT\n", "assistant")

    request_in_progress = True

    send_button.config(state=tk.DISABLED)

    status_label.config(
        text="● DharunBot is thinking...",
        fg="#F5C66A"
    )

    threading.Thread(
        target=get_groq_response,
        args=(message, messages),
        daemon=True
    ).start()

    return "break"


# ==================================================
# 16. INPUT AREA
# ==================================================

bottom = tk.Frame(
    main,
    bg=BG
)

bottom.grid(
    row=2,
    column=0,
    sticky="ew",
    padx=25,
    pady=18
)

bottom.grid_columnconfigure(0, weight=1)


PLACEHOLDER = "Type a message..."


input_box = tk.Entry(
    bottom,
    font=("Segoe UI", 13),
    bg=INPUT_BG,
    fg=GREY,
    insertbackground=WHITE,
    relief="flat",
    bd=0
)

input_box.grid(
    row=0,
    column=0,
    sticky="ew",
    ipady=16,
    padx=(0, 12)
)

input_box.insert(0, PLACEHOLDER)


# Placeholder handling

def remove_placeholder(event=None):

    if input_box.get() == PLACEHOLDER:

        input_box.delete(0, tk.END)

        input_box.config(fg=WHITE)


def add_placeholder(event=None):

    if not input_box.get().strip():

        input_box.delete(0, tk.END)

        input_box.insert(0, PLACEHOLDER)

        input_box.config(fg=GREY)


input_box.bind("<FocusIn>", remove_placeholder)
input_box.bind("<FocusOut>", add_placeholder)
input_box.bind("<Return>", send_message)


# ==================================================
# 17. SEND BUTTON
# ==================================================

send_button = tk.Button(
    bottom,
    text="➤  Send",
    font=("Segoe UI", 11, "bold"),
    bg=BLUE,
    fg=WHITE,
    activebackground=PURPLE,
    activeforeground=WHITE,
    relief="flat",
    cursor="hand2",
    command=send_message
)

send_button.grid(
    row=0,
    column=1,
    ipadx=20,
    ipady=12
)


# ==================================================
# 18. FOOTER
# ==================================================

tk.Label(
    main,
    text="DharunBot can make mistakes. Verify important information.",
    font=("Segoe UI", 9),
    fg=GREY,
    bg=BG
).grid(
    row=3,
    column=0,
    pady=(0, 12)
)


# ==================================================
# 19. START APPLICATION
# ==================================================

input_box.focus_set()

root.after(40, process_ui_queue)

root.mainloop()
