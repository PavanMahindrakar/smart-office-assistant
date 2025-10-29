from langchain_community.utilities.sql_database import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from langchain_community.utilities import SQLDatabase
from langchain_community.tools.sql_database.tool import QuerySQLDataBaseTool
from langchain_community.llms import Ollama
import re
import pandas as pd
from sqlalchemy import create_engine, text

# --- Database Connection ---
DB_URI = "postgresql+psycopg2://postgres:Password123@localhost:5432/smart_office"
engine = create_engine(DB_URI)

# --- Local Model ---
llm = Ollama(model="mistral")  # or "mistral", "llama3"

# --- Helper: Extract SQL from LLM output ---
def extract_sql_query(raw_text: str) -> str:
    match = re.search(r"(?is)(SELECT .*?;)", raw_text)
    if match:
        return match.group(1)
    lines = [line.strip() for line in raw_text.split("\n") if "select" in line.lower()]
    return lines[0] + ";" if lines else ""

# --- Helper: Clean up SQL ---
def auto_fix_sql(query: str) -> str:
    query = query.strip()
    if not query.endswith(";"):
        query += ";"
    query = query.replace("```sql", "").replace("```", "").replace("|", " ").replace("end of text", "")
    return query

# --- Main Function ---
def get_sales_response(user_query: str):
    """
    Natural Language → SQL → PostgreSQL → Natural-language answer.
    """
    schema_hint = """
    You are a professional data analyst assistant.
    You have access to a PostgreSQL database with one table: sales_data
    Columns:
      - id (integer)
      - region (text)
      - product (text)
      - sales_amount (numeric)
      - quarter (text: 'Q1', 'Q2', 'Q3', 'Q4')

    Task:
      - Generate a syntactically correct SQL query for PostgreSQL.
      - Always include numeric output (SUM or AVG of sales_amount).
      - Do NOT include commentary, markdown, or explanation.
    """

    # 🔹 Prompt to generate SQL
    prompt = f"""
    {schema_hint}

    User Question: {user_query}

    Example outputs:
      SELECT product, SUM(sales_amount) AS total_sales FROM sales_data GROUP BY product ORDER BY total_sales DESC LIMIT 1;
      SELECT quarter, AVG(sales_amount) AS avg_sales FROM sales_data GROUP BY quarter;

    SQL Query:
    """

    try:
        # 1️⃣ Generate SQL
        raw_output = llm.invoke(prompt)
        sql_query = extract_sql_query(raw_output)
        sql_query = auto_fix_sql(sql_query)

        if not sql_query.lower().startswith("select"):
            return "⚠️ I couldn’t form a proper SQL query. Try rephrasing your question."

        # 2️⃣ Execute SQL
        with engine.connect() as conn:
            result = pd.read_sql(text(sql_query), conn)

        if result.empty:
            return "I checked the database, but there were no matching records."

        # 3️⃣ Convert DataFrame → Text summary
        df_text = result.to_string(index=False)

        # 4️⃣ Ask LLM to summarize naturally
        summary_prompt = f"""
        You are an AI data assistant.
        Given the user’s question and these SQL results, write a short, clear natural-language answer.

        User Question:
        {user_query}

        SQL Results:
        {df_text}

        Guidelines:
        - Give a fluent one- or two-sentence summary.
        - Mention key numbers and entities naturally (use ₹ for currency).
        - Avoid technical terms like 'columns' or 'rows'.
        """

        natural_answer = llm.invoke(summary_prompt).strip()

        # 5️⃣ Final combined output
        return f"🧠 {natural_answer}"

    except Exception as e:
        return f"⚠️ Error executing SQL or generating result: {str(e)[:300]}"




















# # --- Database Connection ---
# DB_URI = "postgresql+psycopg2://postgres:Password123@localhost:5432/smart_office"
# engine = create_engine(DB_URI)

# # --- Local Model (choose your Ollama model) ---
# llm = Ollama(model="phi3")  # or "mistral", "llama3"

# # --- Helper: Extract clean SQL from LLM output ---
# def extract_sql_query(raw_text: str) -> str:
#     """Extract only SQL from the model output (safe clean-up)."""
#     match = re.search(r"(?is)(SELECT .*?;)", raw_text)
#     if match:
#         return match.group(1)
#     # fallback: get first SELECT line until FROM
#     lines = [line.strip() for line in raw_text.split("\n") if "select" in line.lower()]
#     return lines[0] + ";" if lines else ""

