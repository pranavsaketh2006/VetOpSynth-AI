import os
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
PALETTE = ["#0E7C86", "#22D3EE", "#0B1F3A", "#5EEAD4", "#F59E0B", "#10B981", "#64748B"]
BREEDS = {"Dog": ["Labrador", "Beagle", "German Shepherd", "Pug", "Indie"],
          "Cat": ["Persian", "Siamese", "Maine Coon", "Indie Cat"],
          "Rabbit": ["Holland Lop", "Mini Rex", "Dutch"],
          "Bird": ["Parrot", "Cockatiel", "Budgerigar"],
          "Hamster": ["Syrian", "Dwarf"]}
STATUSES = ["Completed", "Cancelled", "Rescheduled", "No-Show", "Scheduled"]
ROUTINE = ["Routine Checkup", "Vaccination", "Dental Cleaning", "Follow-up", "Skin Consultation", "Minor Surgery"]
# category: (base cost, fictional diagnoses, fictional medications)
CATS = {"Preventive Care": (600, ["Annual wellness", "Vaccination due"], ["Vaccine booster", "Deworming tablet"]),
        "Dental": (1500, ["Plaque buildup", "Gingivitis (sample)"], ["Dental rinse", "None"]),
        "Dermatology": (1100, ["Skin irritation", "Mild allergy (sample)"], ["Topical cream", "Antihistamine"]),
        "Diagnostics": (1800, ["Lab work review", "Imaging follow-up"], ["None", "Supplement"]),
        "Surgery": (6000, ["Minor wound repair", "Elective procedure"], ["Analgesic", "Antibiotic course"]),
        "Emergency Care": (4500, ["Acute trauma (sample)", "Acute distress (sample)"], ["IV fluids", "Analgesic"]),
        "Emergency Surgery": (9000, ["Critical injury (sample)", "Obstruction (sample)"], ["Anaesthetic", "Antibiotic course"])}
ROUTINE_CATS = ["Preventive Care", "Dental", "Dermatology", "Diagnostics", "Surgery"]
EMERG_CATS = ["Emergency Care", "Emergency Surgery"]
DEFAULT = dict(size=500, seed=42, animal_mix={"Dog": .5, "Cat": .3, "Rabbit": .1, "Bird": .1}, emergency_rate=.08,
               cancel_rate=.1, unpaid_rate=.15, cost_mult=1.0, emergency_surcharge=.5)
SCENARIOS = {
 "Normal Clinic Day": ("Baseline mix of routine visits with modest cancellations and unpaid bills.", {}),
 "Busy Veterinary Clinic": ("Higher volume and heavier workload; more no-shows and pending bills.", dict(size=1000, cancel_rate=.14, unpaid_rate=.2)),
 "Emergency-Heavy Clinic": ("Many emergency cases, emergency treatment categories and higher surcharges.", dict(emergency_rate=.35, emergency_surcharge=.9, cost_mult=1.15)),
 "High Appointment Cancellation": ("Cancellation rate 35%, with more rescheduled visits.", dict(cancel_rate=.35)),
 "Mixed Animal Population": ("Even spread across dogs, cats, rabbits, birds and hamsters.", dict(animal_mix={"Dog": .25, "Cat": .25, "Rabbit": .17, "Bird": .17, "Hamster": .16})),
 "High Revenue Clinic": ("Premium pricing (x1.6) and few unpaid bills.", dict(cost_mult=1.6, unpaid_rate=.05)),
 "Payment Delay Scenario": ("45% of bills unpaid, pending, partial or overdue.", dict(unpaid_rate=.45)),
 "Custom Scenario": ("Set every parameter yourself.", {})}

def clean(c):
    """Validate/clamp any configuration (AI-produced or manual). Never executes anything."""
    d = {**DEFAULT, **{k: v for k, v in c.items() if v is not None}}
    d["size"] = min(5000, max(100, int(d["size"])))
    d["seed"] = int(d["seed"])
    mix = {k: max(0.0, float(v)) for k, v in d["animal_mix"].items() if k in BREEDS}
    d["animal_mix"] = mix if sum(mix.values()) > 0 else dict(DEFAULT["animal_mix"])
    for k, lo, hi in [("emergency_rate", 0, .6), ("cancel_rate", 0, .5), ("unpaid_rate", 0, .8), ("cost_mult", .5, 3), ("emergency_surcharge", 0, 2)]:
        d[k] = round(min(hi, max(lo, float(d[k]))), 3)
    return d
