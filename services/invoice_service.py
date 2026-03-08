from services.docai_service import process_document_with_docai
from database.sqlite_db import insert_invoice

def process_invoice(file_bytes_or_text, mime_type, file_name):
    data = process_document_with_docai(file_bytes_or_text, mime_type)

    # Only save to DB basic generic fields if they exist
    insert_invoice({
        "file_name": file_name,
        "invoice_number": data.get("invoice_id", "N/A"),
        "invoice_date": data.get("invoice_date", "N/A"),
        "total_amount": data.get("total_amount", 0.0)
    })

    return data
