# Deploy This MVP

## What Is Ready

This folder contains a deployable FastAPI pricing service:

- `app/pricing.py`: pricing brain.
- `app/airtable.py`: Airtable read/write adapter.
- `app/main.py`: API and tool-shaped endpoints.
- `render.yaml`: Render deployment blueprint.
- `AIRTABLE_SETUP.md`: Airtable table setup.

## What You Need Before Live Deployment

- Airtable personal access token.
- Airtable base ID.
- Airtable tables from `AIRTABLE_SETUP.md`.
- A hosting account, preferably Render for the first MVP.

## Render Deployment

1. Create a GitHub repository containing this `quote-platform-mvp` folder.
2. In Render, create a new Blueprint or Web Service from that repo.
3. If using the blueprint, Render will read `render.yaml`.
4. Add these secret environment variables:

```text
AIRTABLE_API_KEY=your_airtable_token
AIRTABLE_BASE_ID=your_base_id
API_TOKEN=choose-a-long-random-secret
```

5. Deploy.
6. Open:

```text
https://your-service.onrender.com/health
```

You should see:

```json
{"status":"ok"}
```

## Test Pricing Directly

Use this endpoint when you want to send all quote data in the request:

```text
POST /pricing/quote
Authorization: Bearer your-api-token
```

## Test Airtable Pricing Tool

After creating the `demo-london` Airtable records from `AIRTABLE_SETUP.md`, call:

```text
POST /tools/price_quote
Authorization: Bearer your-api-token
Content-Type: application/json
```

Body:

```json
{
  "quote_id": "demo-london"
}
```

Expected approximate output:

```text
Gross cost total: 61,036.00
Player customer price: 3,031.94
Supporter customer price: 2,599.94
Coach customer price: 2,411.44
Forecast gross revenue: about 91,209.51
Forecast net revenue: about 25,830.20
```

The endpoint will also create a record in Airtable's `Quote Outputs` table.

## ChatGPT/MCP Next Step

The current `/tools/...` endpoints are shaped like quote tools but are not a full MCP protocol server yet.

For a production ChatGPT App, add a real MCP server layer that exposes:

- `price_quote`
- `explain_quote`
- `search_catalog`
- `add_quote_item`
- `update_program_assumptions`

Those MCP tools should call this same pricing API.

## Important Launch Rule

Do not connect this to live sales workflows until:

- The London demo matches Excel.
- One or two real historical quotes match Excel.
- Finance signs off on margin/tax/fee handling.
- HubSpot writeback is approval-gated.
