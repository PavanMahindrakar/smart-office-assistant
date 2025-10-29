# app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
from servers.sales_analyzer import get_sales_response
from servers.hr_policy_qa import get_hr_response
from servers.content_generator import generate_content
import re

# --- Streamlit App Setup ---
st.set_page_config(page_title="Smart Office Assistant", layout="wide")

st.sidebar.title("🧠 Smart Office Assistant")
app_mode = st.sidebar.radio(
    "Choose an Assistant:",
    ["Sales Dashboard", "HR Policy Q&A", "Content Generator"]
)
st.sidebar.info("This dashboard is connected to the company's PostgreSQL database.")
st.sidebar.markdown("---")

st.title(app_mode)

# --- Database Connection ---
DB_URI = "postgresql+psycopg2://postgres:Password123@localhost:5432/smart_office"
engine = create_engine(DB_URI)

# =====================================================================
# 🧾 SALES DASHBOARD
# =====================================================================
if app_mode == "Sales Dashboard":
    st.subheader("📊 Sales Performance Dashboard")

    # --- Load Data from DB ---
    try:
        df = pd.read_sql("SELECT * FROM sales_data;", engine)
    except Exception as e:
        st.error(f"Error connecting to DB: {e}")
        df = pd.DataFrame()

    # --- Dashboard Metrics ---
    if not df.empty:
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Revenue", f"₹{df['sales_amount'].sum():,.0f}")
        col2.metric("Average Sale", f"₹{df['sales_amount'].mean():,.0f}")
        col3.metric("Records", len(df))

        st.markdown("### 📈 Revenue by Quarter")
        quarterly = df.groupby("quarter")["sales_amount"].sum().reset_index()
        st.bar_chart(quarterly, x="quarter", y="sales_amount", use_container_width=True)

    # =================================================================
    # 🔍 Natural Language Query
    # =================================================================
    st.markdown("---")
    st.subheader("🔍 Natural Language Query")

    nlq = st.text_input("Ask about sales data:")
    if st.button("Generate Answer (Sales)"):
        if nlq.strip():
            with st.spinner("🤖 Thinking... generating your answer..."):
                res = get_sales_response(nlq)

                if isinstance(res, str):
                    # ✅ Try to extract quarter & numeric patterns
                    pattern = r"(Q\d)\s*[-–—]?\s*([\d,\.]*)"
                    matches = re.findall(pattern, res)

                    st.markdown("### 🧾 Results")

                    if matches:
                        for quarter, value in matches:
                            value = value.strip()
                            if value and re.match(r"^\d+(\.\d+)?$", value.replace(",", "")):
                                try:
                                    clean_val = value.replace(",", "")
                                    st.success(f"📊 **{quarter}** → ₹{float(clean_val):,.2f}")
                                except ValueError:
                                    st.info(f"📘 **{quarter}** → {value}")
                            else:
                                st.warning(f"💡 **{quarter}** → Lowest revenue quarter (no numeric data provided)")
                    else:
                        # 🧠 If no pattern found, show natural text in an answer card
                        st.markdown("""
                            <div style="
                                padding: 15px;
                                background-color: #f0f2f6;
                                border-radius: 10px;
                                margin-top: 10px;
                                border-left: 5px solid #4B8BF5;">
                                <b>🧠 Answer:</b><br>
                                {}
                            </div>
                        """.format(res), unsafe_allow_html=True)
                else:
                    st.write(res)
        else:
            st.warning("⚠️ Please enter a question first.")

# =====================================================================
# 🏢 HR POLICY Q&A
# =====================================================================
elif app_mode == "HR Policy Q&A":
    st.subheader("🏢 Ask about Company Policies")
    q = st.text_input("Enter your question:")
    if st.button("Get Answer"):
        if q.strip():
            with st.spinner("🔎 Searching policies..."):
                res = get_hr_response(q)
                st.markdown("### 🧾 Answer")
                st.write(res)
        else:
            st.warning("⚠️ Enter a question first.")

# =====================================================================
# 📝 CONTENT GENERATOR
# =====================================================================
elif app_mode == "Content Generator":
    st.subheader("📝 Generate Content or Emails")
    prompt = st.text_area("Enter instruction for content:")
    if st.button("Generate Content"):
        if prompt.strip():
            with st.spinner("✍️ Generating content..."):
                res = generate_content(prompt)
                st.markdown("### 🧾 Generated Content")
                st.write(res)
        else:
            st.warning("⚠️ Enter instructions first.")












# # app.py
# import streamlit as st
# import pandas as pd
# import matplotlib.pyplot as plt
# from sqlalchemy import create_engine
# from servers.sales_analyzer import get_sales_response
# from servers.hr_policy_qa import get_hr_response
# from servers.content_generator import generate_content
# import os
# import re

# # --- Streamlit App Setup ---
# st.set_page_config(page_title="Smart Office Assistant", layout="wide")

# st.sidebar.title("🧠 Smart Office Assistant")
# app_mode = st.sidebar.radio("Choose an Assistant:", ["Sales Dashboard", "HR Policy Q&A", "Content Generator"])
# st.sidebar.info("This dashboard is connected to the company's PostgreSQL database.")
# st.sidebar.markdown("---")