# # --- Helper: Fix incomplete SQL ---
# def auto_fix_sql(query: str) -> str:
#     """Try to fix incomplete or truncated SQL queries."""
#     query = query.strip()
#     if not query.endswith(";"):
#         query += ";"
#     # Basic cleanup for model artifacts
#     query = query.replace("```sql", "").replace("```", "").replace("|", " ").replace("end of text", "")
#     return query

# # --- Main Function ---
# def get_sales_response(user_query: str):
#     """
#     Natural language → SQL → PostgreSQL → readable numeric answer.
#     Automatically fixes broken SQL and adapts to dynamic column names.
#     """
#     schema_hint = """
#     You are a professional data analyst assistant.
#     You have access to a PostgreSQL database with one table: sales_data
#     Columns:
#       - id (integer)
#       - region (text)
#       - product (text)
#       - sales_amount (numeric)
#       - quarter (text: 'Q1', 'Q2', 'Q3', 'Q4')

#     Instructions:
#       - Generate a syntactically correct PostgreSQL SELECT query.
#       - Always include numeric output (SUM or AVG of sales_amount).
#       - Always use column aliases if aggregating (e.g., AS total_sales, AS avg_sales).
#       - NEVER include explanations, markdown, or text outside SQL.
#     """

#     # LLM prompt
#     prompt = f"""
#     {schema_hint}

#     User Question: {user_query}

#     Example outputs:
#       SELECT quarter, SUM(sales_amount) AS total_sales FROM sales_data GROUP BY quarter;
#       SELECT product, SUM(sales_amount) AS total_sales FROM sales_data GROUP BY product ORDER BY total_sales DESC LIMIT 1;

#     SQL Query:
#     """

#     try:
#         # Step 1️⃣: Generate SQL
#         raw_output = llm.invoke(prompt)
#         sql_query = extract_sql_query(raw_output)
#         sql_query = auto_fix_sql(sql_query)

#         if not sql_query.lower().startswith("select"):
#             return "⚠️ Could not generate a valid SQL query. Try rephrasing your question."

#         # Step 2️⃣: Execute SQL safely
#         with engine.connect() as conn:
#             result = pd.read_sql(text(sql_query), conn)

#         if result.empty:
#             return "No matching records found."

#         # Step 3️⃣: Clean + Format Response
#         output_lines = []
#         for _, row in result.iterrows():
#             cols = row.to_dict()
#             text_parts = []
#             for col, val in cols.items():
#                 if pd.api.types.is_numeric_dtype(type(val)):
#                     text_parts.append(f"{col.replace('_', ' ').title()}: ₹{float(val):,.2f}")
#                 else:
#                     text_parts.append(f"{col.replace('_', ' ').title()}: {val}")
#             output_lines.append(" | ".join(text_parts))

#         readable_output = "\n".join(output_lines)
#         return f"🧾 Query executed successfully:\n\n{readable_output}"

#     except Exception as e:
#         return f"⚠️ Error executing SQL or generating result: {str(e)[:300]}"
























# from langchain_community.utilities.sql_database import SQLDatabase
# from langchain_community.agent_toolkits import create_sql_agent
# from langchain_community.utilities import SQLDatabase
# from langchain_community.tools.sql_database.tool import QuerySQLDataBaseTool
# from langchain_community.llms import Ollama
# import re
# import pandas as pd
# from sqlalchemy import create_engine, text

# # --- Database Connection ---
# DB_URI = "postgresql+psycopg2://postgres:Password123@localhost:5432/smart_office"
# engine = create_engine(DB_URI)

# # --- Local Model (change model name if needed) ---
# llm = Ollama(model="phi3")  # or "llama3" / "mistral"

# # --- Helper: Clean SQL output ---
# def clean_sql_query(output: str) -> str:
#     """Extract the SQL query text from LLM output."""
#     match = re.search(r"(?is)(SELECT .*?;)", output)
#     if match:
#         return match.group(1)
#     # fallback: remove explanations, return plain SQL-like line
#     lines = [line for line in output.split("\n") if "select" in line.lower()]
#     return lines[0] if lines else ""

# # --- Main Function ---
# def get_sales_response(user_query: str):
#     """
#     Direct local pipeline: natural language → SQL → database → answer.
#     """
#     schema_hint = """
#     You are a data analyst assistant. 
#     The database has a table named `sales_data` with these columns:
#       - id (integer)
#       - region (text)
#       - product (text)
#       - sales_amount (numeric)
#       - quarter (text, values like 'Q1', 'Q2', 'Q3', 'Q4')

#     Task:
#       - Generate a valid SQL query for PostgreSQL to answer the question.
#       - Do NOT include explanations or markdown.
#       - End your SQL with a semicolon (;)
#       - Use correct column names.
#     """

