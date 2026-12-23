from dotenv import load_dotenv
load_dotenv()
import ai_engine

print("key found:", ai_engine.available())
try:
    print(ai_engine.interpret("300 records, mostly cats, lots of unpaid bills"))
except Exception as e:
    print(type(e).__name__, e)
    if hasattr(e, "read"):
        print(e.read().decode())