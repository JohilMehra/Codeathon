from agent.llm_client import gemini_json

prompt = """
Return ONLY JSON:
{
  "msg": "Gemini working",
  "score": 5
}
"""

print(gemini_json(prompt))
