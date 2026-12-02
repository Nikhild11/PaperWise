import hashlib
import streamlit as st
from PyPDF2 import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import FAISS
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv


load_dotenv()


def get_pdf_text(pdf_doc):
    pdf_reader = PdfReader(pdf_doc)
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() or ""
    return text


def get_text_chunks(text):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    return text_splitter.split_text(text)


def get_vectorstore(text_chunks):
    embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")
    return FAISS.from_texts(texts=text_chunks, embedding=embeddings)


def get_conversation_chain(vectorstore):
    llm = ChatGoogleGenerativeAI(model="Gemini 3.1 Flash Lite", temperature=0.3)
    prompt_template = """Use the following pieces of context to answer the question at the end.
    If you don't know the answer, just say that you don't know, don't try to make up an answer.
    {context}
    Question: {input}
    Answer in Markdown:"""
    prompt = PromptTemplate(
        template=prompt_template,
        input_variables=["context", "input"]
    )
    return create_stuff_documents_chain(llm, prompt)


def user_input(user_question, vectorstore):
    chain = create_retrieval_chain(
        vectorstore.as_retriever(),
        get_conversation_chain(vectorstore)
    )
    response = chain.invoke({"input": user_question})
    st.write("Reply:", response["answer"])


def main():
    st.set_page_config(page_title="Ask your PDF")
    st.header("Ask your PDF")

    if "vectorstore" not in st.session_state:
        st.session_state.vectorstore = None
    if "processed_pdf_id" not in st.session_state:
        st.session_state.processed_pdf_id = None

    pdf_doc = st.file_uploader("Upload your PDF", type="pdf")

    if pdf_doc is not None:
        pdf_id = hashlib.sha256(pdf_doc.getvalue()).hexdigest()
        if pdf_id != st.session_state.processed_pdf_id:
            st.session_state.vectorstore = None

        if st.button("Process PDF"):
            try:
                with st.spinner("Extracting text and creating the FAISS index..."):
                    raw_text = get_pdf_text(pdf_doc)
                    if not raw_text.strip():
                        st.error("No readable text found in this PDF.")
                    else:
                        text_chunks = get_text_chunks(raw_text)
                        st.session_state.vectorstore = get_vectorstore(text_chunks)
                        st.session_state.processed_pdf_id = pdf_id
                        st.success(f"PDF processed: {len(text_chunks)} chunks indexed.")
            except Exception as e:
                st.error(f"PDF processing failed: {str(e)}")

    if st.session_state.vectorstore is not None:
        user_question = st.text_input("Ask a question about your PDF:")
        if st.button("Submit question") and user_question.strip():
            user_input(user_question, st.session_state.vectorstore)


if __name__ == "__main__":
    main()