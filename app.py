import os
import io
import pandas as pd
from fastapi import FastAPI, UploadFile, File, HTTPException
from sqlalchemy import create_engine, text, inspect
import sqlite3
import json
import ollama

# --- Initializations ---
app = FastAPI()

# Configure Ollama model
OLLAMA_MODEL = "sql-specialist"

# Use a local SQLite database file
DATABASE_URL = "sqlite:///./mydata.db"
try:
    engine = create_engine(DATABASE_URL)
except Exception as e:
    raise RuntimeError(f"Could not connect to SQLite: {e}")

# --- Utility Functions ---

def get_table_schema(table_name: str) -> str:
    """Dynamically retrieves the schema for a given table from the SQLite database."""
    with engine.connect() as connection:
        inspector = inspect(engine)
        if not inspector.has_table(table_name):
            return ""
        
        columns = inspector.get_columns(table_name)
        schema_str = f"CREATE TABLE {table_name} (\n"
        schema_str += ",\n".join([f"  {col['name']} {col['type']}" for col in columns])
        schema_str += "\n);"
        return schema_str

def generate_ollama_sql_query(user_query: str, db_schema: str) -> str:
    """Generates a SQL query using the local Ollama model."""
    prompt = f"""
    ### Instruction:
    {user_query}
    
    ### Context:
    The table `uploaded_data` has the following schema:
    {db_schema}
    
    ### Response:
    """
    
    ollama_response = ollama.generate(
        model=OLLAMA_MODEL,
        prompt=prompt,
        options={
            "temperature": 0.1,
            "num_predict": 256,
        }
    )
    
    sql_query = ollama_response['response'].strip()
    
    return sql_query

def generate_insight(user_query: str, query_result: list) -> str:
    """Generates a human-readable summary of the query results using a simple, hardcoded response."""
    if not query_result:
        return "No data found for this query."
    
    # A simplified, hardcoded response since a second LLM is not to be used.
    result_str = json.dumps(query_result, indent=2)
    return f"Based on your query '{user_query}', here is the data:\n\n{result_str}"

# --- API Endpoints ---

@app.post("/upload-csv/")
async def upload_csv(file: UploadFile = File(...)):
    """
    Accepts a CSV file, parses it with Pandas, and stores it in a new SQLite table.
    """
    try:
        contents = await file.read()
        sio = io.StringIO(contents.decode('latin-1'))
        df = pd.read_csv(sio)
        df.columns = df.columns.str.replace(' ', '_')
        table_name = "uploaded_data"
        with engine.connect() as connection:
            df.to_sql(name=table_name, con=connection, if_exists='replace', index=False)
        return {"message": f"Successfully uploaded {file.filename} and created table '{table_name}'"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An internal error occurred: {e}")

@app.post("/query/")
async def handle_ollama_query(user_query: str):
    """
    Translates a natural language question into a SQLite query using Ollama,
    executes it, and returns the results.
    """
    table_name = "uploaded_data"
    with engine.connect() as connection:
        if not inspect(engine).has_table(table_name):
            raise HTTPException(status_code=404, detail=f"No data table found. Please upload a CSV file first.")
    
    schema_str = get_table_schema(table_name)
    
    try:
        generated_sql = generate_ollama_sql_query(user_query, schema_str)
        with engine.connect() as connection:
            result = connection.execute(text(generated_sql)).fetchall()
        
        # This will now use the simplified insight function
        insight_summary = generate_insight(user_query, [row._asdict() for row in result])
        
        return {"status": "success", "query": generated_sql, "results": [row._asdict() for row in result], "insight": insight_summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed. Error: {e}. Generated SQL: {generated_sql}")