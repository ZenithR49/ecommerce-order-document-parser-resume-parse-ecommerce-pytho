from receipt_service import choose_customer_update, parse_ocr_text


def test_shipped_order_gets_shipping_update_and_preserves_receipt_fields():
    fields = parse_ocr_text(
        "Order_ID: A-1042\nCustomer_Email: buyer@example.com\n"
        "Fulfillment_Status: shipped\nReceipt_Total: USD 48.00"
    )

    assert fields.order_id == "A-1042"
    assert fields.receipt_total == "USD 48.00"
    assert fields.customer_update == "Your order is on its way."
    assert choose_customer_update("processing") == "Your order is being prepared."
