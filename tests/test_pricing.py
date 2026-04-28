from app.models import (
    ParticipantCounts,
    QuoteAssumptions,
    QuoteLineItem,
    QuotePricingRequest,
)
from app.pricing import price_quote


def test_london_demo_summary_from_aggregated_lines():
    payload = QuotePricingRequest(
        assumptions=QuoteAssumptions(
            quote_id="demo-london",
            program_name="26.03_London_Nike-Surf-Executives-2026_Nike",
            destination="London",
            meal_type="Half Board",
            depart_date="2026-10-01",
            arrive_date="2026-10-01",
            return_date="2026-10-08",
            participants=ParticipantCounts(
                players=25,
                supporters=5,
                coaches=1,
                coordinators=1,
                free_spots=1,
            ),
            player_margin=0.30,
            supporter_margin=0.30,
            coach_margin=0.20,
            tax_rate=0,
            fee_commission_rate=0.05,
        ),
        line_items=[
            QuoteLineItem(
                line_item_id="players",
                catalog_key="Aggregated player cost",
                display_name="Aggregated player cost",
                size="person",
                quantity=1,
                unit_cost_usd=2021.2903225806451,
                paid_by_player=True,
            ),
            QuoteLineItem(
                line_item_id="supporters",
                catalog_key="Aggregated supporter cost",
                display_name="Aggregated supporter cost",
                size="person",
                quantity=1,
                unit_cost_usd=1733.2903225806451,
                paid_by_supporter=True,
            ),
            QuoteLineItem(
                line_item_id="coaches",
                catalog_key="Aggregated coach cost",
                display_name="Aggregated coach cost",
                size="person",
                quantity=1,
                unit_cost_usd=1837.2903225806451,
                paid_by_coach=True,
            ),
        ],
    )

    result = price_quote(payload)

    assert result.nights == 7
    assert result.hotel_meals_included == 7
    assert result.total_participants == 31
    assert result.gross_cost_total == 61036.00
    assert result.player_customer_price == 3031.94
    assert result.supporter_customer_price == 2599.94
    assert result.coach_customer_price == 2411.45
    assert result.forecast_gross_revenue == 91209.60
    assert result.forecast_net_revenue == 25830.22
