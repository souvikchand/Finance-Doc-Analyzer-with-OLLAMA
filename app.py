import streamlit as st
import pandas as pd
import pdfplumber
import openpyxl
import camelot
import ollama
from functions import clean_camelot_table, ask_dataframe, ocr_pdf_to_table
#from functions import ask_dataframe2  

st.set_page_config(page_title="Financial Q&A Assistant", layout="wide")
st.title("📊 Financial Document Q&A Assistant")

st.sidebar.header("Upload Financial Document")
uploaded = st.sidebar.file_uploader(
    "Upload PDF or Excel file", 
    type=["pdf", "xlsx", "xls"], 
    help="Upload a financial document in PDF or Excel format."
)


if uploaded is not None:
    st.sidebar.success(f"Uploaded: {uploaded.name}")
    file_type = uploaded.name.split('.')[-1]
    
    if file_type in ["xlsx", "xls"]:      #excels are here
        try:
            df = pd.read_excel(uploaded)
            st.session_state.df = df  # Storing dataframe in session state
            st.write("### Excel File Content:")
            st.dataframe(df.head())
        except Exception as e:
            st.error(f"Error reading Excel file: {e}")
    
    elif file_type == "pdf":
        try:
            tables = camelot.read_pdf(uploaded, pages='all')
            if tables:
                st.write(f"Found {len(tables)} tables in the PDF.")
                dfs = [clean_camelot_table(t.df) for t in tables]

                if len(dfs)==1:
                    st.session_state.df = dfs[0]  # Store first table in session state
                    st.write("### Extracted Table:")
                    st.dataframe(dfs[0].head())

                else:
                    options = [i+1 for i in range(len(dfs))]
                    id= st.selectbox(label="select table",options= options)
                    st.session_state.df= dfs[id-1] #need to choose one table for now
                    st.dataframe(dfs[id-1].head())
            else:
                st.write("There is no proper table in the PDF. trying bypass but " \
                "output may not satisfactory....")
                
                rows = []
                with pdfplumber.open(uploaded) as pdf:
                    for page in pdf.pages:
                        text = page.extract_text()
                        for line in text.split("\n"):
                            parts = line.split()
                            rows.append(parts)

                df = pd.DataFrame(rows)
                st.session_state.df = df
                st.dataframe(df.head(20))

                #import tempfile
                #with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    #tmp.write(uploaded.read())
                    #tmp_path = tmp.name

                # Now call your OCR function
                #dfs = ocr_pdf_to_table(pdf_path=tmp_path)
                #st.dataframe(dfs[0].head())
                
                

        except Exception as e:
            st.error(f"Error reading PDF file: {e}")
else:
    st.sidebar.info("Please upload a file to continue.")


# ---------------- Main Section ----------------
st.subheader("💬 Chat with your Document")

# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []



# Chat window
#st.markdown('<div class="chat-container">', unsafe_allow_html=True)

# Display existing chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])



# Input box for new user message
if prompt := st.chat_input("Ask a question about the document..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    if "df" in st.session_state:
        answer = ask_dataframe(st.session_state.df, prompt) #main calling
    else:
        answer = "⚠️ No document loaded. Please upload a file first."

    st.session_state.messages.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.write(answer)

#st.markdown('</div>', unsafe_allow_html=True)