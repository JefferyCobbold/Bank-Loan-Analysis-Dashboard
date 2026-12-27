"""Assess a microfinance loan application from the applicant's cash flow.

The limits in POLICY are illustrative examples, not any lender's real policy.
Usage: python assess.py sample_applications.csv
"""
import csv
import sys

POLICY = {
    "max_share_of_surplus": 0.50,   # instalment may use at most half of free cash
    "min_months_in_business": 12,
    "max_sales_gap": 0.20,          # stated sales vs. sales seen in records
    "terms_months": (3, 6, 9, 12),
}
NUMBERS = ["stated_monthly_sales", "recorded_monthly_sales", "monthly_stock_cost",
           "monthly_business_expenses", "monthly_household_expenses", "existing_repayments",
           "months_in_business", "requested_amount", "requested_months", "monthly_rate"]


def instalment(amount, monthly_rate, months):
    """Equal monthly instalment on a reducing balance."""
    if monthly_rate == 0:
        return amount / months
    return amount * monthly_rate / (1 - (1 + monthly_rate) ** -months)


def max_amount(payment, monthly_rate, months):
    """Largest loan that a given monthly payment can repay."""
    if monthly_rate == 0:
        return payment * months
    return payment * (1 - (1 + monthly_rate) ** -months) / monthly_rate


def assess(app):
    a = {k: float(app[k]) for k in NUMBERS}
    if any(v < 0 for v in a.values()) or a["requested_amount"] == 0 or a["requested_months"] < 1:
        raise ValueError("amounts cannot be negative, and amount and term must be above zero")

    flags = []
    stated, recorded = a["stated_monthly_sales"], a["recorded_monthly_sales"]
    if stated > 0 and (stated - recorded) / stated > POLICY["max_sales_gap"]:
        flags.append(f"Stated sales are {(stated - recorded) / stated:.0%} above recorded sales")
    if a["months_in_business"] < POLICY["min_months_in_business"]:
        flags.append("Business is younger than the minimum age")

    # Use the lower sales figure, so that unsupported claims do not raise the limit.
    surplus = (min(stated, recorded) - a["monthly_stock_cost"] - a["monthly_business_expenses"]
               - a["monthly_household_expenses"] - a["existing_repayments"])
    affordable = max(surplus, 0) * POLICY["max_share_of_surplus"]
    rate, amount, months = a["monthly_rate"], a["requested_amount"], int(a["requested_months"])
    needed = instalment(amount, rate, months)

    offer, offer_months = 0.0, None
    if affordable > 0:
        if needed <= affordable:
            offer, offer_months = amount, months
        else:
            longer = [t for t in POLICY["terms_months"] if t > months
                      and instalment(amount, rate, t) <= affordable]
            if longer:
                offer, offer_months = amount, longer[0]
            else:
                offer_months = max(months, max(POLICY["terms_months"]))
                offer = min(amount, max_amount(affordable, rate, offer_months))
                offer = offer // 100 * 100   # round down to the nearest 100

    if offer <= 0:
        decision = "DECLINE: no affordable instalment"
    elif flags:
        decision = "REFER: analyst to review the flags"
    elif offer == amount and offer_months == months:
        decision = "RECOMMEND as requested"
    else:
        decision = "RECOMMEND with changed terms"

    return {"applicant": app["applicant"], "decision": decision,
            "free_cash_per_month": round(surplus, 2), "affordable_instalment": round(affordable, 2),
            "requested_instalment": round(needed, 2), "offer_amount": round(offer, 2),
            "offer_months": offer_months if offer > 0 else "",
            "flags": "; ".join(flags)}


def main(path, out="assessments.csv"):
    with open(path, newline="") as f:
        results = [assess(row) for row in csv.DictReader(f)]
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=results[0].keys())
        w.writeheader()
        w.writerows(results)
    for r in results:
        print(r)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "sample_applications.csv")
