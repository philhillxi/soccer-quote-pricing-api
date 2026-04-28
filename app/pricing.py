from .models import (
    LineCalculation,
    QuoteLineItem,
    QuotePricingRequest,
    QuotePricingResult,
)


def money(value: float) -> float:
    return round(value + 1e-9, 2)


def ratio(value: float) -> float:
    return round(value + 1e-12, 6)


def calculate_hotel_meals(meal_type: str, nights: int) -> int:
    if meal_type == "B&B Only":
        return 0
    if meal_type == "Half Board":
        return nights
    if meal_type == "Full Board":
        return nights * 2
    raise ValueError(f"Unsupported meal type: {meal_type}")


def paying_people_for_line(item: QuoteLineItem, players: int, supporters: int, coaches: int) -> int:
    return (
        (players if item.paid_by_player else 0)
        + (supporters if item.paid_by_supporter else 0)
        + (coaches if item.paid_by_coach else 0)
    )


def calculate_line(
    item: QuoteLineItem,
    players: int,
    supporters: int,
    coaches: int,
) -> LineCalculation:
    paying_people = paying_people_for_line(item, players, supporters, coaches)

    if paying_people == 0 and item.quantity > 0:
        raise ValueError(f"Line item has quantity but no paying roles: {item.catalog_key}")

    if item.size == "person":
        total_cost = item.quantity * item.unit_cost_usd * paying_people
    elif item.size == "group":
        total_cost = item.quantity * item.unit_cost_usd
    else:
        raise ValueError(f"Unsupported pricing size: {item.size}")

    cost_per_paying_person = total_cost / paying_people if paying_people else 0

    return LineCalculation(
        line_item_id=item.line_item_id,
        catalog_key=item.catalog_key,
        paying_people=paying_people,
        total_cost=money(total_cost),
        cost_per_paying_person=money(cost_per_paying_person),
        player_cost=money(cost_per_paying_person if item.paid_by_player else 0),
        supporter_cost=money(cost_per_paying_person if item.paid_by_supporter else 0),
        coach_cost=money(cost_per_paying_person if item.paid_by_coach else 0),
    )


def gross_revenue(cost: float, margin: float) -> float:
    if margin >= 1:
        raise ValueError("Margin must be less than 1")
    return cost / (1 - margin)


def price_quote(payload: QuotePricingRequest) -> QuotePricingResult:
    assumptions = payload.assumptions
    participants = assumptions.participants

    days = (assumptions.return_date - assumptions.depart_date).days
    nights = (assumptions.return_date - assumptions.arrive_date).days
    if days < 0 or nights < 0:
        raise ValueError("Return date must be after depart and arrival dates")
    if participants.total_participants <= 0:
        raise ValueError("At least one player, supporter, or coach is required")

    hotel_meals_included = calculate_hotel_meals(assumptions.meal_type, nights)

    line_calculations = [
        calculate_line(
            item,
            participants.players,
            participants.supporters,
            participants.coaches,
        )
        for item in payload.line_items
    ]

    gross_cost_total = money(sum(line.total_cost for line in line_calculations))
    player_gross_cost = money(sum(line.player_cost for line in line_calculations))
    supporter_gross_cost = money(sum(line.supporter_cost for line in line_calculations))
    coach_gross_cost = money(sum(line.coach_cost for line in line_calculations))
    gross_cost_per_person = money(gross_cost_total / participants.total_participants)

    player_gross_rev = gross_revenue(player_gross_cost, assumptions.player_margin)
    supporter_gross_rev = gross_revenue(supporter_gross_cost, assumptions.supporter_margin)
    coach_gross_rev = gross_revenue(coach_gross_cost, assumptions.coach_margin)

    extra_rate = assumptions.tax_rate + assumptions.fee_commission_rate
    player_customer_price = money(player_gross_rev * (1 + extra_rate))
    supporter_customer_price = money(supporter_gross_rev * (1 + extra_rate))
    coach_customer_price = money(coach_gross_rev * (1 + extra_rate))

    tax_fee_total = (
        player_gross_rev * extra_rate * participants.players
        + supporter_gross_rev * extra_rate * participants.supporters
        + coach_gross_rev * extra_rate * participants.coaches
    )

    forecast_gross_revenue = money(
        player_customer_price * participants.players
        + supporter_customer_price * participants.supporters
        + coach_customer_price * participants.coaches
    )
    forecast_net_revenue = money(forecast_gross_revenue - tax_fee_total - gross_cost_total)

    revenue_excluding_taxes_fees = forecast_gross_revenue - tax_fee_total
    gross_margin = (
        ratio(forecast_net_revenue / revenue_excluding_taxes_fees)
        if revenue_excluding_taxes_fees
        else None
    )

    return QuotePricingResult(
        quote_id=assumptions.quote_id,
        days=days,
        nights=nights,
        hotel_meals_included=hotel_meals_included,
        total_participants=participants.total_participants,
        pax=participants.pax,
        gross_cost_total=gross_cost_total,
        gross_cost_per_person=gross_cost_per_person,
        player_gross_cost=player_gross_cost,
        supporter_gross_cost=supporter_gross_cost,
        coach_gross_cost=coach_gross_cost,
        selected_player_margin=assumptions.player_margin,
        selected_supporter_margin=assumptions.supporter_margin,
        selected_coach_margin=assumptions.coach_margin,
        player_customer_price=player_customer_price,
        supporter_customer_price=supporter_customer_price,
        coach_customer_price=coach_customer_price,
        forecast_gross_revenue=forecast_gross_revenue,
        forecast_net_revenue=forecast_net_revenue,
        gross_margin_excluding_taxes_fees=gross_margin,
        line_calculations=line_calculations,
    )
