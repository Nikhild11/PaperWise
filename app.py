import streamlit as st
from PyPDF2 import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
import os

from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv

load_dotenv()

def get_pdf_text(pdf_doc):
    pdf_reader = PdfReader(pdf_doc)
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text()
    return text 

def get_text_chunks(text):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    chunks = text_splitter.split_text(text)
    return chunks

def get_vectorstore(text_chunks):
    embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-2")
    vectorstore = FAISS.from_texts(texts=text_chunks, embedding=embeddings)
    vectorstore.save_local("FAISS_index")

def get_conversation_chain(vectorstore):
    llm = ChatGoogleGenerativeAI(model="gemini-embedding-2", temperature=0.3)
    prompt_template = """Use the following pieces of context to answer the question at the end. 
    If you don't know the answer, just say that you don't know, don't try to make up an answer. 
    {context}
    Question: {input}
    Answer in Markdown:"""
    PROMPT = PromptTemplate(template=prompt_template, input_variables=["context", "input"])
    return create_stuff_documents_chain(llm, PROMPT)
def user_input(user_question):
    embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-2")
    new_db=FAISS.load_local("FAISS_index", embeddings)
    chain = create_retrieval_chain(new_db.as_retriever(), get_conversation_chain(new_db))
    response = chain.invoke({"input": user_question})
    st.write("Reply: ", response["answer"])

def main():
    st.set_page_config(page_title="Ask your PDF")
    st.header("Ask your PDF 💬")
    user_question = st.text_input("Ask a question about your PDF:")
    if user_question:
        user_input(user_question)
    pdf_doc = st.file_uploader("Upload your PDF", type="pdf")
    if pdf_doc is not None:
        with st.spinner("Extracting text from PDF..."):
            raw_text = get_pdf_text(pdf_doc)
            text_chunks = get_text_chunks(raw_text)
            get_vectorstore(text_chunks)
            st.success("PDF processed and vector store created!")

if __name__ == '__main__':
    main()