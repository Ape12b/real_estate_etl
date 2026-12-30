import logging
import azure.functions as func

app = func.FunctionApp()



@app.route(
    route="parse_csv",
    methods=["POST","GET"],
    auth_level=func.AuthLevel.FUNCTION,
)
def parse_csv(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("Airflow called the ETL function.")

    blob_name = req.params.get("blob_name")

    if not blob_name:
        try:
            body = req.get_json()
            blob_name = body.get("blob_name") if isinstance(body, dict) else None
        except ValueError:
            blob_name = None

    if not isinstance(blob_name, str) or not blob_name.strip():
        return func.HttpResponse(
            "Missing blob_name",
            status_code=400,
        )

    blob_name = blob_name.strip()
    logging.info("Received a valid blob name")

    return func.HttpResponse(
        f"ETL function received blob: {blob_name}",
        status_code=200,
    )