"""Predict loan repayment on the South German Credit data."""
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix,
                             precision_recall_fscore_support, roc_auc_score)
from sklearn.model_selection import GridSearchCV, cross_val_score, train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

df = pd.read_csv("south_german_credit_english.csv")
X = df.drop(columns=["credit_risk", "personal_status_sex", "foreign_worker"])
y = (df["credit_risk"] == "good").astype(int)   # 1 = good, 0 = bad
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

numbers = ["duration_months", "amount", "age"]
categories = [c for c in X.columns if c not in numbers]
prep = make_column_transformer(
    (StandardScaler(), numbers),
    (OneHotEncoder(handle_unknown="ignore"), categories))


def search(estimator, params):
    grid = GridSearchCV(make_pipeline(prep, estimator), params,
                        cv=5, scoring="roc_auc", n_jobs=-1)
    return grid.fit(X_train, y_train).best_estimator_


logistic = search(LogisticRegression(max_iter=1000), {
    "logisticregression__C": [0.01, 0.03, 0.1, 0.3, 1, 3, 10],
    "logisticregression__class_weight": [None, "balanced"]})
forest = search(RandomForestClassifier(n_estimators=300, random_state=42), {
    "randomforestclassifier__max_depth": [4, 6, 10, None],
    "randomforestclassifier__min_samples_leaf": [1, 5, 10]})
network = search(MLPClassifier(max_iter=2000, random_state=42), {
    "mlpclassifier__hidden_layer_sizes": [(4,), (8,), (16,), (32,), (16, 8)],
    "mlpclassifier__alpha": [0.01, 0.1, 1, 3, 10],
    "mlpclassifier__learning_rate_init": [0.001, 0.01]})
ensemble = VotingClassifier([("logistic", logistic), ("forest", forest),
                             ("neural_net", network)], voting="soft")

models = {"Logistic regression": logistic, "Random forest": forest,
          "Neural network": network, "Ensemble": ensemble}
tested = ["Logistic regression", "Ensemble"]

comparison, details = {}, {}
for name, m in models.items():
    cv = cross_val_score(m, X_train, y_train, cv=5, scoring="roc_auc").mean()
    comparison[name] = {"CV AUC": round(cv, 3), "Test AUC": "not tested"}
    if name in tested:
        m.fit(X_train, y_train)
        prob = m.predict_proba(X_test)[:, 1]
        pred = m.predict(X_test)
        comparison[name]["Test AUC"] = round(roc_auc_score(y_test, prob), 3)
        tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
        p, r, f, _ = precision_recall_fscore_support(y_test, pred, labels=[0, 1])
        details[name] = {
            "Bad loans caught": tn, "Bad loans approved": fp,
            "Good loans approved": tp, "Good loans rejected": fn,
            "Precision (bad)": round(p[0], 2), "Recall (bad)": round(r[0], 2),
            "F1 (bad)": round(f[0], 2), "Precision (good)": round(p[1], 2),
            "Recall (good)": round(r[1], 2), "F1 (good)": round(f[1], 2),
            "Accuracy": round(accuracy_score(y_test, pred), 2)}

comparison = pd.DataFrame(comparison).T
details = pd.DataFrame(details, dtype=object)
print(comparison.to_string())
print()
print(details.to_string())
comparison.to_csv("model_comparison.csv")
details.to_csv("test_results.csv")
