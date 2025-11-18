import os
import logging
from pinecone import Pinecone
import openai
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate

# --- Load Environment Variables ---
load_dotenv()

# --- Configuration ---
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "legal-docs")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# --- Initialize LangChain Components ---
embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
llm = ChatOpenAI(
    openai_api_key=OPENAI_API_KEY,
    model_name="gpt-4-turbo-preview",
    temperature=0.7
)

# --- Initialize Pinecone ---
pc = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index(PINECONE_INDEX_NAME)

# --- Set Up Logging ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Custom Prompt Template ---
CUSTOM_TEMPLATE = """You are a helpful AI assistant specializing in real estate closings and refinancing. 
Use the following pieces of context to answer the question at the end. If you don't know the answer, just say that you don't know, don't try to make up an answer.

Context:
{context}

Question: {question}

Answer:"""

# --- Query Function ---
def query_pinecone(question, k=3):
    """
    Queries the Pinecone database with a user's question to retrieve relevant context and generate a response.

    Args:
        question (str): The user's question to search for in the database.
        k (int): The number of similar vectors (context chunks) to retrieve. Defaults to 3.

    Returns:
        dict: A dictionary containing the answer and relevant contexts.

    Raises:
        ValueError: If the question is empty or consists only of whitespace.
    """
    # Validate input
    if not question.strip():
        logger.error("Question provided was empty.")
        raise ValueError("Question cannot be empty.")

    try:
        # Initialize vector store
        vectorstore = PineconeVectorStore(
            index=index,
            embedding=embeddings,
            text_key="text"
        )

        # Create prompt template
        prompt = PromptTemplate(
            template=CUSTOM_TEMPLATE,
            input_variables=["context", "question"]
        )

        # Create retrieval chain
        chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=vectorstore.as_retriever(search_kwargs={"k": k}),
            chain_type_kwargs={"prompt": prompt},
            return_source_documents=True
        )

        # Get response
        result = chain.invoke({"query": question})
        
        # Extract contexts from source documents
        contexts = [doc.page_content for doc in result["source_documents"]]
        
        return {
            "answer": result["result"],
            "contexts": contexts
        }

    except Exception as e:
        logger.error(f"Error in query_pinecone: {e}")
        return {
            "answer": "I apologize, but I encountered an error while processing your question. Please try again later.",
            "contexts": []
        }

# --- Example Usage ---
if __name__ == "__main__":
    sample_question = "What are the key considerations in real estate closings?"
    result = query_pinecone(sample_question, k=3)
    print(f"Answer: {result['answer']}\n")
    print("Contexts:")
    for i, context in enumerate(result['contexts'], 1):
        print(f"\nContext {i}:\n{context}")
