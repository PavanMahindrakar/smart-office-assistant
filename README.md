# 🧠 Smart Office Assistant

> AI-powered assistant for analyzing sales, querying HR policies, and generating content — all through natural language.

---

## 🚀 Overview

**Smart Office Assistant** is a modular AI system built to assist organizations in:

* Analyzing **sales data** dynamically via natural language queries.
* Providing instant **answers to HR & IT policies**.
* Generating **emails, reports, and business content** on demand.

The system was first developed as a **local prototype** (Phase 1) and later migrated to a **cloud-native architecture** using AWS (Phase 2).

---

## 🧩 Features

✅ **Natural Language SQL Querying**
Ask questions like:

> “Which quarter had the highest sales?”
> “List the product with lowest total revenue.”

✅ **HR & IT Policy Q&A**
Ask questions from company policy docs such as:

> “What is the leave policy for full-time employees?”

✅ **AI Content Generation**
Quickly generate emails, reports, or content using contextual prompts.

✅ **Hybrid Data Access**
Supports both:

* **Relational DB (PostgreSQL)** via SQL queries
* **Text-based RAG Search** using vectorized policy files

✅ **Expandable Design**
Each module (Sales, HR, Content) is a microservice — easy to deploy independently.

---

## 🏗️ Project Architecture

```
SMART_OFFICE_ASSISTANT/
│
├── chroma_db/                      # Local vector store for policy data
│   ├── chroma.sqlite3
│
├── data/                           # HR & IT policies (text data)
│   ├── finance_policy.txt
│   ├── hr_policy.txt
│   ├── it_policy.txt
│
├── servers/                        # AI service modules
│   ├── content_generator.py
│   ├── hr_policy_qa.py
│   ├── sales_analyzer.py
│
├── app.py                          # Streamlit-based main dashboard
├── main_router.py                  # API routing logic
├── prepare_all_docs_vector_db.py   # Policy embedding pipeline
├── requirements.txt                # Project dependencies
└── README.md
```

---

## ⚙️ Local Setup (Phase 1 – Prototype)

### 🔧 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/SMART_OFFICE_ASSISTANT.git
cd SMART_OFFICE_ASSISTANT
```

### 🧱 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 📦 3. Install Requirements

```bash
pip install -r requirements.txt
```

### 🗄️ 4. Setup Local Database

Install PostgreSQL locally and create a database named:

```sql
CREATE DATABASE smart_office;
```

Update credentials in:

```
DB_URI = "postgresql+psycopg2://postgres:Password123@localhost:5432/smart_office"
```

### ▶️ 5. Run the Application

```bash
streamlit run app.py
```

Then open your browser at
👉 `http://localhost:8501`

---

## 🌩️ Cloud Deployment (Phase 2 – Production)

In **Task 2**, the local system was transformed into a fully managed cloud infrastructure using:

| Component    | Cloud Service               | Purpose                            |
| ------------ | --------------------------- | ---------------------------------- |
| LLM (Ollama) | **AWS Bedrock**             | Replaced local LLM with Claude 3.5 |
| Database     | **Amazon RDS (PostgreSQL)** | Secure, scalable managed database  |
| MCP Servers  | **Pipedream Workflows**     | Serverless APIs for each module    |
| Dashboard    | **Streamlit Cloud / EC2**   | Public interface for users         |
| IAM          | **AWS IAM Roles**           | Role-based security and access     |

The project is now scalable, multi-user accessible, and enterprise-grade.

---

## 🧠 Technology Stack

| Category           | Technology                                    |
| ------------------ | --------------------------------------------- |
| **Frontend**       | Streamlit                                     |
| **Backend**        | Python, LangChain, FastAPI (optional)         |
| **AI / LLM**       | Ollama (Local), AWS Bedrock (Cloud)           |
| **Database**       | PostgreSQL, ChromaDB                          |
| **Cloud Services** | AWS RDS, Pipedream, IAM                       |
| **Libraries**      | SQLAlchemy, pandas, psycopg2, requests, boto3 |

---

## 🔍 Example Queries

### 💼 Sales Dashboard

| Query                                             | Response                                                           |
| ------------------------------------------------- | ------------------------------------------------------------------ |
| *"Show me the average sales amount per quarter."* | Q1 – ₹50,428.57; Q2 – ₹52,477.78; Q3 – ₹49,714.29; Q4 – ₹35,622.22 |
| *"Which quarter had the lowest revenue?"*         | Q4 – Lowest Revenue Quarter                                        |

### 🏢 HR Policy

| Query                                          | Response                                                   |
| ---------------------------------------------- | ---------------------------------------------------------- |
| *"What is the notice period for resignation?"* | Employees must provide 30 days’ notice before resignation. |

### ✍️ Content Generator

| Query                                                 | Response                                         |
| ----------------------------------------------------- | ------------------------------------------------ |
| *"Write a formal email requesting leave for 2 days."* | Generates professional HR-compliant email draft. |

---

## 📦 Requirements

File: `requirements.txt`

```text
streamlit
pandas
sqlalchemy
psycopg2-binary
langchain
langchain-community
chromadb
ollama
boto3
requests
```

---

## 👥 Team Members

| Role               | Name |
| ------------------ | ---- |
| DevOps & Security  |      |
| AI Engineer        |      |
| API Engineer       |      |
| Frontend Developer |      |
| QA & Documentation |      |

> Add team member names once finalized.

---

## 🧩 Future Enhancements

* ✅ Integration with Slack or Microsoft Teams
* ✅ Cloud-based user authentication
* ✅ Enhanced analytics visualization
* ✅ Fine-tuned LLM for business-specific queries

---

## 📸 Screenshots

Add your screenshots here after running the app locally:

```
📁 /screenshots/
├── dashboard.png
├── hr_policy_query.png
├── content_generator.png
```

---

## 🧠 Authors & Credits

Developed as part of **MCA Smart Project Initiative**
**Domain:** Artificial Intelligence & Cloud Computing
**Institution:** <Your College Name>

---

## 🪪 License

This project is licensed under the MIT License.
You are free to modify and use this project for academic or research purposes.

---

## ❤️ Acknowledgements

Special thanks to:

* **AWS Educate Program** for cloud credits
* **LangChain** for enabling LLM-based database interaction
* **Streamlit** for the interactive UI

---

**⭐ If you like this project, give it a star on GitHub!**
