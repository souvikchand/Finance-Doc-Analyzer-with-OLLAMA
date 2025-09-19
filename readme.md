> !before going further read this file


# Basic workflow

                  Load file (excel/pdf)
                        /      \
                       /        \
                      /          \
                     /            \
                excel              pdf
                |                 /    \
                |                /      \
                |           table        not well
                |        structured      structured
                |         |               |
             pandas     camelot         pdf plumber
                \          |             /
                 \         |            /
                  \________|___________/
                           +
                           |
                      ollama model
                           |
                          chat

> try to upload proper table structured document for best experience.

# Meta data
deploy: streamlit app <br>
LLM: ollama SLMs [llama3.2:1b]  <br>
Modules used: *pandas, pdfplumber, openpyxl, camelot, ollama* <br>

# File info
**app.py**  -- main file run the web app using `streamlit run app.py` <br>
**functions.py** -- auxiliary functions used in the project  <br>
**requirements.txt** -- install all modules mentioned <br>
**readme.md** -- (this file) most important to know whats going on

# How to start this project


### 1. Clone the Repository
```bash
git clone https://github.com/your-username/your-repo-name.git
cd your-repo-name
```

### 2. create virtual environment
```bash
# Create virtual environment
python -m venv venv_name  
```
### 3. Activate it
On Windows:
```bash
venv_name\Scripts\activate
```

On macOS/Linux:
```
source venv_name/bin/activate
```
### 4. install dependencies
```bash
pip install -r requirements.txt
```

### 5. Run app
```bash
streamlit run app.py
```


# Requirements
python 3.10+ <br>
ollama with pre-installed llama3.2:1b (or the model u want to use)

> due to bad slow internet on 18th sep noon , I tested with `smollm:360m` I will try testing with `llama3.2:1b` later. best will be `Plutus-3B` as it's trained with financial data but it won't run on my personal system.

# Usage
upload excel/pdf and chat with LLM about your uploaded document

# FAQ
## 1. how to install Ollama?
### step1 Download
- download Ollama from [ollama.ai](https://ollama.com/)
- install the downloaded file
- in cli run 
```bash
ollama --version
```
### step2 Pull models
pull the model u want
```bash
ollama pull llama2:7b
```
### step3 Local test
```bash
ollama run llama2:7b
```
If you get a REPL and can chat, it’s working. ✅


## 2. Is installing Ollama necessary since I am already using  `import ollama`
Yes. Else you will see  **HTTP 404 Not Found** error

## 3. How to try different LLMs
- pull desired LLM using:
```
ollama pull desire_LLM
```
- Go to `functions.py`
- in `ask_dataframe()` function set `model = "desired LLM"`
- reload app

## 4. Why I didn't used OCR though I have `ocr_pdf_to_table` in `functions.py`?
It was not giving desired output.

## 5. How to set up *pytesseract OCR*?
- download [Tessract engine](https://github.com/UB-Mannheim/tesseract/wiki)
- download [Poppler](https://github.com/oschwartz10612/poppler-windows/releases/)
- install Tessract and Extract Poppler and note their location
- `pip install tesseract pdf2image`
- set 
```python
pytesseract.pytesseract.tesseract_cmd = r"Tessract_install_path"
```
- in `ocr_pdf_to_table` set 
```python
pages = convert_from_path(pdf_path, 
                          dpi=dpi, 
                          poppler_path= r"path to pdfinfo.exe inside poppler folder"
```

## 6. Can I install Ollama and models in D: Drive
Yes. Follow the steps --

### I. create folders in D:
- D:\Programs\Ollama      ← app binaries
- D:\Ollama\Models        ← models

### II. Move program binaries C: to D:
navigate to
```
C:\Users\<you>\AppData\Local\Programs\Ollama
```
move everything
```
D:\Programs\Ollama
```
### III. Move models C: to D:
Go to:
```
C:\Users\<you>\.ollama
```

Move it to:
```
D:\Ollama
```

### IV. Create symbolic links
syntax --> mklink /D *location1* *location2*
```bash
mklink /D "C:\Users\<you>\AppData\Local\Programs\Ollama" "D:\Programs\Ollama"

mklink /D "C:\Users\<you>\.ollama" "D:\Ollama"
```

> open cli in admin mode or as superuser

> make sure there is no already existing folder as location1

### V. verify if link is ready
```cmd
dir "C:\Users\<you>\AppData\Local\Programs"
```
it should output like -- 
```css
<SYMLINKD>   Ollama [D:\Programs\Ollama]
```

### VI. verify and pull
```bash
ollama --version
ollama pull llama2
```
> in case not starting, try stop/start service
```
ollama stop
ollama serve
```

## 7. How to destroy the Link
Navigate to where you created the symlink, e.g.:
```
C:\Users\<you>\AppData\Local\Programs
C:\Users\<you>
```
see the folder icon with a small arrow 

+ Right-click → Delete, OR
+ In Command Prompt (Admin):
```cmd
rmdir "C:\Users\<you>\AppData\Local\Programs\Ollama"
rmdir "C:\Users\<you>\.ollama"
```
After deleting the symlink, you can move the folders back from D: → C:.
+ Move `D:\Programs\Ollama` → `C:\Users\<you>\AppData\Local\Programs\Ollama`

+ Move `D:\Ollama` → `C:\Users\<you>\.ollama`