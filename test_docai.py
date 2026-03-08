import sys
from google.oauth2 import service_account
from google.api_core.client_options import ClientOptions
from google.cloud import documentai

PROJECT_ID = '871059868302'
LOCATION = 'us'
PROCESSOR_ID = 'c000ac3b1e1e49cd'
KEY_PATH = r'J:\K17-KTPM\HK7-26-27\PYTHON\Invoice-OCR-and-Data-Extraction-System\my-project-1752671562246-fc1efe2f55a6.json'

def test(file_path):
    print(f"Reading: {file_path}")
    credentials = service_account.Credentials.from_service_account_file(KEY_PATH)
    opts = ClientOptions(api_endpoint=f"{LOCATION}-documentai.googleapis.com")
    client = documentai.DocumentProcessorServiceClient(credentials=credentials, client_options=opts)
    
    name = client.processor_path(PROJECT_ID, LOCATION, PROCESSOR_ID)
    
    with open(file_path, "rb") as image:
        content = image.read()
    
    mime_type = "application/pdf" if file_path.lower().endswith(".pdf") else "image/jpeg"
    
    request = documentai.ProcessRequest(
        name=name,
        raw_document=documentai.RawDocument(content=content, mime_type=mime_type)
    )
    result = client.process_document(request=request)
    
    print("--- Detected Entities ---")
    for entity in result.document.entities:
        print(f"Type: {entity.type_}")
        print(f"Value: {entity.mention_text.replace(chr(10), ' ')}")
        if entity.properties:
            for prop in entity.properties:
                print(f"  - {prop.type_}: {prop.mention_text.replace(chr(10), ' ')}")

if __name__ == '__main__':
    if len(sys.argv) > 1:
        test(sys.argv[1])
    else:
        print("Usage: python test_docai.py <path_to_invoice.pdf_or_jpg>")
