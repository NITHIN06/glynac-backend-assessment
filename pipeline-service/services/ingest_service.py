import dlt
from dlt.sources.rest_api import rest_api_source
from dlt.destinations import postgres
from dlt.pipeline.trace import PipelineTrace


def _processed_count_from_trace(trace: PipelineTrace | None, table_name: str) -> int:
    if trace is None:
        return 0

    normalize_info = trace.last_normalize_info
    if normalize_info and normalize_info.row_counts:
        return int(normalize_info.row_counts.get(table_name, 0))

    extract_info = trace.last_extract_info
    if not extract_info or not extract_info.metrics:
        return 0

    total = 0
    for metrics_list in extract_info.metrics.values():
        for metrics in metrics_list:
            for resource_name, writer_metrics in metrics["resource_metrics"].items():
                if resource_name == table_name:
                    total += int(writer_metrics.items_count)
    return total


def run_ingest() -> dict:
    source = rest_api_source({
        "client": {
            "base_url": "http://host.docker.internal:5000/api/"
        },
        "resources": [
            {
                "name": "customers",
                "columns": {
                    "date_of_birth": {"data_type": "date", "nullable": True},
                    "created_at": {"data_type": "timestamp", "nullable": True},
                },
                "endpoint": {
                    "path": "customers",
                    "paginator": {
                        "type": "page_number",
                        "base_page": 1
                    }
                }
            }
        ],
    })

    pipeline = dlt.pipeline(
        pipeline_name="pipeline",
        destination=postgres(
            credentials="postgresql://postgres:password@postgres:5432/customer_db"
        ),
        dataset_name="public"
    )

    load_info = pipeline.run(
        source,
        table_name="customers",
        write_disposition={
            "disposition": "merge",
            "strategy": "upsert"
        },
        primary_key="customer_id"
    )
    load_info.raise_on_failed_jobs()

    processed = _processed_count_from_trace(pipeline.last_trace, "customers")
    return {
        "status": "success",
        "records_processed": processed
    }