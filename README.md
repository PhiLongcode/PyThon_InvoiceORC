### Invoice OCR \& Data Extraction System



[![Python](https://img.shields.io/badge/python-3.11-blue)](https://www.python.org/)

[![Streamlit](https://img.shields.io/badge/streamlit-v1.30.0-orange)](https://streamlit.io/)

[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[![Status](https://img.shields.io/badge/status-complete-brightgreen)](https://github.com/)



A professional OCR automation web application built with Streamlit and EasyOCR, designed to extract structured invoice data from PDFs and images.  

Supports English, French, Arabic, and more languages, and outputs clean Excel/CSV files with line items.

<img width="1536" height="1024" alt="AI-powered invoice automation system" src="https://github.com/user-attachments/assets/b83292c6-8b63-41ef-bb4f-91338daded15" />


---



### ✅ Features



\- Upload PDF or image invoices  

\- Multi-language OCR (EN / FR / AR / ES / DE / IT / PT)  

\- Extract invoice fields:

&nbsp; - Invoice number

&nbsp; - Invoice date

&nbsp; - Total amount

&nbsp; - VAT/Tax (optional)

\- Line items extraction (description, quantity, unit price, total)  

\- Batch processing for multiple files  

\- OCR confidence score  

\- Cross-check invoice totals automatically  

\- Download results as Excel  

\- Store results in SQLite database  

\- User authentication \& dashboard (Streamlit)



---



### 🧱 Project Structure

invoice-ocr-data-extraction/

│

├── app.py

├── requirements.txt

├── README.md

├── LICENSE

├── .gitignore

│

├── ocr/

│ ├── init.py

│ └── ocr_engine.py

│

├── extraction/

│ ├── init.py

│ ├── invoice_parser.py

│ ├── line_items_parser.py

│ └── table_extractor.py

│

├── utils/

│ ├── init.py

│ ├── file_utils.py

│ └── db.py

│

└── output/

└── results.xlsx

---

### 🛠️ Tech Stack

- Python  
- Streamlit  
- EasyOCR  
- OpenCV  
- Pandas  
- SQLite  
- PDF2Image  
- Transformers (Donut)  
- Streamlit-Authenticator  


---

### ⚙️ Installation

### 1. Clone the repository  

```bash

\# Clone repository

git clone https://github.com/khadibd/Invoice-OCR-and-Data-Extraction-System

```

### 2. Install dependencies:

```bash
pip install -r requirements.txt
```

---
Run the app:


```bash
streamlit run app.py
```

---

### 🧠 Usage

Login (user authentication)

Upload PDF or image invoice

Select OCR language

Click Extract

View extracted data and line items

Download Excel output

Results are stored in SQLite database automatically



---

### 👩‍💻 Author

Eng. Khadija Bouadi


### 📧 Contact

For any queries, reach out to:

GitHub: @khadibd

Email:  khadibd00@gmail.com



