from urllib.parse import quote

import httpx

from .config import settings
from .models import (
    ParticipantCounts,
    QuoteAssumptions,
    QuoteLineItem,
    QuotePricingRequest,
    QuotePricingResult,
)


class AirtableClient:
    def __init__(self) -> None:
        if not settings.airtable_api_key or not settings.airtable_base_id:
            raise RuntimeError("Airtable is not configured")
        self.base_url = f"https://api.airtable.com/v0/{settings.airtable_base_id}"
        self.headers = {
            "Authorization": f"Bearer {settings.airtable_api_key}",
            "Content-Type": "application/json",
        }

    async def list_records(self, table: str, formula: str | None = None) -> list[dict]:
        encoded_table = quote(table, safe="")
        params = {}
        if formula:
            params["filterByFormula"] = formula

        records: list[dict] = []
        offset: str | None = None
        async with httpx.AsyncClient(timeout=20) as client:
            while True:
                if offset:
                    params["offset"] = offset
                response = await client.get(
                    f"{self.base_url}/{encoded_table}",
                    headers=self.headers,
                    params=params,
                )
                response.raise_for_status()
                body = response.json()
                records.extend(body.get("records", []))
                offset = body.get("offset")
                if not offset:
                    break
        return records

    async def create_record(self, table: str, fields: dict) -> dict:
        encoded_table = quote(table, safe="")
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(
                f"{self.base_url}/{encoded_table}",
                headers=self.headers,
                json={"fields": fields},
            )
            response.raise_for_status()
            return response.json()


def airtable_string(value: str) -> str:
    escaped = value.replace("'", "\\'")
    return f"'{escaped}'"


def field(record: dict, name: str, default=None):
    return record.get("fields", {}).get(name, default)


async def load_quote_from_airtable(quote_id: str) -> QuotePricingRequest:
    client = AirtableClient()
    quote_formula = f"{{Quote ID}} = {airtable_string(quote_id)}"
    quote_records = await client.list_records(settings.airtable_quotes_table, quote_formula)
    if not quote_records:
        raise ValueError(f"Quote not found in Airtable: {quote_id}")

    quote = quote_records[0]
    assumptions = QuoteAssumptions(
        quote_id=quote_id,
        program_name=field(quote, "Program Name"),
        destination=field(quote, "Destination"),
        target_budget_per_player=field(quote, "Target Budget / Player"),
        meal_type=field(quote, "Meal Type", "B&B Only"),
        depart_date=field(quote, "Depart Date"),
        arrive_date=field(quote, "Arrive Date"),
        return_date=field(quote, "Return Date"),
        participants=ParticipantCounts(
            players=field(quote, "Players", 0),
            supporters=field(quote, "Supporters", 0),
            coaches=field(quote, "Coaches", 0),
            coordinators=field(quote, "Coordinators", 0),
            free_spots=field(quote, "Free Spots", 0),
        ),
        player_margin=field(quote, "Player Margin", 0.3),
        supporter_margin=field(quote, "Supporter Margin", 0.3),
        coach_margin=field(quote, "Coach Margin", 0.2),
        tax_rate=field(quote, "Tax Rate", 0),
        fee_commission_rate=field(quote, "Fee Commission Rate", 0),
    )

    line_formula = f"{{Quote ID}} = {airtable_string(quote_id)}"
    line_records = await client.list_records(settings.airtable_line_items_table, line_formula)
    line_items = [
        QuoteLineItem(
            line_item_id=record["id"],
            catalog_key=field(record, "Catalog Key"),
            display_name=field(record, "Display Name", field(record, "Catalog Key")),
            section=field(record, "Section", "activities"),
            size=str(field(record, "Size", "person")).lower(),
            quantity=field(record, "Quantity", 0),
            unit_cost_usd=field(record, "Unit Cost USD", 0),
            paid_by_player=field(record, "Paid By Player", False),
            paid_by_supporter=field(record, "Paid By Supporter", False),
            paid_by_coach=field(record, "Paid By Coach", False),
        )
        for record in line_records
    ]

    return QuotePricingRequest(assumptions=assumptions, line_items=line_items)


async def write_quote_output_to_airtable(result: QuotePricingResult) -> dict:
    client = AirtableClient()
    fields = {
        "Quote ID": result.quote_id,
        "Gross Cost Total": result.gross_cost_total,
        "Gross Cost Per Person": result.gross_cost_per_person,
        "Player Gross Cost": result.player_gross_cost,
        "Supporter Gross Cost": result.supporter_gross_cost,
        "Coach Gross Cost": result.coach_gross_cost,
        "Player Customer Price": result.player_customer_price,
        "Supporter Customer Price": result.supporter_customer_price,
        "Coach Customer Price": result.coach_customer_price,
        "Forecast Gross Revenue": result.forecast_gross_revenue,
        "Forecast Net Revenue": result.forecast_net_revenue,
        "Gross Margin Excluding Taxes Fees": result.gross_margin_excluding_taxes_fees,
    }
    return await client.create_record(settings.airtable_outputs_table, fields)
