import os, json, time, urllib.request
from dotenv import load_dotenv
load_dotenv()
key = os.environ["GEMINI_API_KEY"]
H = {"Content-Type": "application/json", "x-goog-api-key": key}

req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models?pageSize=100", headers=H)
models = [m["name"].split("/")[1] for m in json.load(urllib.request.urlopen(req, timeout=30))["models"]
          if "generateContent" in m.get("supportedGenerationMethods", []) and "flash" in m["name"]]
print("Flash models available to you:", *models, sep="\n  ")

for m in models[:8]:
    body = json.dumps({"contents": [{"parts": [{"text": "Say OK"}]}]}).encode()
    t = time.time()
    try:
        r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", body, H)
        urllib.request.urlopen(r, timeout=20)
        print(f"{m}: OK in {time.time()-t:.1f}s")
    except Exception as e:
        print(f"{m}: {type(e).__name__} {getattr(e, 'code', '')}")