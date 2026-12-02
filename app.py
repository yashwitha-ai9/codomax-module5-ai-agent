
import streamlit as st
import requests
import ast
import operator
import json
import re
from datetime import datetime

# Configuration
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:1.5b"

st.set_page_config(
    page_title="AI Task Assistant",
    page_icon="🤖",
    layout="centered"
)

# Session memory
if "messages" not in st.session_state:
    st.session_state.messages = []

if "activity" not in st.session_state:
    st.session_state.activity = []


# Safe calculator
def calculate(expression):
    allowed = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.Mod: operator.mod
    }

    def evaluate(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in allowed:
            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Exponent too large")

            result = allowed[type(node.op)](left, right)

            if abs(result) > 1e100:
                raise ValueError("Result too large")

            return result

        if isinstance(node, ast.UnaryOp) and type(node.op) in allowed:
            return allowed[type(node.op)](evaluate(node.operand))

        raise ValueError("Invalid mathematical expression")

    tree = ast.parse(expression, mode="eval")
    return evaluate(tree.body)


# Date and time tool
def get_time():
    return datetime.now().astimezone().strftime(
        "%A, %d %B %Y, %I:%M:%S %p %Z"
    )


# Basic extractive summarizer
def summarize_text(text):
    sentences = [
        sentence.strip()
        for sentence in re.split(r'(?<=[.!?])\s+', text)
        if sentence.strip()
    ]

    if not sentences:
        return "No text provided."

    if len(sentences) <= 2:
        return " ".join(sentences)

    return " ".join(sentences[:2])


# Tool execution
def run_tool(tool_name, arguments):
    if tool_name == "calculator":
        return str(calculate(arguments.get("expression", "")))

    elif tool_name == "date_time":
        return get_time()

    elif tool_name == "summarizer":
        return summarize_text(arguments.get("text", ""))

    return "Unknown tool requested."


# Tool definitions
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Calculate a mathematical expression.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Math expression"
                    }
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "date_time",
            "description": "Get the actual current local date and time from the computer clock.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "summarizer",
            "description": "Create a short summary from supplied text.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "Text to summarize"
                    }
                },
                "required": ["text"]
            }
        }
    }
]


# Detect date/time requests
def is_date_time_request(text):
    patterns = [
        r"\bcurrent date\b",
        r"\bcurrent time\b",
        r"\bdate and time\b",
        r"\bwhat time is it\b",
        r"\bwhat is the time\b",
        r"\btoday'?s date\b",
        r"\btime right now\b",
        r"\bcurrent local time\b"
    ]

    return any(
        re.search(pattern, text.lower())
        for pattern in patterns
    )


# Detect summarizer requests
def is_summarizer_request(text):
    return bool(re.search(
        r"\b(summarize|summarise|summary)\b",
        text.lower()
    ))


# AI Agent
def ask_agent(user_input):

    # Date/time tool
    if is_date_time_request(user_input):
        st.session_state.activity.append(
            "Step 1: Calling date_time"
        )

        result = run_tool("date_time", {})
        return f"The current local date and time is: {result}"

    # Summarizer tool
    if is_summarizer_request(user_input):

        st.session_state.activity.append(
            "Step 1: Calling summarizer"
        )

        text_to_summarize = re.sub(
            r"^\s*(summarize|summarise|summary)\s*(this text)?\s*:?\s*",
            "",
            user_input,
            flags=re.IGNORECASE
        ).strip()

        result = run_tool(
            "summarizer",
            {"text": text_to_summarize}
        )

        return f"Summary: {result}"

    # General AI agent
    messages = [
        {
            "role": "system",
            "content": (
                "You are an AI Task Assistant. "
                "Use calculator for mathematical calculations. "
                "Use date_time for current date and time questions. "
                "Use summarizer for summarizing text. "
                "Never invent tool results. "
                "After using a tool, explain its result clearly."
            )
        }
    ]

    messages.extend(st.session_state.messages)

    messages.append({
        "role": "user",
        "content": user_input
    })

    # Agent execution loop
    for step in range(4):

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": messages,
                "tools": TOOLS,
                "stream": False
            },
            timeout=180
        )

        response.raise_for_status()

        assistant_message = response.json()["message"]
        messages.append(assistant_message)

        tool_calls = assistant_message.get("tool_calls", [])

        if not tool_calls:
            return assistant_message.get(
                "content",
                "No response received."
            )

        # Execute requested tools
        for tool_call in tool_calls:

            function = tool_call["function"]
            name = function["name"]
            arguments = function.get("arguments", {})

            if isinstance(arguments, str):
                arguments = json.loads(arguments)

            st.session_state.activity.append(
                f"Step {step + 1}: Calling {name}"
            )

            try:
                tool_result = run_tool(name, arguments)

            except Exception as error:
                tool_result = f"Tool error: {error}"

            # Send tool result to Ollama
            messages.append({
                "role": "tool",
                "tool_name": name,
                "content": str(tool_result)
            })

    return "Maximum tool steps reached. Please try again."


# Application interface
st.title("🤖 AI Task Assistant")

st.caption(
    "Codomax Generative AI Internship | Module 05"
)

st.markdown(
    "Your local AI agent can understand tasks, "
    "select tools, execute actions and process results."
)


# Sidebar
with st.sidebar:

    st.header("⚙️ Agent Settings")

    st.write("AI Model:", MODEL)
    st.write("Connection: Local Ollama")

    st.write("Available Tools:")
    st.write("- Calculator")
    st.write("- Date & Time")
    st.write("- Text Summarizer")

    if st.button("Clear Conversation"):
        st.session_state.messages = []
        st.session_state.activity = []
        st.rerun()


# Chat interface
st.subheader("💬 Chat")

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.write(message["content"])


if prompt := st.chat_input("Give your AI agent a task..."):

    st.session_state.activity = []

    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):

        with st.spinner("Agent is thinking..."):

            try:
                answer = ask_agent(prompt)

                st.write(answer)

                st.session_state.messages.append({
                    "role": "user",
                    "content": prompt
                })

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except requests.exceptions.ConnectionError:
                st.error(
                    "Cannot connect to Ollama. "
                    "Please make sure Ollama is running."
                )

            except requests.exceptions.Timeout:
                st.error("Ollama took too long to respond.")

            except Exception as error:
                st.error(f"An error occurred: {error}")


# Agent Activity
st.divider()
st.subheader("🔧 Agent Activity")

if st.session_state.activity:

    for item in st.session_state.activity:
        st.success(f"✓ {item}")

else:
    st.caption("No tool activity yet. Give your agent a task.")
