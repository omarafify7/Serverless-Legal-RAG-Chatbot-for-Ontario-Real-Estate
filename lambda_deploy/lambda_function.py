import os
import json
import uuid
from openai import OpenAI
import boto3
from pinecone import Pinecone

# --- Retrieve Environment Variables ---
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX_NAME = "ontario-docs"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# --- Validate Required Environment Variables ---
if not PINECONE_API_KEY or not OPENAI_API_KEY:
    raise ValueError("Missing required environment variables: PINECONE_API_KEY and/or OPENAI_API_KEY")

# --- Initialize Clients Outside Handler for Reuse ---
pc = Pinecone(api_key=PINECONE_API_KEY)
index_docs = pc.Index("ontario-docs")
index_faqs = pc.Index("ontario-faqs")
client = OpenAI(api_key=OPENAI_API_KEY)

# --- Initialize S3 Client ---
s3 = boto3.client("s3")
BUCKET_NAME = "philerchatbot"
HISTORY_PREFIX = "ChatBot_History/"

# --- Retrieve Relevant Chunks from Pinecone ---
def retrieve_relevant_chunks_from_pinecone(query, top_k=5):
    try:
        response = client.embeddings.create(input=[query], model="text-embedding-3-small")
        query_embedding = response.data[0].embedding
        query_embedding = list(query_embedding)  # Convert to list for Pinecone
    except Exception as e:
        print(f"Error generating embedding for query: {e}")
        return []

    matches = []

    # Query ontario-docs index
    try:
        results_docs = index_docs.query(vector=query_embedding, top_k=top_k, include_metadata=True)
        for match in results_docs["matches"]:
            # For ontario-docs the metadata field is "text"
            if "text" in match["metadata"]:
                # Attach a new key to remember which type this is (if needed later)
                match["context"] = match["metadata"]["text"]
                matches.append(match)
            else:
                print("Warning: A match from ontario-docs did not have 'text' in metadata.")
    except Exception as e:
        print(f"Error querying ontario-docs index: {e}")

    # Query ontario-faqs index
    try:
        results_faqs = index_faqs.query(vector=query_embedding, top_k=top_k, include_metadata=True)
        for match in results_faqs["matches"]:
            # For ontario-faqs, the embedded question is in "question" and the answer is in "answer"
            if "answer" in match["metadata"]:
                match["context"] = match["metadata"]["answer"]
                matches.append(match)
            else:
                print("Warning: A match from ontario-faqs did not have 'answer' in metadata.")
    except Exception as e:
        print(f"Error querying ontario-faqs index: {e}")

    # Sort combined matches by score (assumes higher score = better match)
    sorted_matches = sorted(matches, key=lambda m: m.get("score", 0), reverse=True)
    best_matches = sorted_matches[:5]

    contexts = [match["context"] for match in best_matches]
    return contexts

# --- Generate Response Using OpenAI ---
def generate_response(prompt, chat_history=None):
    if chat_history is None:
        chat_history = [{"role": "system", "content": "You are a legal assistant specializing in real estate documents."}]
    
    relevant_chunks = retrieve_relevant_chunks_from_pinecone(prompt)
    context = "\n".join(relevant_chunks)
    
    chat_history.append({"role": "user", "content": prompt})
    chat_history.append({
        "role": "system",
        "content": f"Context: {context}\n\nMake sure to include citations for your response, including links where possible."
    })
    
    response = client.chat.completions.create(
        model="gpt-4-turbo",
        messages=chat_history
    )
    assistant_reply = response.choices[0].message.content.strip()
    chat_history.append({"role": "assistant", "content": assistant_reply})
    return assistant_reply, chat_history

# --- Chatbot Interface ---
def chatbot_interface(user_input, chat_history_state):
    if not user_input.strip():
        display_history = [msg for msg in chat_history_state if msg["role"] in ["user", "assistant"]]
        return display_history, chat_history_state
    
    reply, updated_chat_history = generate_response(user_input, chat_history_state)
    display_history = [msg for msg in updated_chat_history if msg["role"] in ["user", "assistant"]]
    return display_history, updated_chat_history

# --- Save Conversation History to S3 ---
def save_conversation_history(session_id, chat_history):
    history_lines = []
    for msg in chat_history:
        if msg["role"] == "user":
            history_lines.append("User: " + msg["content"])
        elif msg["role"] == "assistant":
            history_lines.append("\n\n\n\n\n\n-----------------------------------\nAssistant Reply: " + msg["content"])
        # Check for system messages that include the context (as added in generate_response)
        elif msg["role"] == "system" and msg["content"].startswith("Context:"):
            history_lines.append("\n\n\n\n\n\n-----------------------------------Context Sent to Model: " + msg["content"])
    conversation_text = "\n".join(history_lines)
    file_key = f"{HISTORY_PREFIX}{session_id}.txt"
    try:
        s3.put_object(Bucket=BUCKET_NAME, Key=file_key, Body=conversation_text)
        print(f"Successfully saved conversation history to s3://{BUCKET_NAME}/{file_key}")
    except Exception as e:
        print(f"Error saving conversation history to S3: {e}")


# --- Lambda Handler ---
def lambda_handler(event, context):
    try:
        raw_body = event.get("body", "{}")
        if isinstance(raw_body, str):
            body = json.loads(raw_body)
        elif isinstance(raw_body, dict):
            body = raw_body
        else:
            return {"statusCode": 400, "body": json.dumps({"error": "Body must be a string or dict."})}
        
        user_message = body.get("message", "")
        chat_history = body.get("chat_history", [
            {"role": "system", "content": "You are a legal assistant specializing in real estate documents. You will be answering to clients located in Ontario, Canada."}
        ])
        session_id = body.get("session_id", str(uuid.uuid4()))
        
        display_history, updated_chat_history = chatbot_interface(user_message, chat_history)
        
        assistant_reply = next((msg["content"] for msg in reversed(updated_chat_history) if msg["role"] == "assistant"), "")
        
        save_conversation_history(session_id, updated_chat_history)
        
        response_body = {
            "reply": assistant_reply,
            "chat_history": updated_chat_history,
            "session_id": session_id
        }
        
        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps(response_body)
        }
    except Exception as e:
        print(f"Error in lambda_handler: {e}")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": "Internal server error. Please try again later."})
        }

