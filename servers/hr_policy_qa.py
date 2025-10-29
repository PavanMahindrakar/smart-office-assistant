# servers/hr_policy_qa.py
import os
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.prompts import ChatPromptTemplate
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.llms import Ollama



def get_hr_response(query: str):
    """
    Answers HR / policy-related queries using Chroma vector store + local LLM (Mistral).
    """

    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

    db_path = os.path.join(os.getcwd(), "chroma_db")
    vectorstore = Chroma(persist_directory=db_path, embedding_function=embeddings)

    llm = Ollama(model="mistral")

    # Build the retrieval chain manually (new API style)
    prompt = ChatPromptTemplate.from_template("""
    Use the following documents to answer the user's question.
    Be clear, concise, and include factual details.
    Context: {context}
    Question: {input}
    """)

    combine_chain = create_stuff_documents_chain(llm, prompt)
    retrieval_chain = create_retrieval_chain(vectorstore.as_retriever(), combine_chain)

    result = retrieval_chain.invoke({"input": query})
    return result["answer"] if "answer" in result else result

# def get_hr_response(query: str):
#     """
#     Answers HR / policy-related queries by retrieving relevant text chunks
#     from the local Chroma vector store and using the Mistral model via Ollama.
#     """

#     # Load embeddings model
#     embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

#     # Load the local vector DB (created earlier with prepare_all_docs_vector_db.py)
#     db_path = os.path.join(os.getcwd(), "chroma_db")
#     vectorstore = Chroma(persist_directory=db_path, embedding_function=embeddings)

#     # Initialize local LLM (Mistral via Ollama)
#     llm = Ollama(model="mistral")

#     # Build RetrievalQA chain
#     qa_chain = RetrievalQA.from_chain_type(
#         llm=llm,
#         retriever=vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 3}),
#         return_source_documents=True
#     )

#     # Run query
#     result = qa_chain.invoke(query)
#     answer = result["result"]
#     sources = [doc.metadata.get("source", "unknown") for doc in result["source_documents"]]
#     sources = list(set(sources))  # remove duplicates
#     return f"{answer}\n\n📚 Source(s): {', '.join(sources)}"
