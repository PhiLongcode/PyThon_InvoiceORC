def validate_totals(line_items, invoice_total):
    if not line_items:
        return "Unknown"

    calculated = sum(
        item["quantity"] * item["unit_price"]
        for item in line_items
    )

    return "Valid" if abs(calculated - invoice_total) < 1 else "Mismatch"
