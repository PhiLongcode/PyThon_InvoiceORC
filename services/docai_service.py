import os
from google.api_core.client_options import ClientOptions
from google.cloud import documentai

from google.oauth2 import service_account

# User Provided Credentials
PROJECT_ID = "871059868302"
LOCATION = "us"
PROCESSOR_ID = "c000ac3b1e1e49cd"
KEY_PATH = r"J:\K17-KTPM\HK7-26-27\PYTHON\Invoice-OCR-and-Data-Extraction-System\my-project-1752671562246-fc1efe2f55a6.json"

def process_document_with_docai(file_path_or_bytes, mime_type, selected_fields=None):
    """
    Calls Google Cloud Document AI to process the invoice.
    Uses the user-provided processor endpoint:
    https://us-documentai.googleapis.com/v1/projects/871059868302/locations/us/processors/c000ac3b1e1e49cd:process
    """
    
    # Load credentials directly from file
    credentials = service_account.Credentials.from_service_account_file(KEY_PATH)

    # Instantiate a client
    docai_client = documentai.DocumentProcessorServiceClient(
        credentials=credentials,
        client_options=ClientOptions(api_endpoint=f"{LOCATION}-documentai.googleapis.com")
    )
    
    # The full resource name of the processor
    name = docai_client.processor_path(PROJECT_ID, LOCATION, PROCESSOR_ID)
    
    if isinstance(file_path_or_bytes, str):
        # It's a file path
        with open(file_path_or_bytes, "rb") as image:
            image_content = image.read()
    else:
        # It's already bytes (from st.file_uploader.read())
        image_content = file_path_or_bytes

    # Load Binary Data into Document AI Raw Document Object
    raw_document = documentai.RawDocument(content=image_content, mime_type=mime_type)

    # Configure the process request
    request = documentai.ProcessRequest(name=name, raw_document=raw_document)

    # Use the Document AI client to process the sample form
    result = docai_client.process_document(request=request)
    document_object = result.document

    # Parse output
    return _parse_docai_output(document_object)


