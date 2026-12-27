"""Turn SouthGermanCredit.asc into an English CSV."""
import pandas as pd

df = pd.read_csv("SouthGermanCredit.asc", sep=" ")

columns = {
    "laufkont": "checking_status", "laufzeit": "duration_months", "moral": "credit_history",
    "verw": "purpose", "hoehe": "amount", "sparkont": "savings",
    "beszeit": "employment_duration", "rate": "installment_rate_pct_income",
    "famges": "personal_status_sex", "buerge": "other_debtors",
    "wohnzeit": "years_at_residence", "verm": "property", "alter": "age",
    "weitkred": "other_installment_plans", "wohn": "housing", "bishkred": "credits_at_bank",
    "beruf": "job", "pers": "people_liable", "telef": "telephone",
    "gastarb": "foreign_worker", "kredit": "credit_risk",
}

def labels(*names, start=1):
    return dict(enumerate(names, start))

codes = {
    "laufkont": labels("no checking account", "below 0 DM", "0 to under 200 DM",
                       "200 DM or more / salary for 1+ year"),
    "moral": labels("past payment delays", "critical account / credits elsewhere",
                    "no credits or all repaid", "existing credits repaid so far",
                    "all credits at this bank repaid", start=0),
    "verw": labels("other", "new car", "used car", "furniture/equipment", "radio/television",
                   "domestic appliances", "repairs", "education", "vacation", "retraining",
                   "business", start=0),
    "sparkont": labels("unknown / no savings", "below 100 DM", "100 to under 500 DM",
                       "500 to under 1000 DM", "1000 DM or more"),
    "beszeit": labels("unemployed", "under 1 year", "1 to under 4 years",
                      "4 to under 7 years", "7 years or more"),
    "rate": labels("35% or more", "25% to under 35%", "20% to under 25%", "under 20%"),
    "famges": labels("male: divorced/separated", "female: non-single, or male: single",
                     "male: married/widowed", "female: single"),
    "buerge": labels("none", "co-applicant", "guarantor"),
    "wohnzeit": labels("under 1 year", "1 to under 4 years", "4 to under 7 years", "7 years or more"),
    "verm": labels("unknown / no property", "car or other", "savings agreement / life insurance",
                   "real estate"),
    "weitkred": labels("bank", "stores", "none"),
    "wohn": labels("free", "rent", "own"),
    "bishkred": labels("1", "2 to 3", "4 to 5", "6 or more"),
    "beruf": labels("unemployed / unskilled non-resident", "unskilled resident",
                    "skilled employee / official", "manager / self-employed / highly qualified"),
    "pers": labels("3 or more", "0 to 2"),
    "telef": labels("no", "yes"),
    "gastarb": labels("yes", "no"),
    "kredit": labels("bad", "good", start=0),
}

for col, mapping in codes.items():
    df[col] = df[col].map(mapping)
assert not df.isna().any().any(), "a code has no label"
df.rename(columns=columns).to_csv("south_german_credit_english.csv", index=False)
