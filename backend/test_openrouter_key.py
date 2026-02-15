"""
Quick test: call OpenRouter with your key to see the raw response.
Run: python test_openrouter_key.py  (or: venv\\Scripts\\python test_openrouter_key.py)
"""
import json

try:
    import httpx
except ImportError:
    print("Install: pip install httpx")
    exit(1)

from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, OPENROUTER_MODEL

URL = f"{OPENROUTER_BASE_URL.rstrip('/')}/chat/completions"
headers = {
    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "http://localhost:3000",
    "X-Title": "Study Plan Generator",
}
payload = {
    "model": OPENROUTER_MODEL,
    "messages": [{"role": "user", "content": "Reply with exactly: OK"}],
    "max_tokens": 10,
}

def main():
    print("Model:", OPENROUTER_MODEL)
    print("URL:", URL)
    print("Key (first 12 chars):", (OPENROUTER_API_KEY or "")[:12] + "...")
    print()
    try:
        r = httpx.post(URL, headers=headers, json=payload, timeout=30.0)
        print("Status:", r.status_code)
        print("Response:", r.text[:500])
        if r.status_code == 200:
            data = r.json()
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            print("\n-> Content:", content)
        else:
            try:
                err = r.json()
                print("-> Error body:", json.dumps(err, indent=2))
            except Exception:
                pass
    except Exception as e:
        print("Exception:", e)

if __name__ == "__main__":
    main()
