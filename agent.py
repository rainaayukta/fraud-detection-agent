from llm_explainer import explain
from rule_engine import RuleEngine

engine = RuleEngine("financial_ratios.csv")

print("=" * 50)
print("🤖 FRAUD DETECTION AI AGENT")
print("=" * 50)
print("Commands:")
print("- analyze")
print("- why")
print("- show financial ratios")
print("- exit\n")

last_result = None

while True:

    user = input("You: ").strip().lower()

    if user == "exit":
        print("Agent: Goodbye!")
        break

    elif user == "analyze":

        company = input("Enter company name: ")

        last_result = engine.analyze_company(company)

        if last_result is None:
            print("Agent: Company not found.")

        else:
            print("\n========== ANALYSIS ==========")
            print("Company :", last_result["company"])
            print("Fraud Risk :", last_result["risk_level"])
            print("Risk Score :", last_result["risk_score"])

            print("\nTriggered Rules:")
            if last_result["triggered_rules"]:
                for rule in last_result["triggered_rules"]:
                    print("-", rule)
            else:
                print("None")

    elif user == "why":

        if last_result is None:
            print("Agent: Please analyze a company first.")

        else:
            print("\nGenerating AI explanation...\n")

            explanation = explain(last_result)

            print("AI Explanation:")
            print(explanation)

    elif user == "show financial ratios":

        if last_result is None:
            print("Agent: Please analyze a company first.")

        else:
            print("\nFinancial Ratios:")

            for key, value in last_result["financial_ratios"].items():
                print(f"{key}: {value}")

    else:
        print("Agent: Unknown command.")