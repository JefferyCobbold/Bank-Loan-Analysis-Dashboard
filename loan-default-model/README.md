# Loan Assessment: Repayment Capacity and Default Risk

Two tools for a lender deciding on a loan:

1. **Affordability check** (`assess.py`): tests an applicant's cash flow, flags records that do not match, and recommends an amount and term.
2. **Default risk model** (`train.py`): ranks loans by the risk of not being repaid, learned from past repayments.

They run separately. The model was trained on a different lending dataset, so it is not used to score the sample applicants.

## 1. Affordability check

```
python assess.py sample_applications.csv
```

- Uses the lower of stated and recorded sales.
- Free cash = sales minus stock, business costs, household costs and existing repayments.
- The instalment may take at most half of free cash.
- Flags stated sales more than 20% above records, and businesses under 12 months old.
- Declines, refers to an analyst, or recommends, and saves the results to `assessments.csv`.

The limits are illustrative examples, not any lender's policy. The sample applicants are invented. `monthly_rate` is a decimal (0.04 means 4% a month). Run `pytest` to check the calculations.

## 2. Default risk model

**Data:** 37,478 finished loans from `financial_loan_data_excel.csv` (repaid or charged off; 14.2% charged off). Loans still running are excluded.

**Method:** 80/20 stratified split. Logistic regression and gradient boosting compared by 5-fold cross-validation on the training data only, then scored on the 7,496 held-out loans. Payment totals and dates are excluded because they are only known after lending.

**Results on held-out loans (gradient boosting)**

| Measure | Value |
|---|---|
| ROC AUC | 0.695 |
| Charge-off rate, riskiest 10% | 34.3% |
| Charge-off rate, safest 10% | 3.1% |
| Defaults found in the riskiest 30% | 52.8% |

Full comparison in `model_results.csv`.

Without grade, interest rate and instalment, which a new lender may not have, AUC falls to 0.661.

**Limitations**
- This ranks risk. It does not say for certain who will repay, and should support an analyst, not replace one.
- Grade and interest rate were set by the original lender, so the model leans on that lender's own assessment.
- The split is random, not by date. All loans were issued in 2021.
- A different lender needs the model retrained and re-tested on its own repayment history.

**Run:** `pip install -r requirements.txt`, then `python train.py` from this folder.
