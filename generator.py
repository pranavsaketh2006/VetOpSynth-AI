import numpy as np, pandas as pd
from datetime import date, timedelta
from faker import Faker
import config as C

def generate(cfg):
    s = int(cfg["seed"]); rng = np.random.default_rng(s); Faker.seed(s); fk = Faker("en_IN")
    n = int(cfg["size"]); em, ca, un = cfg["emergency_rate"], cfg["cancel_rate"], cfg["unpaid_rate"]
    types = list(cfg["animal_mix"]); pr = np.array([cfg["animal_mix"][t] for t in types], float); pr /= pr.sum()
    npat, nv = max(10, int(n * .6)), int(np.clip(n // 40, 4, 30))
    pid = [f"P{i:05d}" for i in range(1, npat + 1)]; at = rng.choice(types, npat, p=pr)
    P = pd.DataFrame({"patient_id": pid, "owner_name": [fk.name() for _ in pid], "owner_contact": [fk.phone_number() for _ in pid],
        "animal_name": [fk.first_name() for _ in pid], "animal_type": at, "breed": [str(rng.choice(C.BREEDS[t])) for t in at],
        "age": rng.integers(1, 16, npat), "gender": rng.choice(["Male", "Female"], npat),
        "registration_date": [fk.date_between("-6y", "-100d").isoformat() for _ in pid]})
    vid = [f"V{i:03d}" for i in range(1, nv + 1)]
    spec = ["General Practice", "Surgery", "Dermatology", "Dentistry", "Emergency & Critical Care", "Exotics"]
    V = pd.DataFrame({"veterinarian_id": vid, "veterinarian_name": ["Dr. " + fk.name() for _ in vid],
        "specialization": [spec[i % len(spec)] for i in range(nv)], "experience_years": rng.integers(1, 30, nv),
        "availability_status": rng.choice(["Available", "In Surgery", "On Leave"], nv, p=[.7, .2, .1])})
    ids = [f"A{i:06d}" for i in range(1, n + 1)]; emerg = rng.random(n) < em
    typ = np.where(emerg, "Emergency", rng.choice(C.ROUTINE, n))
    st = rng.choice(C.STATUSES, n, p=[1 - ca * 1.3 - .12, ca, ca * .3, .04, .08])
    today = date.today(); dts = [(today - timedelta(days=int(d))).isoformat() for d in rng.integers(0, 90, n)]
    tms = [f"{h:02d}:{m:02d}" for h, m in zip(rng.integers(8, 18, n), rng.choice([0, 15, 30, 45], n))]
    rs = {"Emergency": ["Accident injury", "Breathing difficulty", "Severe lethargy"]}
    A = pd.DataFrame({"appointment_id": ids, "patient_id": rng.choice(pid, n), "veterinarian_id": rng.choice(vid, n, p=rng.dirichlet(np.ones(nv) * 3)),
        "appointment_date": dts, "appointment_time": tms, "appointment_type": typ, "appointment_status": st,
        "reason_for_visit": [str(rng.choice(rs["Emergency"])) if e else f"{t} visit" for e, t in zip(emerg, typ)]})
    T, B = [], []
    for i in np.where(st == "Completed")[0]:
        cat = str(rng.choice(C.EMERG_CATS if emerg[i] else C.ROUTINE_CATS)); base, dx, md = C.CATS[cat]
        cost = round(base * cfg["cost_mult"] * rng.uniform(.7, 1.4), 2); k = len(T) + 1
        T.append({"treatment_id": f"T{k:06d}", "appointment_id": ids[i], "diagnosis": str(rng.choice(dx)), "treatment_category": cat,
                  "treatment_description": f"{cat} (fictional test record)", "medication": str(rng.choice(md)), "treatment_cost": cost})
        cons = round(rng.uniform(300, 700) * (1 + cfg["emergency_surcharge"] if emerg[i] else 1), 2)
        tax = round(.18 * (cons + cost), 2); paid = rng.random() > un
        B.append({"bill_id": f"B{k:06d}", "appointment_id": ids[i], "consultation_charge": cons, "treatment_charge": cost, "tax": tax,
                  "total_amount": round(cons + cost + tax, 2), "payment_method": str(rng.choice(["Card", "UPI", "Cash", "Insurance"])) if paid else "N/A",
                  "payment_status": "Paid" if paid else str(rng.choice(["Pending", "Overdue", "Partial"])), "billing_date": dts[i]})
    return {"patients": P, "veterinarians": V, "appointments": A, "treatments": pd.DataFrame(T), "billing": pd.DataFrame(B)}