def _extract_with_regex(text):
    """
    Fallback Regex extraction from full OCR text. 
    Used when DocAI misses or miscategorizes Vietnamese invoice fields.
    """
    import re
    extracted = {}

    # 1. Invoice Date  
    date_match = re.search(r"Ng[aà]y\s*(\d{1,2})\s*th[aá]ng\s*(\d{1,2})\s*n[aă]m\s*(\d{4})", text, re.I | re.UNICODE)
    if date_match:
        extracted["invoice_date"] = f"{date_match.group(1).zfill(2)}/{date_match.group(2).zfill(2)}/{date_match.group(3)}"

    # 2. Invoice Number (Số, Số HĐ)
    inv_match = re.search(r"S[ôố]\s*[:\-]?\s*(\d+)", text, re.I | re.UNICODE)
    if inv_match:
        extracted["invoice_id"] = inv_match.group(1)

    # 3. Invoice Serial (Ký hiệu)
    serial_match = re.search(r"K[yý]\s*hi[eệ]u\s*[:\-]?\s*(\S+)", text, re.I | re.UNICODE)
    if serial_match:
        extracted["invoice_serial"] = serial_match.group(1)

    # 4. Seller Tax Code (MST người bán)
    sellers_tax_block = re.search(
        r"(?:M[aã]\s*s[ôố]\s*thu[eế]|MST)\s*[:\-]?\s*(\d[\d\-]{8,14})", 
        text, re.I | re.UNICODE
    )
    if sellers_tax_block:
        extracted["supplier_tax_id"] = sellers_tax_block.group(1)

    # 5. Buyer Tax Code — second occurrence of MST
    all_tax = re.findall(r"(?:M[aã]\s*s[ôố]\s*thu[eế]|MST)\s*[:\-]?\s*(\d[\d\-]{8,14})", text, re.I | re.UNICODE)
    if len(all_tax) >= 2:
        extracted["receiver_tax_id"] = all_tax[1]

    # 6. Total Amount (Tổng tiền thanh toán)
    total_match = re.search(r"T[ổo]ng\s*ti[eề]n\s*(?:thanh\s*to[aá]n)?\s*[:\-]?\s*([\d\.,]+)", text, re.I | re.UNICODE)
    if total_match:
        raw = re.sub(r"[^\d]", "", total_match.group(1))
        if raw:
            extracted["total_amount"] = float(raw)

    # 7. Subtotal (Cộng tiền hàng)
    subtotal_match = re.search(r"C[ôọ]ng\s*ti[eề]n\s*h[aà]ng\s*[:\-]?\s*([\d\.,]+)", text, re.I | re.UNICODE)
    if subtotal_match:
        raw = re.sub(r"[^\d]", "", subtotal_match.group(1))
        if raw:
            extracted["subtotal"] = float(raw)

    # 8. VAT Rate (Thuế suất)
    vat_rate_match = re.search(r"Thu[eế]\s*su[aâ]t\s*(?:thu[eế]\s*GTGT)?\s*[:\-]?\s*([\d\.]+%)", text, re.I | re.UNICODE)
    if vat_rate_match:
        extracted["vat_rate"] = vat_rate_match.group(1)

    # 9. VAT Amount (Tiền thuế GTGT)
    vat_amt_match = re.search(r"Ti[eề]n\s*thu[eế]\s*GTGT\s*[:\-]?\s*([\d\.,]+)", text, re.I | re.UNICODE)
    if vat_amt_match:
        raw = re.sub(r"[^\d]", "", vat_amt_match.group(1))
        if raw:
            extracted["vat_amount"] = float(raw)

    # 10. Discount Rate (Tỷ lệ chiết khấu)
    discount_rate_match = re.search(r"T[yỷ]\s*l[eệ]\s*chi[eế]t\s*kh[aấ]u\s*[:\-]?\s*([\d\.]+%)", text, re.I | re.UNICODE)
    if discount_rate_match:
        extracted["discount_rate"] = discount_rate_match.group(1)

    # 11. Discount Amount (Số tiền chiết khấu)  
    discount_amt_match = re.search(r"S[ôố]\s*ti[eề]n\s*chi[eế]t\s*kh[aấ]u\s*[:\-]?\s*([\d\.,]+)", text, re.I | re.UNICODE)
    if discount_amt_match:
        raw = re.sub(r"[^\d]", "", discount_amt_match.group(1))
        if raw:
            extracted["discount_amount"] = float(raw)

    # 12. Payment Method (Hình thức thanh toán)
    payment_match = re.search(r"H[iì]nh\s*th[uứ]c\s*thanh\s*to[aá]n\s*[:\-]?\s*(\S+)", text, re.I | re.UNICODE)
    if payment_match:
        extracted["payment_method"] = payment_match.group(1)

    # 13. Tax Authority Code (Mã CQT)
    cqt_match = re.search(r"M[aã]\s*CQT\s*[:\-]?\s*(\S+)", text, re.I | re.UNICODE)
    if cqt_match:
        extracted["tax_authority_code"] = cqt_match.group(1)

    return extracted


def _parse_docai_output(document):
    """
    Hybrid extraction: reads all entities from DocAI, then uses Regex on the full OCR text
    to fill in any missing Vietnamese-specific fields.
    """
    data = {"invoice_type": "DocAI Invoice Parser"}
    confidence_sum = 0
    found_count = 0
    
    entities_dict = {}
    line_items = []
    
    # Step 1: Extract all DocAI entities
    for entity in document.entities:
        key = entity.type_
        val = entity.mention_text.replace('\n', ' ').strip()
        conf = entity.confidence
        
        if key == "line_item":
            item = {}
            for prop in entity.properties:
                prop_key = prop.type_.replace("line_item/", "")
                prop_val = prop.mention_text.replace('\n', ' ').strip()
                item[prop_key] = prop_val
            if item:
                line_items.append(item)
                confidence_sum += conf
                found_count += 1
            continue
            
        if key not in entities_dict or conf > entities_dict[key]['conf']:
            entities_dict[key] = {'value': val, 'conf': conf}
    
    # Add all DocAI findings to data dict
    for key, info in entities_dict.items():
        data[key] = info['value']
        confidence_sum += info['conf']
        found_count += 1

    data["line_items"] = line_items

    # Step 2: Regex fallback on document.text for missing fields
    full_text = document.text or ""
    if full_text:
        regex_fields = _extract_with_regex(full_text)
        for key, val in regex_fields.items():
            if key not in data or not data[key]:  # Only fill missing or empty fields
                data[key] = val
                confidence_sum += 0.75  # Give 75% confidence for regex-found fields
                found_count += 1

    # Step 3: Confidence score
    if found_count > 0:
        data["confidence_score"] = min(float(confidence_sum) / found_count, 1.0)
    else:
        data["confidence_score"] = 0.0
        
    return data
