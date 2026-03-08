import re
from extraction.line_items_parser import extract_line_items

def classify_invoice_type(text):
    text_lower = text.lower()
    
    # Keyword sets for classification
    keywords = {
        "VAT_INVOICE": ["giá trị gia tăng", "gtgt", "vat", "mẫu số", "ký hiệu", "hoá đơn điện tử"],
        "RETAIL_INVOICE": ["bán lẻ", "retail", "thanh toán", "phiếu tính tiền", "hóa đơn bán hàng"],
        "SERVICE_INVOICE": ["dịch vụ", "service", "phí dịch vụ"],
        "RECEIPT": ["biên lai", "vé", "receipt", "thu tiền"]
    }
    
    scores = {k: sum(1 for word in v if word in text_lower) for k, v in keywords.items()}
    
    # Get the type with the max score if the score > 0
    max_type = max(scores, key=scores.get)
    if scores[max_type] > 0:
        return max_type
    return "UNKNOWN"


def extract_invoice_data(text, selected_fields=None):
    if selected_fields is None:
        selected_fields = ["invoice_number", "invoice_date", "total_amount"]
        
    data = {}
    found_fields = 0
    
    # 1. Classify Invoice Type
    data["invoice_type"] = classify_invoice_type(text)

    # 2. Extract Fields based on Selection
    if "invoice_number" in selected_fields:
        invoice_number = re.search(r"(Invoice\s*No\.?|Facture\s*N°|Số HĐ|Số hóa đơn|Số)\s*[:\-]?\s*([A-Za-z0-9]+)", text, re.I)
        data["invoice_number"] = invoice_number.group(2) if invoice_number else None
        if data["invoice_number"]: found_fields += 1

    if "invoice_date" in selected_fields:
        invoice_date = re.search(r"(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4})", text)
        if not invoice_date:
            # Fallback for Vietnamese verbose date: ngày DD tháng MM năm YYYY
            invoice_date = re.search(r"ngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})", text, re.I)
            if invoice_date:
                data["invoice_date"] = f"{invoice_date.group(1).zfill(2)}/{invoice_date.group(2).zfill(2)}/{invoice_date.group(3)}"
            else:
                data["invoice_date"] = None
        else:
            data["invoice_date"] = invoice_date.group(1).replace(".", "/")
        if data["invoice_date"]: found_fields += 1
        
    if "seller_name" in selected_fields:
        seller_name = re.search(r"(Đơn vị bán hàng|Công ty|Cửa hàng|Người bán|Seller)\s*[:\-]?\s*(.+)", text, re.I)
        data["seller_name"] = seller_name.group(2).strip() if seller_name else None
        if data["seller_name"]: found_fields += 1
        
    if "buyer_name" in selected_fields:
        buyer_name = re.search(r"(Đơn vị mua hàng|Khách hàng|Người mua|Họ tên người mua hàng|Buyer)\s*[:\-]?\s*(.+)", text, re.I)
        data["buyer_name"] = buyer_name.group(2).strip() if buyer_name else None
        if data["buyer_name"]: found_fields += 1
        
    if "tax_code" in selected_fields:
        tax_code = re.search(r"(MST|Mã số thuế|Tax Code)\s*[:\-]?\s*(\d{10,14})", text, re.I)
        data["tax_code"] = tax_code.group(2) if tax_code else None
        if data["tax_code"]: found_fields += 1

    if "total_amount" in selected_fields:
        total_amount = re.search(r"(Tổng cộng|Tổng tiền|Thành tiền|Total|Amount Due)\s*[:\-]?\s*([\d,.]+)", text, re.I)
        if total_amount:
            # Clean up the amount string (remove text, keep only digits and decmial point)
            raw_amount = total_amount.group(2)
            clean_amount = re.sub(r'[^\d]', '', raw_amount) # keep digits only (handles both . and , as separators usually in VN)
            try:
                data["total_amount"] = float(clean_amount)
            except ValueError:
                data["total_amount"] = None
        else:
            data["total_amount"] = None
            
        if data["total_amount"]: found_fields += 1

    if "line_items" in selected_fields:
        data["line_items"] = extract_line_items(text)
        if data["line_items"]: found_fields += 1 # Counts as 1 field if successful

    # 3. Calculate Real Confidence Score
    if len(selected_fields) > 0:
        data["confidence_score"] = float(found_fields) / len(selected_fields)
    else:
        data["confidence_score"] = 1.0

    return data
