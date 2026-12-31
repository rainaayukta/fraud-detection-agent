import os
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    timeout=25,
    max_retries=0,
)

MODEL = "openrouter/free"  # auto-picks a currently available free model

# Tried in order, after MODEL, if a model is rate-limited, down, or
# returns an error. We loop over these ourselves instead of relying on
# OpenRouter's built-in "models" fallback field, which didn't reliably
# fail over on the free tier.
FALLBACK_MODELS = [
    "openai/gpt-oss-120b:free",
    "google/gemma-4-31b-it:free",
    "google/gemma-4-26b-a4b-it:free",
    # The :free versions of these were removed (404). The paid versions
    # are cheap and only work if the account has credits.
    "qwen/qwen3.8-27b",
    "z-ai/glm-5.2",
]


def explain(result):

    rules = "\n".join(result["triggered_rules"])
    if not rules:
        rules = "No suspicious rules were triggered."

    prompt = f"""
You are a financial fraud analysis assistant.

The fraud prediction has already been made by a rule-based system.

Fraud Risk: {result['risk_level']}
Risk Score: {result['risk_score']}

Triggered Rules:
{rules}

Financial Ratios:
Debt Ratio: {result['financial_ratios']['Debt Ratio']}
Net Profit Margin: {result['financial_ratios']['Net Profit Margin']}
Asset Turnover: {result['financial_ratios']['Asset Turnover']}

Explain in simple English in 4-5 sentences.
Do not make any new prediction.
"""

    message, errors = _try_models(prompt)
    if message:
        return message

    # OpenRouter's free tier ($0 in purchased credits) shares a single
    # 20-requests/minute limit across ALL ":free" models on the account,
    # not per model. So if every model failed with a 429, it's almost
    # always the per-minute limit, not the models themselves - wait a
    # bit and try the whole list exactly once more before giving up.
    # Retry a couple of times if any model was rate-limited (429),
    # even if others failed for other reasons like 404 or 402.
    for wait in (8, 15):
        if not (errors and any("429" in e for e in errors)):
            break
        time.sleep(wait)
        message, errors = _try_models(prompt)
        if message:
            return message

    details = "\n".join(errors)
    return (
        "Couldn't get an explanation. OpenRouter's free tier limits a "
        "$0-credit account to 20 requests/minute and 50/day, SHARED "
        "across every free model - so when one model is rate-limited, "
        "they usually all are, and switching models doesn't help. "
        "Wait a minute and try 'why' again, or add credits at "
        "https://openrouter.ai/settings/integrations to raise the "
        "daily cap to 1,000 requests.\n\n"
        f"Details:\n{details}"
    )


def _try_models(prompt):
    """Try MODEL, then each FALLBACK_MODELS entry in order.

    Returns (message, errors). message is None if every model failed
    or returned nothing usable, and errors then holds one entry per
    attempt describing what went wrong.
    """

    models_to_try = [MODEL] + FALLBACK_MODELS
    errors = []

    for model_name in models_to_try:
        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {
                        "role": "system",
                        "content": "You explain fraud analysis results."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=500,
            )

            message = response.choices[0].message.content

            if message:
                return message, None

            errors.append(f"{model_name}: empty response (likely truncated)")

        except Exception as e:
            errors.append(f"{model_name}: {e}")
            continue

    return None, errors