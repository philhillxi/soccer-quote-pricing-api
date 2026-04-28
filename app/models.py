from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


Role = Literal["player", "supporter", "coach"]
PricingSize = Literal["person", "group"]
MealType = Literal["B&B Only", "Half Board", "Full Board"]


class ParticipantCounts(BaseModel):
    players: int = Field(ge=0)
    supporters: int = Field(ge=0)
    coaches: int = Field(ge=0)
    coordinators: int = Field(default=0, ge=0)
    free_spots: int = Field(default=0, ge=0)

    @property
    def total_participants(self) -> int:
        return self.players + self.supporters + self.coaches

    @property
    def pax(self) -> int:
        return self.total_participants + self.coordinators


class QuoteAssumptions(BaseModel):
    quote_id: str
    program_name: str | None = None
    destination: str | None = None
    target_budget_per_player: float | None = None
    meal_type: MealType = "B&B Only"
    depart_date: date
    arrive_date: date
    return_date: date
    participants: ParticipantCounts
    player_margin: float = Field(ge=0, lt=1)
    supporter_margin: float = Field(ge=0, lt=1)
    coach_margin: float = Field(ge=0, lt=1)
    tax_rate: float = Field(default=0, ge=0)
    fee_commission_rate: float = Field(default=0, ge=0)


class QuoteLineItem(BaseModel):
    line_item_id: str
    catalog_key: str
    display_name: str
    section: Literal["activities", "coordinator", "foc", "supplement"] = "activities"
    size: PricingSize
    quantity: float = Field(ge=0)
    unit_cost_usd: float = Field(ge=0)
    paid_by_player: bool = False
    paid_by_supporter: bool = False
    paid_by_coach: bool = False


class QuotePricingRequest(BaseModel):
    assumptions: QuoteAssumptions
    line_items: list[QuoteLineItem]


class LineCalculation(BaseModel):
    line_item_id: str
    catalog_key: str
    paying_people: int
    total_cost: float
    cost_per_paying_person: float
    player_cost: float
    supporter_cost: float
    coach_cost: float


class QuotePricingResult(BaseModel):
    quote_id: str
    days: int
    nights: int
    hotel_meals_included: int
    total_participants: int
    pax: int
    gross_cost_total: float
    gross_cost_per_person: float
    player_gross_cost: float
    supporter_gross_cost: float
    coach_gross_cost: float
    selected_player_margin: float
    selected_supporter_margin: float
    selected_coach_margin: float
    player_customer_price: float
    supporter_customer_price: float
    coach_customer_price: float
    forecast_gross_revenue: float
    forecast_net_revenue: float
    gross_margin_excluding_taxes_fees: float | None
    line_calculations: list[LineCalculation]


class PriceQuoteToolRequest(BaseModel):
    quote_id: str
