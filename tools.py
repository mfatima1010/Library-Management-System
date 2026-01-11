import os
from dotenv import load_dotenv
from supabase import create_client, Client

# Load environment variables
load_dotenv()

# Supabase configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

def execute_query(query: str):
    """
    Execute any SQL query on Supabase database.
    
    Args:
        query (str): SQL query to execute (SELECT, INSERT, UPDATE, DELETE)
    
    Returns:
        dict: Query results for SELECT queries or success message for others
    """
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    try:
        result = supabase.rpc('execute_raw_sql', {'sql_query': query}).execute()
        
        if result.data:
            return result.data
        else:
            return {"status": "success", "message": "Query executed successfully"}
            
    except Exception as e:
        error_str = str(e)
        if 'success' in error_str and 'rows_affected' in error_str:
            return {"status": "success", "message": "Query executed successfully"}
        else:
            return {"error": str(e)}

if __name__ == "__main__":
    # Test the function with user input
    while True:
        user_query = input("\nEnter SQL query (or 'quit' to exit): ").strip()
        
        if user_query.lower() in ['quit', 'exit', 'q']:
            print("Goodbye!")
            break
            
        if not user_query:
            continue
            
        print(f"Executing: {user_query}")
        result = execute_query(user_query)
        print("Result:", result)