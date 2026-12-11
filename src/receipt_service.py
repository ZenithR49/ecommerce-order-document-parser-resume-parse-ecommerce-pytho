"""Small Infrai client and order-document workflow."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


BASE_URL = "https://api.infrai.cc/v1"


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"Infrai request rejected ({code})")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiClient:
    def __init__(self, api_key: str | None = None, opener=urlopen):
        self.api_key = api_key or os.environ.get("INFRAI_API_KEY")
        if not self.api_key:
            raise ValueError("INFRAI_API_KEY is required")
        self.opener = opener

    def post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        body = json.dumps(payload).encode("utf-8")
        request = Request(
            f"{BASE_URL}{path}",
            data=body,
            method="POST",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )
        for attempt in range(4):
            try:
                response = self.opener(request)
                status = getattr(response, "status", 200)
                envelope = json.loads(response.read().decode("utf-8"))
            except HTTPError as error:
                status = error.code
                envelope = json.loads(error.read().decode("utf-8"))
            except (URLError, TimeoutError) as error:
                if attempt == 3:
                    raise RuntimeError("Infrai transport request failed") from error
                time.sleep(2**attempt)
                continue

            if not envelope.get("ok"):
                detail = envelope.get("error", {})
                if status == 429 and attempt < 3:
                    retry_after = detail.get("retry_after", 2**attempt)
                    time.sleep(float(retry_after))
                    continue
                raise InfraiError(detail.get("code", "REQUEST_REJECTED"), detail, status)
            return envelope
        raise RuntimeError("Infrai request did not complete")


@dataclass(frozen=True)
class OrderFields:
    order_id: str
    customer_email: str
    fulfillment_status: str
    receipt_total: str
    customer_update: str


def choose_customer_update(fulfillment_status: str) -> str:
    """Keep the customer message aligned with the fulfillment state."""
    if fulfillment_status.lower() in {"shipped", "delivered"}:
        return "Your order is on its way."
    return "Your order is being prepared."


def parse_ocr_text(text: str) -> OrderFields:
    values: dict[str, str] = {}
    for line in text.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            values[key.strip().lower()] = value.strip()
    status = values.get("fulfillment_status", "processing")
    return OrderFields(
        order_id=values.get("order_id", ""),
        customer_email=values.get("customer_email", ""),
        fulfillment_status=status,
        receipt_total=values.get("receipt_total", ""),
        customer_update=choose_customer_update(status),
    )


def process_order_document(pdf: str, collection: str = "order-documents") -> OrderFields:
    client = InfraiClient()
    ocr = client.post("/v1/pdf/ocr", {"pdf": pdf})
    fields = parse_ocr_text(ocr["data"]["text"])
    client.post(
        "/v1/vector/upsert",
        {
            "collection": collection,
            "vectors": [
                {
                    "id": fields.order_id,
                    "values": [0.0],
                    "metadata": {
                        "order_id": fields.order_id,
                        "customer_email": fields.customer_email,
                        "fulfillment_status": fields.fulfillment_status,
                        "receipt_total": fields.receipt_total,
                    },
                }
            ],
        },
    )
    return fields
