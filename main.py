def generate_snowflake_sql_from_sttm(sttm_data):
    """
    Generates a Snowflake SQL INSERT INTO SELECT statement from a structured STTM definition.
    """
    source_table = sttm_data["source_table"]
    target_table = sttm_data["target_table"]
    mappings = sttm_data["mappings"]

    target_columns = []
    select_expressions = []

    for mapping in mappings:
        target_columns.append(mapping["target_column"])
        # The core logic: map source expression/transformation to target column
        select_expressions.append(f"    {mapping['source_expression']} AS {mapping['target_column']}")

    target_cols_str = ",\n".join(target_columns)
    select_exprs_str = ",\n".join(select_expressions)

    sql_template = f"""
INSERT INTO {target_table} (
{target_cols_str}
)
SELECT
{select_exprs_str}
FROM
    {source_table} AS SRC;
"""
    return sql_template.strip()

# --- STTM Definition (simulating a Source-to-Target Mapping document) ---
# This Python dictionary represents a simplified STTM. In a real-world scenario,
# this data might come from a YAML, JSON file, or a metadata repository.
# It defines how data from a 'source_table' should be transformed and loaded
# into a 'target_table' in Snowflake.
sttm_example = {
    "source_table": "RAW_DATA.CUSTOMERS_SRC",
    "target_table": "ANALYTICS.DIM_CUSTOMER",
    "mappings": [
        {
            "target_column": "CUSTOMER_KEY",
            "target_data_type": "VARCHAR(32)",
            "source_expression": "MD5(SRC.CUSTOMER_ID)", # Example transformation
            "description": "Unique surrogate key for customer"
        },
        {
            "target_column": "CUSTOMER_ID",
            "target_data_type": "VARCHAR(16)",
            "source_expression": "TRIM(SRC.CUSTOMER_ID)", # Example transformation
            "description": "Original customer identifier"
        },
        {
            "target_column": "FULL_NAME",
            "target_data_type": "VARCHAR(255)",
            "source_expression": "UPPER(SRC.FIRST_NAME || ' ' || SRC.LAST_NAME)", # Concatenation and case change
            "description": "Full name of the customer"
        },
        {
            "target_column": "EMAIL_ADDRESS",
            "target_data_type": "VARCHAR(255)",
            "source_expression": "LOWER(SRC.EMAIL)",
            "description": "Customer's email address"
        },
        {
            "target_column": "IS_ACTIVE",
            "target_data_type": "BOOLEAN",
            "source_expression": "CASE WHEN SRC.STATUS = 'ACTIVE' THEN TRUE ELSE FALSE END", # Conditional logic
            "description": "Indicates if the customer is active"
        },
        {
            "target_column": "LOAD_TIMESTAMP",
            "target_data_type": "TIMESTAMP_NTZ",
            "source_expression": "CURRENT_TIMESTAMP()", # System function for audit
            "description": "Timestamp when the record was loaded"
        }
    ]
}

# Generate the SQL based on the STTM definition
generated_sql = generate_snowflake_sql_from_sttm(sttm_example)

# Print the generated SQL to the console
print("--- Generated Snowflake SQL ---")
print(generated_sql)
