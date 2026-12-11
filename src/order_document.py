"""Runnable command for the order-document example."""

import argparse
import json

from receipt_service import process_order_document


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse an order document")
    parser.add_argument("pdf", help="PDF input accepted by the Infrai PDF service")
    args = parser.parse_args()
    print(json.dumps(process_order_document(args.pdf).__dict__, indent=2))


if __name__ == "__main__":
    main()
