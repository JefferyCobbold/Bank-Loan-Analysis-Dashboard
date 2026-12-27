# Loan repayment prediction (South German Credit)

Can a lender tell, from what it knows at application time, whether a borrower will repay?
This project compares four models on 1,000 past loans.

## Result

| Model | Cross-validation AUC | Test AUC |
|---|---|---|
| **Logistic regression (chosen)** | 0.768 | 0.829 |
| Random forest | 0.779 | not tested |
| Neural network | 0.769 | not tested |
| Ensemble of the three (soft voting) | 0.774 | 0.842 |

On the 200 test loans (60 bad, 140 good), at a 0.5 threshold:

| | Logistic regression | Ensemble |
|---|---|---|
| Bad loans caught | 31 | 28 |
| Bad loans approved | 29 | 32 |
| Good loans approved | 125 | 126 |
| Good loans rejected | 15 | 14 |
| Precision (bad) | 0.67 | 0.67 |
| Recall (bad) | 0.52 | 0.47 |
| Accuracy | 0.78 | 0.77 |

The ensemble did not improve enough to justify a model that is harder to explain
to a borrower or a credit officer, so logistic regression is the model I would keep.

## Method

- Stratified 80/20 train/test split (`random_state=42`).
- Numbers are standardised and categories one-hot encoded inside a pipeline,
  so nothing is learned from held-out data during cross-validation.
- Settings were chosen by 5-fold grid search on the training data.
  The cross-validation scores come from the same folds, so they are slightly optimistic.
- The test set was used to evaluate logistic regression and, later, the ensemble.
- `personal_status_sex` and `foreign_worker` are left out, to avoid deciding on them.

## Limits

- The loans are from southern Germany, 1973 to 1975. The model cannot be used on
  Ghanaian borrowers; a lender would need to retrain it on its own repayment history.
- Bad loans are heavily over-sampled (30% of the data), so the scores are not
  real-world default probabilities.
- With only 200 test loans, small differences between models may be chance.
- At the 0.5 threshold, about half of the bad loans are still approved. A lender
  should set the threshold from the cost of each kind of mistake.

## Run it

    pip install -r requirements.txt
    python translate.py   # German codes to English labels
    python train.py       # search, compare, test (takes a few minutes)

## Data

South German Credit, UCI Machine Learning Repository,
[doi:10.24432/C5QG88](https://doi.org/10.24432/C5QG88), licensed CC BY 4.0.
I translated the column names and codes into English.
