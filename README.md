
# 🤖 AI Task Assistant

A local AI-powered task assistant built using Python, Streamlit and Ollama as part of the Codomax Generative AI Internship – Module 05.

## 🚀 Features

- **Calculator:** Performs mathematical calculations safely.
- **Date & Time:** Retrieves the computer's current local date and time.
- **Text Summarizer:** Generates a basic extractive summary.
- **Tool Execution:** Selects and executes available tools.
- **Conversation Memory:** Maintains chat history during the app session.
- **Agent Activity:** Displays the tools executed by the assistant.
- **Local AI:** Uses Ollama with the Qwen 2.5 1.5B model.

## 🛠️ Technologies Used

- Python
- Streamlit
- Ollama
- Qwen 2.5 1.5B
- Requests

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd YOUR_REPOSITORY
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Download the Ollama model

Install Ollama and run:

```bash
ollama pull qwen2.5:1.5b
```

### 4. Start the application

```bash
python -m streamlit run app.py
```

## 📂 Project Structure

```text
Codomax_Module5AIAgent/
│
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## 🎯 Agent Workflow

Understand Task → Decide Action → Use Tool → Process Result → Respond

## 🔒 Privacy

The application runs locally using Ollama. Conversation history is maintained in Streamlit session state and is not persisted after the session resets.

## 👩‍💻 Internship

Codomax Generative AI Internship – Module 05  
Topic: AI Agents, Tools & Automation