# st.title(app_mode)

# # --- Database Connection ---
# DB_URI = "postgresql+psycopg2://postgres:Password123@localhost:5432/smart_office"
# engine = create_engine(DB_URI)

# # =====================================================================
# # 🧾 SALES DASHBOARD
# # =====================================================================
# if app_mode == "Sales Dashboard":
#     st.subheader("📊 Sales Performance Dashboard")
#     try:
#         df = pd.read_sql("SELECT * FROM sales_data;", engine)
#     except Exception as e:
#         st.error(f"Error connecting to DB: {e}")
#         df = pd.DataFrame()

#     if not df.empty:
#         col1, col2, col3 = st.columns(3)
#         col1.metric("Total Revenue", f"₹{df['sales_amount'].sum():,.0f}")
#         col2.metric("Average Sale", f"₹{df['sales_amount'].mean():,.0f}")
#         col3.metric("Records", len(df))

#         st.subheader("Revenue by Quarter")
#         quarterly = df.groupby("quarter")["sales_amount"].sum().reset_index()
#         st.bar_chart(quarterly, x="quarter", y="sales_amount", use_container_width=True)

#     # --- Natural Language Query Section ---
#     st.subheader("🔍 Natural Language Query")
#     nlq = st.text_input("Ask about sales data:")
#     if st.button("Generate Answer (Sales)"):
#         if nlq.strip():
#             with st.spinner("Generating answer..."):
#                 res = get_sales_response(nlq)

#                 if isinstance(res, str):
#                     # Try to extract Quarter + Value pairs (like Q1 - 45000)
#                     pattern = r"(Q\d)\s*[-–—]?\s*([\d,\.]*)"
#                     matches = re.findall(pattern, res)

#                     if matches:
#                         st.markdown("#### 🧾 Extracted Results")
#                         for quarter, value in matches:
#                             value = value.strip()
#                             if value and re.match(r"^\d+(\.\d+)?$", value.replace(",", "")):
#                                 try:
#                                     clean_val = value.replace(",", "")
#                                     st.markdown(f"- **{quarter}** → ₹{float(clean_val):,.2f}")
#                                 except ValueError:
#                                     st.markdown(f"- **{quarter}** → {value}")
#                             else:
#                                 # No numeric value — text only
#                                 st.markdown(f"- **{quarter}** → (no numeric data found)")
#                     else:
#                         # Just show natural answer if pattern not found
#                         st.markdown(f"🧠 {res}")
#                 else:
#                     st.write(res)
#         else:
#             st.warning("Enter a question first.")

# # =====================================================================
# # 🏢 HR POLICY Q&A
# # =====================================================================
# elif app_mode == "HR Policy Q&A":
#     st.subheader("🏢 Ask about Company Policies")
#     q = st.text_input("Enter your question:")
#     if st.button("Get Answer"):
#         if q.strip():
#             with st.spinner("Searching policies..."):
#                 res = get_hr_response(q)
#                 st.write(res)
#         else:
#             st.warning("Enter a question first.")

# # =====================================================================
# # 📝 CONTENT GENERATOR
# # =====================================================================
# elif app_mode == "Content Generator":
#     st.subheader("📝 Generate Content or Emails")
#     prompt = st.text_area("Enter instruction for content:")
#     if st.button("Generate Content"):
#         if prompt.strip():
#             with st.spinner("Generating content..."):
#                 res = generate_content(prompt)
#                 st.write(res)
#         else:
#             st.warning("Enter instructions first.")



# # app.py
# import streamlit as st
# import pandas as pd
# import matplotlib.pyplot as plt
# from sqlalchemy import create_engine
# from servers.sales_analyzer import get_sales_response
# from servers.hr_policy_qa import get_hr_response
# from servers.content_generator import generate_content
# import os
# import re

# st.set_page_config(page_title="Smart Office Assistant", layout="wide")

# st.sidebar.title("🧠 Smart Office Assistant")
# app_mode = st.sidebar.radio("Choose an Assistant:", ["Sales Dashboard", "HR Policy Q&A", "Content Generator"])
# st.sidebar.info("This dashboard is connected to the company's PostgreSQL database.")

# st.sidebar.markdown("---")

# st.title(app_mode)

# # DB connection (adjust password if needed)
# DB_URI = "postgresql+psycopg2://postgres:Password123@localhost:5432/smart_office"
# engine = create_engine(DB_URI)

# if app_mode == "Sales Dashboard":
#     st.subheader("📊 Sales Performance Dashboard")
#     try:
#         df = pd.read_sql("SELECT * FROM sales_data;", engine)
#     except Exception as e:
#         st.error(f"Error connecting to DB: {e}")
#         df = pd.DataFrame()

#     if not df.empty:
#         col1, col2, col3 = st.columns(3)
#         col1.metric("Total Revenue", f"₹{df['sales_amount'].sum():,.0f}")
#         col2.metric("Average Sale", f"₹{df['sales_amount'].mean():,.0f}")
#         col3.metric("Records", len(df))

