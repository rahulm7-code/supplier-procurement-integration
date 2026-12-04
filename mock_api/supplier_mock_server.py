from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from urllib.parse import urlparse, parse_qs

HOST = "127.0.0.1"
PORT = 4010

SUPPLIER_QUOTES = {
    ("SUP-102", "LAP-100"): {
        "quote_id": "Q-10045",
        "supplier_id": "SUP-102",
        "sku": "LAP-100",
        "unit_price": 420.00,
        "currency": "EUR",
        "available_quantity": 100,
        "minimum_order_quantity": 10,
        "lead_time_days": 8,
        "quote_expiration_date": "2026-12-15"
   },
    ("SUP-205", "MON-200"): {
        "quote_id": "Q-10046",
        "supplier_id": "SUP-205",
        "sku": "MON-200",
        "unit_price": 185.00,
        "currency": "GBP",
        "available_quantity": 20,
        "minimum_order_quantity": 5,
        "lead_time_days": 18,
        "quote_expiration_date": "2026-12-20"
    }
}

class SupplierRequestHandler(BaseHTTPRequestHandler):

    def _send_json(self, status_code, payload):
        response_body = json.dumps(payload).encode("utf-8")

        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response_body)))
        self.end_headers()

        self.wfile.write(response_body)
    def do_GET(self):
        parsed_url = urlparse(self.path)
        path_parts = parsed_url.path.strip("/").split("/")
        query_params = parse_qs(parsed_url.query)

        print("Path:", path_parts)
        print("Query:", query_params)

        if (
            len(path_parts) != 4
            or path_parts[0] != "suppliers"
            or path_parts[2] != "quotes"
        ):
            self._send_json(
                404,
                {
                    "error_code": "RESOURCE_NOT_FOUND",
                    "message": "Supplier quote endpoint could not be found."
                }
            )
            return
            
        requested_quantity_values = query_params.get("requestedQuantity")

        if not requested_quantity_values:
            self._send_json(
                400,
                {
                    "error_code": "INVALID_REQUEST",
                    "message": "requestedQuantity is required."
                }
            )
            return

        try:
            requested_quantity = int(requested_quantity_values[0])
        except ValueError:
            self._send_json(
                400,
                {
                    "error_code": "INVALID_REQUEST",
                    "message": "requestedQuantity must be an integer."
                }
            )
            return

        if requested_quantity < 1:
            self._send_json(
                400,
                {
                    "error_code": "INVALID_REQUEST",
                    "message": "requestedQuantity must be greater than 0."
                }
            )
            return
        supplier_id = path_parts[1]
        sku = path_parts[3]

        if supplier_id == "SUP-ERROR":
            self._send_json(
                500,
                {
                    "error_code": "SUPPLIER_SERVICE_ERROR",
                    "message": "The supplier quote service is currently unavailable."
                }
            )
            return
        quote = SUPPLIER_QUOTES.get((supplier_id, sku))

        if quote is None:
            self._send_json(
                404,
                {
                    "error_code": "RESOURCE_NOT_FOUND",
                    "message": "Supplier or SKU could not be found."
                }
            )
            return

        self._send_json(200, quote)

if __name__ == "__main__":
    server = HTTPServer((HOST, PORT), SupplierRequestHandler)

    print(f"Supplier mock API running at http://{HOST}:{PORT}")
    print("Press Ctrl+C to stop the server.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping supplier mock API...")
    finally:
        server.server_close()