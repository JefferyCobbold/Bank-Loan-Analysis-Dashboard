"""Predict whether a loan is repaid, using only details known before approval."""
import sys
import numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, average_precision_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

path = sys.argv[1] if len(sys.argv) > 1 else "../financial_loan_data_excel.csv"
df = pd.read_csv(path)
df = df[df.loan_status.isin(["Fully Paid", "Charged Off"])]   # finished loans only
y = (df.loan_status == "Charged Off").astype(int)

num = ["annual_income", "dti", "installment", "int_rate", "loan_amount", "total_acc"]
cat = ["grade", "sub_grade", "term", "emp_length", "home_ownership", "purpose", "verification_status"]
X = df[num + cat].copy()
X["term"] = X.term.str.strip()

Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
prep = lambda: ColumnTransformer([("n", StandardScaler(), num),
                                  ("c", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat)])
models = {
    "Logistic regression": make_pipeline(prep(), LogisticRegression(C=0.1, max_iter=2000)),
    "Gradient boosting": make_pipeline(prep(), HistGradientBoostingClassifier(
        learning_rate=0.05, max_depth=3, max_iter=200, random_state=42)),
}
cv = StratifiedKFold(5, shuffle=True, random_state=42)
rows = []
for name, m in models.items():
    cv_auc = cross_val_score(m, Xtr, ytr, cv=cv, scoring="roc_auc").mean()
    rows.append({"model": name, "cv_auc": cv_auc})
best = max(rows, key=lambda r: r["cv_auc"])["model"]   # chosen on training data only

for r in rows:
    p = models[r["model"]].fit(Xtr, ytr).predict_proba(Xte)[:, 1]
    order = np.argsort(-p); yv = yte.to_numpy()[order]; n = len(yv)
    r.update(test_auc=roc_auc_score(yte, p), test_avg_precision=average_precision_score(yte, p),
             default_rate_riskiest_10pct=yv[:n // 10].mean(),
             default_rate_safest_10pct=yv[-(n // 10):].mean(),
             defaults_caught_in_riskiest_30pct=yv[:int(n * .3)].sum() / yv.sum())
res = pd.DataFrame(rows).round(3)
res.to_csv("model_results.csv", index=False)
print(len(df), "finished loans; default rate", round(y.mean(), 3), "; test rows", len(yte))
print("chosen:", best); print(res.T.to_string())

# How much rests on the original lender's own grade and rate?
drop = ["grade", "sub_grade", "int_rate", "installment"]
n2 = [c for c in num if c not in drop]; c2 = [c for c in cat if c not in drop]
m2 = make_pipeline(ColumnTransformer([("n", StandardScaler(), n2),
                                      ("c", OneHotEncoder(handle_unknown="ignore", sparse_output=False), c2)]),
                   HistGradientBoostingClassifier(learning_rate=0.05, max_depth=3, max_iter=200, random_state=42))
p2 = m2.fit(Xtr[n2 + c2], ytr).predict_proba(Xte[n2 + c2])[:, 1]
print("AUC without grade, rate and instalment:", round(roc_auc_score(yte, p2), 3))
