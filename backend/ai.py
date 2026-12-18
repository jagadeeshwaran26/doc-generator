"""One reusable function to talk to the AI. Falls back to demo mode with no key."""
import os
import requests

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
KEY = os.getenv("GEMINI_API_KEY", "")


def ask(prompt: str) -> str:
    if not KEY:
        return "(demo mode: set GEMINI_API_KEY to get real AI output)"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    try:
        r = requests.post(
            url, params={"key": KEY}, timeout=60,
            json={"contents": [{"parts": [{"text": prompt}]}]},
        )
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as e:  # keep the app alive if the API fails or rate limits
        return f"(AI error: {e})"


def describe_function(code: str) -> str:
    return ask(
        "Write a short docstring (1 to 3 sentences, no quotes, no code fences) "
        "explaining what this Python function does:\n\n" + code[:3000]
    )


def write_readme(project_summary: str) -> str:
    return ask(
        "Write a clear README.md in Markdown for this project with these sections: "
        "Overview, Features, Installation, Usage. Base it only on this summary:\n\n"
        + project_summary[:8000]
    )


def write_api_docs(routes_text: str) -> str:
    if not routes_text.strip():
        return "No API routes found."
    return ask(
        "Write API documentation in Markdown for these routes. For each, give the "
        "purpose, and say what it likely accepts and returns:\n\n" + routes_text[:6000]
    )
