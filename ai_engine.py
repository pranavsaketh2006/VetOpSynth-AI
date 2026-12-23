import os, json, urllib.request
import config as C

PROPS = {"size": "INTEGER", "dog": "NUMBER", "cat": "NUMBER", "rabbit": "NUMBER", "bird": "NUMBER", "hamster": "NUMBER",
         "emergency_rate": "NUMBER", "cancel_rate": "NUMBER", "unpaid_rate": "NUMBER", "cost_multiplier": "NUMBER", "summary": "STRING"}
SCHEMA = {"type": "OBJECT", "properties": {k: {"type": v} for k, v in PROPS.items()}, "required": list(PROPS)}
SYS = ("You configure a synthetic veterinary-clinic data generator. Convert the user's request into the JSON schema. "
       "Animal fields are percentages summing to 100. Rates are fractions 0-1. cost_multiplier 1.0 is normal pricing. "
       "size is the number of appointments. summary is one sentence describing your interpretation. Output only the schema.")

def available(): return bool(os.getenv("GEMINI_API_KEY"))

def _call(text):
    key = os.environ["GEMINI_API_KEY"]
    try:  # official SDK
        from google import genai
        from google.genai import types
        r = genai.Client(api_key=key).models.generate_content(model=C.MODEL, contents=text, config=types.GenerateContentConfig(
            system_instruction=SYS, response_mime_type="application/json", response_schema=SCHEMA, temperature=.2))
        return r.text
    except ImportError:  # SDK blocked/unavailable -> plain REST call
        body = {"systemInstruction": {"parts": [{"text": SYS}]}, "contents": [{"parts": [{"text": text}]}],
                "generationConfig": {"responseMimeType": "application/json", "responseSchema": SCHEMA, "temperature": .2}}
        req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{C.MODEL}:generateContent",
            json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": key})
        return json.load(urllib.request.urlopen(req, timeout=60))["candidates"][0]["content"]["parts"][0]["text"]

def interpret(prompt, default_size=500):
    p = json.loads(_call(f"{prompt}\n(Default size if unspecified: {default_size})"))  # data only, never executed
    cfg = C.clean(dict(size=p["size"], emergency_rate=p["emergency_rate"], cancel_rate=p["cancel_rate"], unpaid_rate=p["unpaid_rate"],
        cost_mult=p["cost_multiplier"], animal_mix={"Dog": p["dog"], "Cat": p["cat"], "Rabbit": p["rabbit"], "Bird": p["bird"], "Hamster": p["hamster"]}))
    return cfg, str(p.get("summary", ""))