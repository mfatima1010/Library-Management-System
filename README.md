# Library Management Chatbot

A conversational AI assistant for managing library operations, powered by Ollama's Llama 3.1 8B model and connected to a Supabase database.

## Features

- Natural language interaction with library database
- Query authors, books, members, and loans
- Add new records through conversation
- Local AI processing with Ollama
- Secure database operations with Supabase

## Setup

### Prerequisites

- Python 3.8+
- [Ollama](https://ollama.ai/) installed with Llama 3.1 8B model
- Supabase account and project

### Installation

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd library-management-chatbot
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` with your actual credentials:
   - `SUPABASE_URL`: Your Supabase project URL
   - `SUPABASE_KEY`: Your Supabase anon/public key

5. **Set up Ollama:**
   ```bash
   ollama pull llama3.1:8b
   ollama serve  # If not already running
   ```

6. **Set up database function in Supabase:**
   Run this SQL in your Supabase SQL editor:
   ```sql
   CREATE OR REPLACE FUNCTION execute_raw_sql(sql_query text)
   RETURNS json
   LANGUAGE plpgsql
   SECURITY DEFINER
   AS $$
   DECLARE
       result json;
       rec record;
       results json[] := '{}';
       row_count integer;
   BEGIN
       IF UPPER(TRIM(sql_query)) LIKE 'SELECT%' THEN
           FOR rec IN EXECUTE sql_query LOOP
               results := array_append(results, row_to_json(rec));
           END LOOP;
           RETURN array_to_json(results);
       ELSE
           EXECUTE sql_query;
           GET DIAGNOSTICS row_count = ROW_COUNT;
           RETURN json_build_object(
               'status', 'success', 
               'message', 'Query executed successfully',
               'rows_affected', row_count
           );
       END IF;
   EXCEPTION
       WHEN OTHERS THEN
           RETURN json_build_object('error', SQLERRM);
   END;
   $$;
   ```

## Usage

Run the chatbot:
```bash
python chatbot.py
```

### Example Conversations

- "What authors do you have?"
- "How many books are in the library?"
- "Add a new author named Stephen King from America"
- "Which books are currently on loan?"

## Database Schema

- `authors(author_id, name, nationality)`
- `books(book_id, title, author_id, genre, published_year, isbn)`
- `members(member_id, first_name, last_name, join_date)`
- `loans(loan_id, book_id, member_id, loan_date, return_date)`

## Files

- `chatbot.py` - Main chatbot application
- `tools.py` - Database connection and query execution
- `requirements.txt` - Python dependencies
- `.env.example` - Environment variables template

## Security

- All API keys and database credentials are stored in `.env` file
- `.env` is excluded from version control via `.gitignore`
- Use `.env.example` as a template for setting up your environment