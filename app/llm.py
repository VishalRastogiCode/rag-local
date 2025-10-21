from typing import List, Dict
from .settings import LLM_PROVIDER, LLM_MODEL, OPENAI_API_KEY

def chat(messages: List[Dict[str,str]]) -> str:
    # Minimal LLM wrapper with graceful fallback
    if LLM_PROVIDER.lower() == "openai" and OPENAI_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=OPENAI_API_KEY)
            resp = client.chat.completions.create(
                model=LLM_MODEL,
                messages=messages,
                temperature=0.2,
            )
            return resp.choices[0].message.content
        except Exception as e:
            # Fall through to extractive summary if OpenAI call fails
            pass

    # Fallback: simple extractive "answer" from context (no external calls)
    # Find the user message which contains the formatted prompt
    user = next((m["content"] for m in messages if m.get("role")=="user"), "")
    # Return top of context as a crude extractive summary
    lines = user.splitlines()
    head = []
    for line in lines[::-1]:
        if line.strip() == "Context:":
            break
        head.append(line)
        if len(head) > 40:
            break
    head = head[::-1]
    return "LLM not configured; returning top retrieved snippets:\n" + "\n".join(head[:12])
