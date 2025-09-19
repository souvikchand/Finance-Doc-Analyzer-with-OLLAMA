import pandas as pd
import ollama
import pytesseract
from pdf2image import convert_from_path
import re

pytesseract.pytesseract.tesseract_cmd = r"D:\Programs\Tesseract-OCR\tesseract.exe"

def clean_camelot_table(df):
    df = df.copy()
    df.columns = df.iloc[0]
    df = df.drop(0).reset_index(drop=True)
    df = df.loc[:, df.columns.notna()]
    df = df.loc[:, df.columns != ""]
    df = df.replace(r'^\s*$', pd.NA, regex=True)
    return df



def ask_dataframe(df, query, model="llama3.2:1b"):  #any model u like
    context = df.head(20).to_string()  # keep context small
    prompt = f"""
    You are a financial assistant. Answer questions using only the provided data.

    Data:
    {context}

    Question: {query}
    """

    response = ollama.chat(model=model, messages=[{"role": "user", "content": prompt}])
    return response["message"]["content"]

def test_model():
    response = ollama.chat(model="smollm:360m", messages=[{"role": "user", "content": "Hello, how are you?"}])
    return response["message"]["content"]

#out= test_model()
#print(out)---- #I'm doing well. How about you?

def ocr_pdf_to_table(pdf_path, dpi=300):
    """
    Convert PDF pages to images, run OCR with pytesseract,
    and return a list of DataFrames (one per page).
    """
    dfs = []
    #pdf_bytes = uploaded_file.read()
    pages = convert_from_path(pdf_path, 
                              dpi=dpi, 
                              poppler_path=r"D:\Programs\poppler-xx\poppler-25.07.0\Library\bin")

    for page_num, page in enumerate(pages, start=1):
        text = pytesseract.image_to_string(page, lang="eng")

        rows = []
        for line in text.split("\n"):
            # Clean extra spaces
            line = line.strip()
            if not line:
                continue

            # Split by multiple spaces or tabs (basic heuristic)
            parts = re.split(r"\s{2,}|\t", line)
            rows.append(parts)

        if rows:
            df = pd.DataFrame(rows)
            dfs.append(df)

    return dfs


"""
pdf_path = "D:\Python--envs\Finance_doc\sample4 Revenue-sheet.pdf"
dfs = ocr_pdf_to_table(pdf_path)

print(f"Extracted {len(dfs)} pages")
#print(f"number of tables {len(dfs)}")
if dfs:
    print(dfs[-1])
"""

def get_metric(df: pd.DataFrame, metric_keywords: list, year: str = None):
    """
    Search a financial table (df) for rows matching keywords 
    and return the value for the requested year if available.
    
    Args:
        df: Pandas DataFrame containing the table
        metric_keywords: list of possible keywords, e.g. ["net profit", "profit after tax"]
        year: column name (string) like "2024" or "2025"
        
    Returns:
        dict with { "metric": keyword, "year": year, "value": found_value } or None
    """
    # Normalize text
    df_clean = df.copy()
    df_clean.columns = df_clean.columns.astype(str)
    df_clean = df_clean.applymap(lambda x: str(x).lower() if pd.notna(x) else "")

    # Search for a row that contains any of the keywords
    for idx, row in df_clean.iterrows():
        row_text = " ".join(row.astype(str))
        for kw in metric_keywords:
            if kw.lower() in row_text:
                if year and year in df_clean.columns:
                    value = df.loc[idx, year]  # return original value (not lowercased)
                    return {"metric": kw, "year": year, "value": value}
                else:
                    return {"metric": kw, "row": df.loc[idx].to_dict()}

    return None

def ask_dataframe2(df, query, model="llama3.2:1b"):
    """
    I was trying to make a more structured approach:
    1. If query mentions specific metrics (like revenue, profit), use get_metric()
    2. Otherwise, ask the LLM as before.
    """
    query_lower = query.lower()

    # Step A: If query mentions specific metrics, use get_metric()
    if "revenue" in query_lower:
        return get_metric(df, ["revenue", "income"], year="2024")
    elif "profit" in query_lower:
        return get_metric(df, ["net profit", "profit after tax"], year="2024")
    elif "cash flow" in query_lower:
        return get_metric(df, ["cash flow", "operating cash"], year="2024")

    # Step B: Otherwise, ask the LLM
    import ollama
    response = ollama.chat(
        model=model,
        messages=[
            {"role": "system", "content": "You are a financial data assistant."},
            {"role": "user", "content": f"Answer based on this table:\n{df.head(20).to_string()}\n\nQuestion: {query}"}
        ]
    )
    return response["message"]["content"]