# Quote Platform MVP

Deployable starter for moving the soccer travel quote workbook into:

- Airtable as the operating database/admin workspace.
- A FastAPI pricing service as the deterministic pricing brain.
- MCP-compatible quote tool endpoints for ChatGPT integration.

## What This App Does

- Reads quote inputs and line items from Airtable.
- Calculates quote pricing in backend code.
- Writes quote outputs back to Airtable.
- Provides tool-shaped endpoints for ChatGPT/MCP orchestration.

## What Airtable Stores

Suggested tables:

- `Quotes`
- `Quote Line Items`
- `Activity Catalog`
- `Quote Outputs`

## What The Pricing API Calculates

- Nights and days.
- Meal quantities.
- Person vs group item totals.
- Player/supporter/coach cost split.
- Margins by role.
- Taxes and fees.
- Forecast gross and net revenue.

## Local Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open:

```text
http://localhost:8000/health
```

## Environment Variables

```text
AIRTABLE_API_KEY=
AIRTABLE_BASE_ID=
AIRTABLE_QUOTES_TABLE=Quotes
AIRTABLE_LINE_ITEMS_TABLE=Quote Line Items
AIRTABLE_CATALOG_TABLE=Activity Catalog
AIRTABLE_OUTPUTS_TABLE=Quote Outputs
API_TOKEN=
```

`API_TOKEN` protects pricing and tool endpoints. Send it as:

```text
Authorization: Bearer your-token
```

## Deployment

The easiest first deployment is Render:

1. Push this folder to GitHub.
2. Create a Render Web Service.
3. Set build command:
   ```bash
   pip install -r requirements.txt
   ```
4. Set start command:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```
5. Add environment variables from `.env.example`.

## Important

ChatGPT should not calculate prices directly. It should call this service, which owns the pricing rules.