#         st.subheader("Revenue by Quarter")
#         # st.subheader("Revenue by Quarter")
#         quarterly = df.groupby("quarter")["sales_amount"].sum().reset_index()
#         st.bar_chart(quarterly, x="quarter", y="sales_amount", use_container_width=True)


#     st.subheader("🔍 Natural Language Query")
#     nlq = st.text_input("Ask about sales data:")
#     if st.button("Generate Answer (Sales)"):
#         if nlq.strip():
#             with st.spinner("Generating answer..."):
#                 res = get_sales_response(nlq)
#                 # Format result nicely
#                 if isinstance(res, str):
#                     # Try to extract Quarter values
#                     pattern = r"(Q\d)\s*[-–—]?\s*([\d,\.]+)"
#                     matches = re.findall(pattern, res)
#                     if matches:
#                         st.markdown("#### 🧾 Average Sales per Quarter")
#                         for quarter, value in matches:
#                             st.markdown(f"- **{quarter}** → ₹{float(value.replace(',','')):,.2f}")
#                     else:
#                         st.write(res)
#                 else:
#                     st.write(res)
#         else:
#             st.warning("Enter a question first.")

# elif app_mode == "HR Policy Q&A":
#     st.subheader("🏢 Ask about Company Policies")
#     q = st.text_input("Enter your question:")
#     if st.button("Get Answer"):
#         if q.strip():
#             with st.spinner("Searching policies..."):
#                 res = get_hr_response(q)
#                 st.write(res)
#         else:
#             st.warning("Enter a question first.")

# elif app_mode == "Content Generator":
#     st.subheader("📝 Generate Content or Emails")
#     prompt = st.text_area("Enter instruction for content:")
#     if st.button("Generate Content"):
#         if prompt.strip():
#             with st.spinner("Generating content..."):
#                 res = generate_content(prompt)
#                 st.write(res)
#         else:
#             st.warning("Enter instructions first.")











# # app.py
# import streamlit as st
# import pandas as pd
# import matplotlib.pyplot as plt
# from sqlalchemy import create_engine
# from servers.sales_analyzer import get_sales_response
# from servers.hr_policy_qa import get_hr_response
# from servers.content_generator import generate_content
# import os

# st.set_page_config(page_title="Smart Office Assistant", layout="wide")

# st.sidebar.title("🧠 Smart Office Assistant")
# app_mode = st.sidebar.radio("App Selection", ["Sales Dashboard", "HR Policy Q&A", "Content Generator"])

# st.sidebar.markdown("---")
# st.sidebar.subheader("📅 Global Date Range (not used for demo)")
# start_date = st.sidebar.date_input("Start Date", value=None)
# end_date = st.sidebar.date_input("End Date", value=None)

# st.sidebar.markdown("---")
# st.sidebar.subheader("⚙️ Settings")
# model_name = st.sidebar.selectbox("Model", ["Mistral (Ollama)"])

# st.title(app_mode)

# # DB connection (adjust password if needed)
# DB_URI = "postgresql+psycopg2://postgres:Password123@localhost:5432/smart_office"
# engine = create_engine(DB_URI)

# if app_mode == "Sales Dashboard":
#     st.subheader("📊 Sales Performance Dashboard")
#     try:
#         df = pd.read_sql("SELECT * FROM sales_data;", engine)
#     except Exception as e:
#         st.error(f"Error connecting to DB: {e}")
#         df = pd.DataFrame()

#     if not df.empty:
#         col1, col2, col3 = st.columns(3)
#         col1.metric("Total Revenue", f"₹{df['sales_amount'].sum():,.0f}")
#         col2.metric("Average Sale", f"₹{df['sales_amount'].mean():,.0f}")
#         col3.metric("Records", len(df))

#         st.subheader("Revenue by Quarter")
#         fig, ax = plt.subplots()
#         df.groupby("quarter")["sales_amount"].sum().plot(kind="bar", ax=ax)
#         st.pyplot(fig)

#     st.subheader("🔍 Natural Language Query")
#     nlq = st.text_input("Ask about sales data:")
#     if st.button("Generate Answer (Sales)"):
#         if nlq.strip():
#             with st.spinner("Generating answer..."):
#                 res = get_sales_response(nlq)
#                 st.write(res)
#         else:
#             st.warning("Enter a question first.")

# elif app_mode == "HR Policy Q&A":
#     st.subheader("🏢 Ask about Company Policies")
#     q = st.text_input("Enter your question:")
#     if st.button("Get Answer"):
#         if q.strip():
#             with st.spinner("Searching policies..."):
#                 res = get_hr_response(q)
#                 st.write(res)
#         else:
#             st.warning("Enter a question first.")

# elif app_mode == "Content Generator":
#     st.subheader("📝 Generate Content or Emails")
#     prompt = st.text_area("Enter instruction for content:")
#     if st.button("Generate Content"):
#         if prompt.strip():
#             with st.spinner("Generating content..."):
#                 res = generate_content(prompt)
#                 st.write(res)
#         else:
#             st.warning("Enter instructions first.")
