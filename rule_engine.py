import pandas as pd


class RuleEngine:

    def __init__(self, csv_file):
        self.df = pd.read_csv(csv_file)

        # Convert numeric columns
        numeric_cols = [
            "Debt Ratio",
            "Net Profit Margin",
            "Asset Turnover"
        ]

        for col in numeric_cols:
            self.df[col] = (
                self.df[col]
                .astype(str)
                .str.replace(",", ".", regex=False)
                .astype(float)
            )

    def analyze_company(self, company_name):

        company = self.df[
            self.df["Company"].astype(str).str.strip().str.lower()
            == company_name.strip().lower()
        ]

        if company.empty:
            return None

        # Correct column name
        company = company.sort_values("Year")

        score = 0
        triggered_rules = []

        debt = company["Debt Ratio"].tolist()
        profit = company["Net Profit Margin"].tolist()
        asset = company["Asset Turnover"].tolist()

        # Rule 1
        if debt[-1] > debt[0]:
            score += 1
            triggered_rules.append(
                "Debt ratio increased over time."
            )

        # Rule 2
        if profit[-1] < profit[0]:
            score += 1
            triggered_rules.append(
                "Net profit margin declined."
            )

        # Rule 3
        if asset[-1] < 1:
            score += 1
            triggered_rules.append(
                "Low asset turnover."
            )

        # Rule 4
        if debt[-1] > 0.70:
            score += 1
            triggered_rules.append(
                "Debt ratio above 70%."
            )

        # Rule 5
        if profit[-1] < 0.05:
            score += 1
            triggered_rules.append(
                "Very low profit margin."
            )

        # Risk Level
        if score <= 1:
            risk = "Low"
        elif score <= 3:
            risk = "Medium"
        else:
            risk = "High"

        latest = company.iloc[-1]

        return {
            "company": latest["Company"],
            "risk_score": score,
            "risk_level": risk,
            "triggered_rules": triggered_rules,
            "financial_ratios": {
                "Debt Ratio": latest["Debt Ratio"],
                "Net Profit Margin": latest["Net Profit Margin"],
                "Asset Turnover": latest["Asset Turnover"]
            }
        }