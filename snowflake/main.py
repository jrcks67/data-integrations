from openai import OpenAI
import snowflake.connector 
import pandas as pd
from getpass import getpass
import os 
from fastapi import FastAPI
from fastapi.responses import StreamingResponse

# Set your OpenAI API key 

os.environ["OPENAI_API_KEY"] = getpass(f"enter open ai api key"):

# Snowflake connection parameters
"""
UI flow should be as follows 
1. Ask the user for the following details 
    1. username
    2. password 
    3. account 
    4. warehouse
2. After connection:
    1. Fetch and display list of available databases (let the user select one)
    2. Then fetch and select schemas for the selected databases 
    3. Then proceed to fetch tables/columns (for metadata or query generation)
"""

sf_params = {
    "user": "",
    "password": "",
    "account": "",
    "warehouse": "",
    "database": "",
}
# database and shema can be fetched directly from snowflake 

# 1. Connect with these base credentials
# 2. Fetch list of databases: "SHOW DATABASES;"
# 3. User selects a database → update sf_params["database"]
# 4. Fetch list of schemas from that database
# 5. User selects a schema → update sf_params["schema"]

def fetch_schema(database):
    """Fetch all schema names for a given snowflake database"""
    conn = snowflake.connector.connect()
    try:
        cursor = conn.cursor()
        query =f"""
        Select schema_name
        FROM {database}.INFORMATION_SCHEMA.SCHEMATA
        ORDER BY schema_name
        """
        cursor.execute(query)
        schemas = [row[0] for row in cursor.fetchall()]
        return schemas 
    finally:
        conn.close()


# # fetching databases
# def fetch_databases():
#     """ Fetch all databases from snowflake"""
#     conn = snowflake.connector.connect(**sf_params)
#     try:
#         cursor = conn.cursor()
#         cursor.execute("SHOW DATABASES")
#         return [row[1] for row in cursor.fetchall()]    
#     finally:
#         conn.close()

# # fetch all schemas
# def fetch_schemas_for_database(database):
#     """Fetch all schemas for a given database"""
#     conn = snowflake.connector.connect(**sf_params)
#     try:
#         cursor = conn.cursor()
#         cursor.execute(f"SELECT schema_name FROM {database}.INFORMATION_SCHEMA.SCHEMATA")
#         return [row[0] for row in cursor.fetchall()]
#     finally:
#         conn.close()


# def fetch_metadata_multiple(db_schema_pairs):
#     """Fetch metadata for multiple (database, schema) pairs."""
#     conn = snowflake.connector.connect(**sf_params)
#     try:
#         cursor = conn.cursor()
#         all_metadata = ""

#         for db, schema in db_schema_pairs:
#             query = f"""
#             SELECT table_name, column_name, data_type
#             FROM {db}.INFORMATION_SCHEMA.COLUMNS
#             WHERE table_schema = '{schema}'
#             ORDER BY table_name, ordinal_position
#             """
#             cursor.execute(query)
#             rows = cursor.fetchall()

#             metadata = {}
#             for table_name, column_name, data_type in rows:
#                 full_table_name = f"{db}.{schema}.{table_name}"
#                 if full_table_name not in metadata:
#                     metadata[full_table_name] = []
#                 metadata[full_table_name].append(f"{column_name} ({data_type})")

#             for full_table, columns in metadata.items():
#                 all_metadata += f"Table: {full_table}\nColumns: {', '.join(columns)}\n\n"

#         return all_metadata.strip()
#     finally:
#         conn.close()

"""
| Step | What to do                                                                      |
| ---- | ------------------------------------------------------------------------------- |
| ✅ 1  | Ask user for credentials (user, pwd, account, warehouse)                        |
| ✅ 2  | Fetch and show available databases (`SHOW DATABASES`)                           |
| ✅ 3  | User selects one or more databases                                              |
| ✅ 4  | For each, fetch schemas (`SELECT schema_name FROM INFORMATION_SCHEMA.SCHEMATA`) |
| ✅ 5  | User selects one or more schemas per DB                                         |
| ✅ 6  | Fetch metadata from all (db, schema) pairs and combine                          |
| ✅ 7  | Use this to generate accurate SQL via GPT                                       |
"""


def ai_client():
    return OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def generate_sql(prompt, schema_metadata):
    """Generate SQL query"""
    client = ai_client()

    sql_generation_prompt = f"""
You are a SQL expert. Given the following database schema: 
{schema_metadata}
Generate a SQL query for {prompt}
"""
    response = client.responses.create(
        model="gpt-4o",
        input=sql_generation_prompt,
    )
    return response.output_text

def execute_snowflake_query(sql_query):
    """Execute the generate SQL query on snowflake"""
    conn = snowflake.connector.connect(**sf_params)
    try:
        cursor = conn.cursor()
        cursor.execute(sql_query)
        result = cursor.fetchall()
        return result
    finally:
        conn.close()

def fetch_schema_metadata(database,chema )

def main():
# Sample user prompt
    user_prompt = "Show me the top 10 customers by revenue last quarter"
    
    # Sample schema metadata (this should be dynamically fetched from Snowflake)
    schema_metadata = """
    Table: customers
    Columns: customer_id (INT), name (VARCHAR), email (VARCHAR)

    Table: orders
    Columns: order_id (INT), customer_id (INT), total_amount (DECIMAL), order_date (DATE)
    """

    # Generate SQL query
    sql_query = generate_sql(user_prompt, schema_metadata)
    print(f"Generated SQL Query: {sql_query}")

    # Execute the query and fetch results
    results = execute_snowflake_query(sql_query)
    df = pd.DataFrame(results, columns=['customer_id', 'revenue'])
    print(df)

if __name__ == "__main__":
    main()