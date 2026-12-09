import os
import json
import uuid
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
1. Give short, clear answers in easy English.
2. When the user provides long text and asks for a summary,
   identify the main points and summarize them.
3. Do not simply repeat the original text.
4. Preserve important facts and meaning.
5. Use bullet points for summaries when useful.
6. Answer directly without unnecessary introductions.
7. Avoid lengthy responses.
"""

SYSTEM_MESSAGE = {
    "role": "system",
    "content": SYSTEM_PROMPT
}

conversation = [SYSTEM_MESSAGE.copy()]

# Chat history is stored beside chatbot.py.
CHAT_HISTORY_FILE = Path(__file__).resolve().parent / "chat_history.json"
chat_history = []
current_chat_id = None



def load_chat_history():
    """Load chat history without duplicate sessions."""
    global chat_history

    try:
        if CHAT_HISTORY_FILE.exists():
            with open(CHAT_HISTORY_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)

            if isinstance(data, list):
                unique_chats = {}
                for item in data:
                    if (
                        isinstance(item, dict)
                        and isinstance(item.get("messages"), list)
                        and item.get("id")
                    ):
                        unique_chats[item["id"]] = item

                chat_history = list(unique_chats.values())
                save_chat_history()

    except (OSError, json.JSONDecodeError) as error:
        print("Could not load chat history:", error)
        chat_history = []



def save_chat_history():
    """Save all chat sessions to the JSON history file."""
    try:
        with open(CHAT_HISTORY_FILE, "w", encoding="utf-8") as file:
            json.dump(chat_history, file, ensure_ascii=False, indent=2)
    except OSError as error:
        print("Could not save chat history:", error)



def save_current_chat():
    """Create or update the currently open chat in saved history."""
    global current_chat_id

    messages = [
        message.copy()
        for message in conversation
        if message.get("role") in ("user", "assistant")
    ]

    if not any(message["role"] == "user" for message in messages):
        return

    first_user_message = next(
        message["content"] for message in messages
        if message["role"] == "user"
    )

    title = first_user_message.replace("\n", " ").strip()

    if len(title) > 30:
        title = title[:27] + "..."

    if current_chat_id is None:
        current_chat_id = uuid.uuid4().hex

    existing_chat = next(
        (item for item in chat_history
         if item.get("id") == current_chat_id),
        None
    )

    chat_item = {
        "id": current_chat_id,
        "title": title or "New Chat",
        "messages": messages
    }

    if existing_chat:
        chat_history.remove(existing_chat)

    # Add the conversation only once
    chat_history.insert(0, chat_item)

    save_chat_history()

    if "history_list_frame" in globals():
        refresh_history_list()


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

    global conversation, current_chat_id

    if request_in_progress:
        return

    save_current_chat()
    conversation = [SYSTEM_MESSAGE.copy()]
    current_chat_id = None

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

# Chat history section
tk.Label(
    sidebar,
    text="RECENT CHATS",
    font=("Segoe UI", 9, "bold"),
    fg=GREY,
    bg=SIDEBAR
).pack(anchor="w", padx=20, pady=(18, 8))

history_list_frame = tk.Frame(sidebar, bg=SIDEBAR)
history_list_frame.pack(fill="both", expand=True, padx=10)

def refresh_history_list():
    """Refresh the clickable list of saved conversations."""
    for widget in history_list_frame.winfo_children():
        widget.destroy()

    for chat in chat_history[:12]:
        chat_id = chat.get("id")
        title = chat.get("title", "Previous Chat")

        history_button = tk.Button(
            history_list_frame,
            text="  " + title,
            font=("Segoe UI", 9),
            bg=SIDEBAR,
            fg=WHITE,
            activebackground=CARD,
            activeforeground=WHITE,
            relief="flat",
            anchor="w",
            cursor="hand2",
            command=lambda selected_id=chat_id: open_chat(selected_id)
        )
        history_button.pack(fill="x", padx=4, pady=2)

def open_chat(chat_id):
    """Open a previously saved conversation."""
    global conversation, current_chat_id

    if request_in_progress:
        return

    save_current_chat()

    selected_chat = next(
        (item for item in chat_history if item.get("id") == chat_id),
        None
    )

    if not selected_chat:
        return

    current_chat_id = chat_id
    conversation = [SYSTEM_MESSAGE.copy()] + [
        message.copy()
        for message in selected_chat.get("messages", [])
        if message.get("role") in ("user", "assistant")
    ]

    chat_area.config(state=tk.NORMAL)
    chat_area.delete("1.0", tk.END)
    chat_area.config(state=tk.DISABLED)

    if len(conversation) == 1:
        welcome_message()
    else:
        for message in conversation[1:]:
            add_message(message["role"], message["content"])

    status_label.config(text="● Online", fg=GREEN)

refresh_history_list()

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

    save_current_chat()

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
            max_completion_tokens=800,
            stream=True
        )

        for chunk in stream:

            if not chunk.choices:
                continue

            content = chunk.choices[0].delta.content

            if content:
                answer_parts.append(content)
                ui_queue.put(("chunk", content))

        answer = "".join(answer_parts).strip()

        if not answer:
            answer = "The AI returned an empty response."

        ui_queue.put(("done", user_message, answer))

    except Exception as error:
        print("Groq API Error:", repr(error))
        ui_queue.put(("error", str(error)))

# ==================================================
# 14. QUEUE PROCESSOR
# ==================================================

def process_ui_queue():

    chunks = []
    events = []

    try:
        for _ in range(100):
            item = ui_queue.get_nowait()

            if item[0] == "chunk":
                chunks.append(item[1])
            else:
                events.append(item)

    except queue.Empty:
        pass

    if chunks:
        append_output("".join(chunks), "content")

    for item in events:

        if item[0] == "done":
            finish_response(item[1], item[2])

        elif item[0] == "error":
            finish_error(item[1])

    root.after(30, process_ui_queue)
    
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

        conversation.append({
            "role": "user",
            "content": message
        })
        conversation.append({
            "role": "assistant",
            "content": browser_result
        })
        save_current_chat()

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
