# Airtable Setup

Create one Airtable base for the MVP with these tables and fields.

## Quotes

Required fields:

| Field | Type |
| --- | --- |
| Quote ID | Single line text |
| Program Name | Single line text |
| Destination | Single line text |
| Target Budget / Player | Currency or number |
| Meal Type | Single select: `B&B Only`, `Half Board`, `Full Board` |
| Depart Date | Date |
| Arrive Date | Date |
| Return Date | Date |
| Players | Number |
| Supporters | Number |
| Coaches | Number |
| Coordinators | Number |
| Free Spots | Number |
| Player Margin | Percent or number |
| Supporter Margin | Percent or number |
| Coach Margin | Percent or number |
| Tax Rate | Percent or number |
| Fee Commission Rate | Percent or number |

For percent fields, the API should return decimal values such as `0.3` for 30%.

## Quote Line Items

Required fields:

| Field | Type |
| --- | --- |
| Quote ID | Single line text |
| Catalog Key | Single line text |
| Display Name | Single line text |
| Section | Single select: `activities`, `coordinator`, `foc`, `supplement` |
| Size | Single select: `person`, `group` |
| Quantity | Number |
| Unit Cost USD | Currency or number |
| Paid By Player | Checkbox |
| Paid By Supporter | Checkbox |
| Paid By Coach | Checkbox |

## Activity Catalog

Recommended fields:

| Field | Type |
| --- | --- |
| Catalog Key | Single line text |
| Display Name | Single line text |
| Category | Single line text or single select |
| Unit Description | Single line text |
| Pricing Units | Single line text |
| Size | Single select: `person`, `group` |
| Currency | Single select: `USD`, `EUR`, `GBP` |
| Unit Cost | Currency or number |
| Unit Cost USD | Currency or number |
| Paid By Player | Checkbox |
| Paid By Supporter | Checkbox |
| Paid By Coach | Checkbox |
| Active | Checkbox |
| Notes | Long text |

## Quote Outputs

Required fields:

| Field | Type |
| --- | --- |
| Quote ID | Single line text |
| Gross Cost Total | Currency or number |
| Gross Cost Per Person | Currency or number |
| Player Gross Cost | Currency or number |
| Supporter Gross Cost | Currency or number |
| Coach Gross Cost | Currency or number |
| Player Customer Price | Currency or number |
| Supporter Customer Price | Currency or number |
| Coach Customer Price | Currency or number |
| Forecast Gross Revenue | Currency or number |
| Forecast Net Revenue | Currency or number |
| Gross Margin Excluding Taxes Fees | Percent or number |

## First Test Quote

Create a `Quotes` record:

| Field | Value |
| --- | --- |
| Quote ID | `demo-london` |
| Meal Type | `Half Board` |
| Depart Date | `2026-10-01` |
| Arrive Date | `2026-10-01` |
| Return Date | `2026-10-08` |
| Players | `25` |
| Supporters | `5` |
| Coaches | `1` |
| Coordinators | `1` |
| Free Spots | `1` |
| Player Margin | `0.30` |
| Supporter Margin | `0.30` |
| Coach Margin | `0.20` |
| Tax Rate | `0` |
| Fee Commission Rate | `0.05` |

Create three temporary `Quote Line Items` records for a top-level parity test:

| Quote ID | Catalog Key | Size | Quantity | Unit Cost USD | Paid By Player | Paid By Supporter | Paid By Coach |
| --- | --- | --- | ---: | ---: | --- | --- | --- |
| demo-london | Aggregated player cost | person | 1 | 2021.2903225806451 | checked | unchecked | unchecked |
| demo-london | Aggregated supporter cost | person | 1 | 1733.2903225806451 | unchecked | checked | unchecked |
| demo-london | Aggregated coach cost | person | 1 | 1837.2903225806451 | unchecked | unchecked | checked |

This lets you verify the pricing service before importing every workbook line item.
