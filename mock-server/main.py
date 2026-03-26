import json
from pathlib import Path
from flask import Flask, jsonify, request


class DataServiceError(Exception):
    pass


class DataNotFoundError(DataServiceError):
    pass


class DataFormatError(DataServiceError):
    pass


class DataService:

    def __init__(self, path: str, default_limit: int = 10) -> None:
        self.path = Path(path)
        self.default_limit = default_limit

    def _load_data(self) -> list[dict]:
        try:
            with self.path.open("r", encoding="utf-8") as file:
                payload = json.load(file)
        except FileNotFoundError as exc:
            raise DataNotFoundError(f"Data file not found: {self.path}") from exc
        except json.JSONDecodeError as exc:
            raise DataFormatError("Data file contains invalid JSON") from exc
        except OSError as exc:
            raise DataServiceError(f"Unable to read data file: {self.path}") from exc

        if isinstance(payload, list):
            return payload

        if isinstance(payload, dict) and isinstance(payload.get("customers"), list):
            return payload["customers"]

        raise DataFormatError("Expected JSON array or object with a 'customers' list")

    def get_by_id(self, customer_id: str) -> dict | None:
        if not customer_id:
            raise ValueError("customer_id is required")

        for record in self._load_data():
            if record.get("customer_id") == customer_id:
                return record
        return None

    def get_records(self, start: int = 0, limit: int | None = None) -> dict:
        if start < 0:
            raise ValueError("start must be >= 0")

        page_limit = self.default_limit if limit is None else limit
        if page_limit < 1:
            raise ValueError("limit must be >= 1")

        data = self._load_data()
        end_index = start + page_limit
        return {
            "data": data[start:end_index],
            "total": len(data)
        }


app = Flask(__name__)
service = DataService("data/customers.json")


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "message": "Mock server is running"}), 200


@app.route("/api/customers", methods=["GET"])
def get_customers():
    page_raw = request.args.get("page", "1")
    limit_raw = request.args.get("limit", str(service.default_limit))

    try:
        page = int(page_raw)
        limit = int(limit_raw)
    except ValueError:
        return jsonify({"error": "page and limit must be integers"}), 400

    if page < 1:
        return jsonify({"error": "page must be >= 1"}), 400
    if limit < 1:
        return jsonify({"error": "limit must be >= 1"}), 400

    start = (page - 1) * limit
    response = service.get_records(start=start, limit=limit)
    customers = response["data"]
    total = response["total"]

    return jsonify({
        "data": customers,
        "total": total,
        "page": page,
        "limit": limit,
    }), 200


@app.route("/api/customers/<customer_id>", methods=["GET"])
def get_customer(customer_id: str):
    customer = service.get_by_id(customer_id)
    if customer is None:
        return jsonify({"error": "Customer not found"}), 404
    return jsonify(customer), 200


@app.errorhandler(DataNotFoundError)
def handle_data_not_found(error: DataNotFoundError):
    return jsonify({"error": str(error)}), 500


@app.errorhandler(DataFormatError)
def handle_data_format(error: DataFormatError):
    return jsonify({"error": str(error)}), 500


@app.errorhandler(DataServiceError)
def handle_data_service(error: DataServiceError):
    return jsonify({"error": str(error)}), 500


@app.errorhandler(ValueError)
def handle_value_error(error: ValueError):
    return jsonify({"error": str(error)}), 400


@app.errorhandler(Exception)
def handle_unexpected_error(error: Exception):
    app.logger.exception("Unexpected server error: %s", error)
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)


