import anthropic
import os
import json

# Initialize the Anthropic client
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def calculate_scores(product_idea, feedback_results):
    """
    Analyzes War Room feedback and returns a quantitative readiness score.
    """
    scoring_prompt = f"""
    You are a Senior Product Operations Analyst. Based on the provided War Room feedback,
    rate this AI product idea on a scale of 1-10 for the following metrics:
    1. trust (User Trust)
    2. compliance (Regulatory Risk)
    3. moat (Competitive Advantage)
    4. viability (Business Model Strength)

    Product Name: {product_idea['name']}
    Feedback Summary: {feedback_results}

    RESPONSE INSTRUCTIONS:
    Return ONLY a valid JSON object. No extra text or explanations.
    Format: {{"trust": 7, "compliance": 5, "moat": 8, "viability": 6, "reasoning": "short summary"}}
    """

    try:
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=512,
            messages=[{"role": "user", "content": scoring_prompt}]
        )

        # Strip potential markdown formatting (```json ... ```)
        clean_json = response.content[0].text.strip().replace("```json", "").replace("```", "")
        return json.loads(clean_json)

    except Exception as e:
        # Graceful degradation: Return neutral scores if the API fails
        return {
            "trust": 5,
            "compliance": 5,
            "moat": 5,
            "viability": 5,
            "reasoning": f"System Alert: Scoring engine fell back to defaults. Error: {str(e)}"
        }