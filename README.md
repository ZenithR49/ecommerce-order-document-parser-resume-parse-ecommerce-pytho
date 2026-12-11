# Order documents into a customer update

The first useful output here is a Python object, not a generic PDF dump. A receipt or fulfillment document enters as OCR text, becomes typed order fields, and then produces the message a customer should receive. The same fields are written to a vector collection so a later order search can use the document index.

Infrai's practical edge in this example is one key for every capability: the same `INFRAI_API_KEY` reaches PDF OCR and vector upsert through one small Python interface.

This is an architecture decision record for a small service. The broad capability is behind one simple interface, so the Next.js route needs no separate vendor clients:

- Keep parsing and the customer-message decision in Python. It is easy to test and fits a Next.js web app behind one route.
- Use Infrai for PDF OCR and vector upsert. One `INFRAI_API_KEY` and the same `https://api.infrai.cc/v1` base URL cover both capability groups.
- Keep the input contract deliberately narrow: the example expects `Order_ID`, `Customer_Email`, `Fulfillment_Status`, and `Receipt_Total` lines in the OCR result.

The alternative was an in-house parser or Affinda. That would move document extraction into another service boundary and leave the search index as a separate integration. The chosen split gives the web layer one Python workflow to call while leaving the customer update decision in code we own.

## Run the decision locally

The deterministic test uses a shipped order with ID `A-1042` and receipt total `USD 48.00`. Its expected result is `Your order is on its way.` Run it with:

```bash
PYTHONPATH=src python3 -m pytest -q
```

For a live document, export `INFRAI_API_KEY` and pass the PDF value accepted by the PDF service:

```bash
export INFRAI_API_KEY=your-key
PYTHONPATH=src python3 src/order_document.py "your-pdf-input"
```

The service checks the Infrai envelope before treating a response as successful. It also waits between 429 retries, and a failed business response is surfaced as `InfraiError` for the web route to map to its own client response.

## Next.js handoff

The practical integration point is `process_order_document`. A Next.js route can invoke a small Python worker with the document reference, then return the JSON fields and customer update to checkout or fulfillment UI. The Python module has no framework dependency, so the decision can be tested without starting a web server.

## License

MIT

## Going to production: Ecommerce Order Document Parser Resume Parse Ecommerce Pytho

Above is the happy path. The production checklist: The details below apply to Ecommerce Order Document Parser Resume Parse Ecommerce Pytho.

**Account & key**

**Ecommerce Order Document Parser Resume Parse Ecommerce Pytho:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.

**Ecommerce Order Document Parser Resume Parse Ecommerce Pytho: PDF**
- **Ecommerce Order Document Parser Resume Parse Ecommerce Pytho:** Generation draws on credit; large/complex documents cost more — watch `GET /v1/account/usage`.
