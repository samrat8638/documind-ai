from mcp.server.fastmcp import FastMCP
import pandas as pd


mcp = FastMCP("Document Scanner")

@mcp.tool()
def read_excel(file_path: str) -> str:
    """Read an Excel file and return its data."""
    
    df = pd.read_excel(file_path)
    
    return df.to_json(orient="records")

@mcp.tool()
def get_columns(file_path: str) -> str:
    """Return all column names from an Excel file."""

    df = pd.read_excel(file_path)

    return str(df.columns.tolist())

@mcp.tool()
def calculate_sum(file_path: str, column: str) -> float:
    """Calculate the total of a numeric Excel column."""

    df = pd.read_excel(file_path)

    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found.")

    return float(df[column].sum())

@mcp.tool()
def calculate_average(file_path: str, column: str) -> float:
    """Calculate the average of a numeric Excel column."""

    df = pd.read_excel(file_path)

    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found.")

    return float(df[column].mean())



@mcp.tool()
def filter_data(
    file_path: str,
    column:str,
    operator:str,
    value:float
)->str:
    """Filter Excel rows using a comparison condition."""
    df = pd.read_excel(file_path)
    
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found.")
    
    if operator ==">":
        filtered_df = df[df[column] > value]
    elif operator == "<":
        filtered_df = df[df[column] < value]
    elif operator == "==":
        filtered_df = df[df[column] == value]
    else:
        raise ValueError("Unsupported operator.")
    
    return filtered_df.to_json(orient="records")




if __name__ == "__main__":
    mcp.run(transport="stdio")
   