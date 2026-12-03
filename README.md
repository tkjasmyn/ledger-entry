# AI-Powered Ledger & Debt Tracking API

A robust backend REST API built with **Python, FastAPI, and SQLModel** that allows small business owners to track customer debts. The API integrates **Agentic AI** to automate data extraction and enable natural language querying of financial records.

## 🚀 Features

- **Full CRUD Functionality:** Create, read, update (mark as paid), and delete ledger entries.
- **Pagination:** Efficient data fetching using `offset` and `limit`.
- **AI Data Extraction (Groq/Openai/gpt-oss-120b):** Parses messy natural language inputs (e.g., *"John bought 2 bags of rice for 5000 naira"*) into structured JSON database entries.
- **Retrieval-Augmented Generation (RAG):** Allows users to ask natural language questions (e.g., *"Who owes me the most money?"*) by retrieving SQL context and injecting it into the LLM prompt.
- **Strict Data Validation:** Utilizes Pydantic and SQLModel to prevent SQL injection and ensure data integrity.

## 🛠️ Tech Stack

- **Language:** Python 3.x
- **Framework:** FastAPI
- **Database & ORM:** SQLite, SQLModel (SQLAlchemy + Pydantic)
- **AI Integration:** Groq API (Openai/gpt-oss-120b)
- **Environment Management:** `python-dotenv`

## ⚙️ Local Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/tkjasmyn/ledger-entry.git
   cd ledger-entry