#     prompt = f"{schema_hint}\n\nQuestion: {user_query}\nSQL Query:"

#     try:
#         # Step 1: Ask model to generate SQL query
#         raw_response = llm.invoke(prompt)
#         sql_query = clean_sql_query(raw_response)

#         if not sql_query.strip().lower().startswith("select"):
#             return "⚠️ The model failed to generate a valid SQL query. Try rephrasing your question."

#         # Step 2: Execute SQL on PostgreSQL
#         with engine.connect() as conn:
#             result = pd.read_sql(text(sql_query), conn)

#         # Step 3: Generate a friendly text answer
#         if result.empty:
#             return "No matching records found."

#         # Convert small results to readable table
#         if len(result) <= 5:
#             return f"🧾 Query executed successfully:\n\n{result.to_markdown(index=False)}"
#         else:
#             return f"✅ Query executed successfully. Top 5 rows:\n\n{result.head().to_markdown(index=False)}"

#     except Exception as e:
#         return f"⚠️ Error executing SQL or generating result: {str(e)[:300]}"



















# # Make sure your DB_URI is correct
# DB_URI = "postgresql+psycopg2://postgres:Password123@localhost:5432/smart_office"

# # Initialize the database connection
# db = SQLDatabase.from_uri(DB_URI)

# # Initialize the LLM
# llm = Ollama(model="mistral")

# def get_sales_response(query: str):
#     """
#     Runs a natural language query against the sales database using a LangChain SQL agent.
#     Handles parsing issues gracefully and ensures only the clean answer is returned.
#     """
#     sql_agent = create_sql_agent(
#         llm=llm,
#         db=db,
#         verbose=False,
#         handle_parsing_errors=True  # retry on parse failure
#     )

#     try:
#         response = sql_agent.invoke(query)
#     except Exception as e:
#         # Sometimes LangChain throws a parse error if both Action and Final Answer are present
#         return f"⚠️ Query executed with reasoning issue: {str(e)[:300]}..."

#     # Extract the useful answer
#     if isinstance(response, dict):
#         text = response.get("output") or response.get("result") or str(response)
#     else:
#         text = str(response)

#     # Clean unwanted parts like SQL code, Thought, Action
#     import re
#     text = re.sub(r"(?is)```sql.*?```", "", text)  # remove SQL blocks
#     text = re.sub(r"(?is)(Action|Thought|Observation|Step|Tool Input|Action Input).*", "", text)
#     text = re.sub(r"(?i)final answer\s*[:\-]*\s*", "", text).strip()

#     # Return clean natural answer
#     if not text:
#         text = "No clear answer generated. Try rephrasing your query."
#     return text








# from langchain_community.utilities.sql_database import SQLDatabase
# from langchain_community.agent_toolkits import create_sql_agent
# from langchain_community.utilities import SQLDatabase
# from langchain_community.llms import Ollama

# # Make sure your DB_URI is correct
# DB_URI = "postgresql+psycopg2://postgres:Password123@localhost:5432/smart_office"

# # Initialize the database connection
# db = SQLDatabase.from_uri(DB_URI)

# # Initialize the LLM
# llm = Ollama(model="mistral")

# def get_sales_response(query: str):
#     """
#     Runs a natural language query against the sales database using a LangChain SQL agent.
#     Handles output parsing errors automatically.
#     """
#     sql_agent = create_sql_agent(
#         llm=llm,
#         db=db,
#         verbose=False,
#         handle_parsing_errors=True  # ← key fix
#     )

#     # Run the query and return result
#     return sql_agent.invoke(query)

#     # Return only the text part (natural answer)
#     if isinstance(response, dict) and "output" in response:
#         return response["output"]
#     return str(response)




# # servers/sales_analyzer.py
# from langchain_community.agent_toolkits import create_sql_agent
# from langchain_community.utilities import SQLDatabase
# from langchain_community.llms import Ollama
# # from langchain_ollama import OllamaLLM

# def get_sales_response(query: str):
#     """
#     Connects to local PostgreSQL database and uses the Mistral LLM via Ollama
#     to interpret and answer natural language queries about sales data.
#     """
#     # Local LLM via Ollama
#     llm = Ollama(model="mistral")

#     # Local PostgreSQL connection
#     db = SQLDatabase.from_uri("postgresql+psycopg2://postgres:Password123@localhost:5432/smart_office")

#     # Create a LangChain SQL agent
#     sql_agent = create_sql_agent(llm=llm, db=db, verbose=False)

#     handle_parsing_errors=True

#     # Run the query and return result
#     return sql_agent.invoke(query)
