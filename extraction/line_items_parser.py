import re

def extract_line_items(text):
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    items = []

    # Better pattern: Description | Qty | Unit Price | Total
    # Vietnamese tables might use commas for decimals and dots for thousands or vice versa
    pattern = re.compile(r"(.+?)\s+(\d+)\s+([\d.,]+)\s+([\d.,]+)")

    for line in lines:
        # Ignore obvious header rows
        if re.search(r"(description|tên hàng|số lượng|đơn giá|thành tiền|qty|price)", line, re.I):
            continue
            
        match = pattern.search(line)
        if match:
            desc = match.group(1).strip()
            # Ignore if length is too short or it's clearly a footer row like "Tổng cộng"
            if len(desc) < 3 or re.search(r"(tổng|total|thuế|vat)", desc, re.I): 
                continue
                
            qty = match.group(2)
            unit_price = match.group(3)
            total = match.group(4)

            items.append({
                "description": desc,
                "qty": qty,
                "unit_price": unit_price,
                "total": total
            })

    return items
