import pytest
from assess import assess, instalment, max_amount

BASE = dict(applicant="T", stated_monthly_sales=10000, recorded_monthly_sales=10000,
            monthly_stock_cost=5000, monthly_business_expenses=1000,
            monthly_household_expenses=1000, existing_repayments=0, months_in_business=36,
            requested_amount=3000, requested_months=6, monthly_rate=0.04)


def test_instalment_and_max_amount_are_inverses():
    assert max_amount(instalment(5000, 0.04, 9), 0.04, 9) == pytest.approx(5000)


def test_affordable_request_is_recommended():
    assert assess(BASE)["decision"] == "RECOMMEND as requested"


def test_no_free_cash_is_declined():
    assert assess({**BASE, "monthly_household_expenses": 5000})["decision"].startswith("DECLINE")


def test_unsupported_sales_are_flagged():
    assert assess({**BASE, "recorded_monthly_sales": 7500})["decision"].startswith("REFER")


def test_offer_never_exceeds_affordable_instalment():
    r = assess({**BASE, "requested_amount": 50000})
    assert instalment(r["offer_amount"], 0.04, r["offer_months"]) <= r["affordable_instalment"]


def test_negative_input_is_rejected():
    with pytest.raises(ValueError):
        assess({**BASE, "monthly_stock_cost": -1})
