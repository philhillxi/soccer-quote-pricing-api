from fastapi import Depends, FastAPI, HTTPException

from .airtable import load_quote_from_airtable, write_quote_output_to_airtable
from .auth import require_api_token
from .models import PriceQuoteToolRequest, QuotePricingRequest, QuotePricingResult
from .pricing import price_quote

app = FastAPI(
    title="Soccer Travel Quote Pricing API",
    description="Deterministic pricing brain for Airtable and ChatGPT/MCP quote workflows.",
    version="0.1.0",
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post(
    "/pricing/quote",
    response_model=QuotePricingResult,
    dependencies=[Depends(require_api_token)],
)
def price_quote_direct(payload: QuotePricingRequest) -> QuotePricingResult:
    try:
        return price_quote(payload)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post(
    "/tools/price_quote",
    dependencies=[Depends(require_api_token)],
)
async def price_quote_tool(payload: PriceQuoteToolRequest) -> dict:
    try:
        quote_payload = await load_quote_from_airtable(payload.quote_id)
        result = price_quote(quote_payload)
        airtable_output = await write_quote_output_to_airtable(result)
        return {
            "quote_id": result.quote_id,
            "pricing": result.model_dump(),
            "airtable_output_record_id": airtable_output.get("id"),
        }
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post(
    "/tools/explain_quote",
    dependencies=[Depends(require_api_token)],
)
async def explain_quote_tool(payload: PriceQuoteToolRequest) -> dict:
    try:
        quote_payload = await load_quote_from_airtable(payload.quote_id)
        result = price_quote(quote_payload)
        top_lines = sorted(
            result.line_calculations,
            key=lambda line: line.total_cost,
            reverse=True,
        )[:5]
        return {
            "quote_id": result.quote_id,
            "summary": {
                "player_customer_price": result.player_customer_price,
                "supporter_customer_price": result.supporter_customer_price,
                "coach_customer_price": result.coach_customer_price,
                "forecast_gross_revenue": result.forecast_gross_revenue,
                "forecast_net_revenue": result.forecast_net_revenue,
                "gross_margin_excluding_taxes_fees": result.gross_margin_excluding_taxes_fees,
            },
            "top_cost_drivers": [line.model_dump() for line in top_lines],
        }
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
