import pandas as pd, config as C
KEYS = {"patients": "patient_id", "veterinarians": "veterinarian_id", "appointments": "appointment_id", "treatments": "treatment_id", "billing": "bill_id"}

def run(d):
    rows = []
    def chk(name, bad):
        rows.append({"check": name, "status": "PASS" if len(bad) == 0 else "FAIL", "failed_records": len(bad),
                     "details": "" if len(bad) == 0 else ", ".join(map(str, list(bad)[:10]))})
    for t, k in KEYS.items():
        chk(f"{t}: duplicate {k}", d[t][k][d[t][k].duplicated()])
        chk(f"{t}: missing values", d[t].index[d[t].isna().any(axis=1)])
    a, b, tr = d["appointments"], d["billing"], d["treatments"]
    chk("appointments: invalid patient ref", a.appointment_id[~a.patient_id.isin(d["patients"].patient_id)])
    chk("appointments: invalid veterinarian ref", a.appointment_id[~a.veterinarian_id.isin(d["veterinarians"].veterinarian_id)])
    chk("treatments: invalid appointment ref", tr.treatment_id[~tr.appointment_id.isin(a.appointment_id)])
    chk("billing: invalid appointment ref", b.bill_id[~b.appointment_id.isin(a.appointment_id)])
    chk("billing: total = consultation + treatment + tax", b.bill_id[(b.consultation_charge + b.treatment_charge + b.tax - b.total_amount).abs() > .011])
    chk("appointments: invalid status", a.appointment_id[~a.appointment_status.isin(C.STATUSES)])
    chk("patients: invalid animal type", d["patients"].patient_id[~d["patients"].animal_type.isin(C.BREEDS)])
    chk("billing: negative amounts", b.bill_id[(b[["consultation_charge", "treatment_charge", "tax", "total_amount"]] < 0).any(axis=1)])
    chk("data types: numeric columns", [c for c, df in [("age", d["patients"]), ("treatment_cost", tr), ("total_amount", b)]
                                         if not pd.api.types.is_numeric_dtype(df[c])])
    return pd.DataFrame(rows)
