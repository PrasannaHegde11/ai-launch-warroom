import anthropic
import os

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def generate_memo(product_idea, results_text, scores):
    """
    Synthesizes war room feedback into a professional C-Suite memo.
    """
    memo_prompt = f"""
    You are the Chief Product Officer. Draft a formal Strategy Memo for the Board of Directors.

    PRODUCT: {product_idea['name']}
    READINESS SCORE: {scores.get('trust', 5)}/10 Trust, {scores.get('compliance', 5)}/10 Compliance

    WAR ROOM FEEDBACK LOG:
    {results_text}

    MEMO STRUCTURE:
    1. SUMMARY: High-level overview of the launch readiness.
    2. CRITICAL FRICTION POINTS: What did the stakeholders hate most?
    3. MITIGATION PLAN: What specific product changes will fix these issues?
    4. FINAL RECOMMENDATION: Clear Go/No-Go.

    Tone: Decisive, professional, and data-driven.
    """

    try:
        # Using Claude Sonnet for high-quality memo drafting
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=2048,
            messages=[{"role": "user", "content": memo_prompt}]
        )
        return response.content[0].text
    except Exception as e:
        return f"Memo Generation Error: {str(e)}"