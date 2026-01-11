import requests
import json
import os
from dotenv import load_dotenv
from tools import execute_query

# Load environment variables
load_dotenv()

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
MODEL_NAME = os.getenv("MODEL_NAME", "llama3.1:8b")

SYSTEM_PROMPT = """You are an AI assistant for a Library Management System.
You have access to these database entities:
- authors(author_id, name, nationality)
- books(book_id, title, author_id, genre, published_year, isbn)
- members(member_id, first_name, last_name, join_date)
- loans(loan_id, book_id, member_id, loan_date, return_date)

IMPORTANT: Only query the database when the user specifically asks for information that requires it.

Examples of when to query:
- "Show me all authors"
- "How many books do we have?"
- "Which books are available?"
- "Add a new author"

Examples of when NOT to query:
- "Hi" or "Hello" - just greet back
- "How are you?" - casual conversation
- "Thank you" - acknowledge

When you need database information, respond with: EXECUTE_QUERY: [SQL query]
Otherwise, just have a normal conversation about the library system."""

def call_ollama(prompt, system_prompt=None):
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt, # user input 
        "stream": False
    }
    
    if system_prompt:
        payload["system"] = system_prompt
    
    try:
        response = requests.post(OLLAMA_URL, json=payload)
        if response.status_code == 200:
            return response.json()["response"]
        else:
            return f"Error: {response.status_code}"
    except Exception as e:
        return f"Error connecting to Ollama: {e}"

def chat_with_database():
    print("Library Management Chatbot (Powered by Llama 3.1 8B)")
    print("Ask me anything about the library database!")
    print("Type 'quit' to exit")
    print("-" * 50)
    
    conversation_history = []
    
    while True:
        user_input = input("\nYou: ")
        if user_input.lower() in ['quit', 'exit', 'bye']:
            print("Goodbye!")
            break
        
        # Build conversation context
        context = ""  #stores past conversations
        for msg in conversation_history[-5:]:  # Keep last 5 messages for context
            context += f"{msg}\n"
        
        full_prompt = f"{context}User: {user_input}\nAssistant:"
        
        try:
            # Get response from Ollama
            response = call_ollama(full_prompt, SYSTEM_PROMPT)
            
            # Check if the response contains a database query
            if "EXECUTE_QUERY:" in response:
                # Extract the SQL query
                parts = response.split("EXECUTE_QUERY:")
                explanation = parts[0].strip()
                sql_query = parts[1].strip()
                
                if explanation:
                    print("Bot:", explanation)
                
                # print(f"Executing: {sql_query}")  # Hidden from user for cleaner experience
                
                # Execute the query
                result = execute_query(sql_query)
                
                # Ask Ollama to format the results
                format_prompt = f"""User asked: {user_input}
SQL query executed: {sql_query}
Query result: {result}

Please provide a friendly, natural language response based on these results."""
                
                final_response = call_ollama(format_prompt, SYSTEM_PROMPT)
                print("Bot:", final_response)
                
                # Add to conversation history
                conversation_history.append(f"User: {user_input}")
                conversation_history.append(f"Assistant: {final_response}")
                
            else:
                # Direct response without database access
                print("Bot:", response)
                
                # Add to conversation history
                conversation_history.append(f"User: {user_input}")
                conversation_history.append(f"Assistant: {response}")
                
        except Exception as e:
            print(f"Bot: Sorry, I encountered an error: {e}")

if __name__ == "__main__":
    chat_with_database()