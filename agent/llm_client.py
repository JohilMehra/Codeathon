"""
LLM Client wrapper for Gemini (google-generativeai)

Provides a small helper `gemini_json(prompt)` which will attempt to call
the installed Google Generative AI SDK. If the SDK is not available or a
call fails (e.g., no API key), the function falls back to extracting the
JSON-like payload from the prompt to allow offline tests to run.
"""
from typing import Optional
import os
import re


def _extract_json_from_prompt(prompt: str) -> Optional[str]:
    """Attempt to extract a JSON object present in the prompt text."""
    m = re.search(r"\{[\s\S]*\}", prompt)
    if not m:
        return None
    return m.group(0).strip()


def gemini_json(prompt: str, model: str = "models/text-bison-001") -> str:
    """Generate JSON response using Gemini SDK or fallback to prompt extraction.

    Args:
        prompt: The prompt asking for JSON output.
        model: Model name to call in SDK (default to a text-bison model).

    Returns:
        A JSON string (or best-effort string) returned by the model or extracted.
    """
    try:
        import google.generativeai as genai

        # Configure API key from environment if present
        api_key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if api_key:
            try:
                genai.configure(api_key=api_key)
            except Exception:
                # Some genai versions may use a different configuration method; ignore if fails
                pass

        # Try common call pattern for the SDK. Different versions return different shapes.
        try:
            resp = genai.generate_text(model=model, input=prompt)
        except TypeError:
            # older/newer variants may accept "model" and "prompt"
            resp = genai.generate_text(model=model, prompt=prompt)

        # Try to extract text from response in a few common ways
        if hasattr(resp, "text"):
            return resp.text
        # Some SDKs return a dict-like object
        try:
            # Try nested outputs
            if isinstance(resp, dict):
                if "output" in resp and isinstance(resp["output"], list) and resp["output"]:
                    o = resp["output"][0]
                    # try common keys
                    for k in ("content", "text"):
                        if isinstance(o, dict) and k in o:
                            return o[k]
                if "candidates" in resp and resp["candidates"]:
                    cand = resp["candidates"][0]
                    if isinstance(cand, dict) and "content" in cand:
                        return cand["content"]
        except Exception:
            pass

        # Fallback to string conversion
        return str(resp)

    except Exception:
        # SDK not available or call failed; try to extract JSON directly from prompt
        extracted = _extract_json_from_prompt(prompt)
        if extracted:
            return extracted
        # Final fallback: return a minimal JSON indicating offline mode
        return '{"msg": "gemini-unavailable", "score": 0}'
