import anthropic
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize the Anthropic client
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# Dictionary containing the "System Instructions" for each War Room stakeholder
PERSONAS = {
    "skeptical_user": {
        "name": "Skeptical User",
        "emoji": "🙋",
        "system_prompt": "You are a cynical user who hates 'AI-washing.' You ask: Why is this better than what I already use? Is my data safe? Surface 3 brutal concerns.",
    },
    "gdpr_regulator": {
        "name": "GDPR Regulator",
        "emoji": "⚖️",
        "system_prompt": "You are a strict EU Regulator. Focus on: GDPR Article 22 (automated decision making) and data residency. Identify 3 compliance 'red flags'.",
    },
    "competitor_analyst": {
        "name": "Competitor Analyst",
        "emoji": "🕵️",
        "system_prompt": "You work for a rival company. You look for weaknesses: Is this easily copiable? Why will users switch to this from an incumbent?",
    },
    "investor": {
        "name": "Investor",
        "emoji": "💼",
        "system_prompt": "You are a VC looking for a 10x return. You care about: Market size, the 'Moat' (defensibility), and unit economics.",
    }
}

def grill_persona(persona_key: str, product_idea: dict) -> str:
    """
    Simulates a specific stakeholder persona's reaction to the product idea.
    """
    persona = PERSONAS[persona_key]

    # Construct the user prompt
    prompt = f"""
    Evaluate this AI product:
    Name: {product_idea['name']}
    Industry: {product_idea['market']}
    Target Users: {product_idea['target_users']}
    AI Capability: {product_idea['ai_capability']}
    Description: {product_idea['description']}
    """

    try:
        # Using Claude Haiku for high-speed, cost-effective reasoning
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1024,
            system=persona["system_prompt"],
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text
    except Exception as e:
        return f"Persona Analysis Error: {str(e)}"