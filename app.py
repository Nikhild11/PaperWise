from dotenv import load_dotenv
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from PyPDF2 import PdfReader

from ui import render_app

load_dotenv()


def get_pdf_text(pdf_doc):
    pdf_reader = PdfReader(pdf_doc)
    return "\n".join(page.extract_text() or "" for page in pdf_reader.pages)


def get_text_chunks(text):
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    return splitter.split_text(text)


def get_vectorstore(text_chunks):
    embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-2")
    vectorstore = FAISS.from_texts(texts=text_chunks, embedding=embeddings)
    vectorstore.save_local("FAISS_index")
    return vectorstore


def get_conversation_chain(vectorstore):
    llm = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite", temperature=0.3)
    prompt = PromptTemplate.from_template(
        """Use only the provided PDF context to answer. If the answer is not in the context, say you don't know based on this PDF.

Context:
{context}

Question: {input}

Answer in Markdown:"""
    )
    return create_stuff_documents_chain(llm, prompt)


def answer_question(question, vectorstore):
    chain = create_retrieval_chain(
        vectorstore.as_retriever(search_kwargs={"k": 4}),
        get_conversation_chain(vectorstore),
    )
    return chain.invoke({"input": question})["answer"]


def main():
    render_app(
        get_pdf_text=get_pdf_text,
        get_text_chunks=get_text_chunks,
        get_vectorstore=get_vectorstore,
        answer_question=answer_question,
    )


if __name__ == "__main__":
    main()