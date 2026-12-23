import io, zipfile
import pandas as pd, plotly.express as px, streamlit as st
from dotenv import load_dotenv
load_dotenv()
import config as C, generator as G, validator as V, ai_engine as AI

st.set_page_config(page_title="VetOpSynth AI", page_icon="🐾", layout="wide")
st.markdown("""<style>
[data-testid=stSidebar]{background:linear-gradient(180deg,#0B1F3A,#0E3B4F)}
[data-testid=stSidebar] *{color:#E6FBFF!important}
.stApp{background:#F4F7FA}
.hero{background:linear-gradient(120deg,#0B1F3A,#0E7C86 70%,#22D3EE);color:#fff;padding:26px 30px;border-radius:18px;margin-bottom:18px}
.hero h1{margin:0;font-size:1.9rem;color:#fff}.hero p{margin:4px 0 0;opacity:.85}
.card{background:#fff;border-radius:16px;padding:16px 18px;box-shadow:0 2px 12px rgba(11,31,58,.08);border-top:3px solid #22D3EE;margin-bottom:12px}
.card .l{color:#64748B;font-size:.78rem;text-transform:uppercase;letter-spacing:.05em}.card .v{color:#0B1F3A;font-size:1.65rem;font-weight:700}
.stButton>button[kind=primary]{background:linear-gradient(90deg,#0E7C86,#22D3EE);border:0;border-radius:10px;font-weight:600}
.empty{background:#fff;border:2px dashed #5EEAD4;border-radius:18px;padding:40px;text-align:center;color:#0B1F3A}
[data-testid=stSidebar] [data-testid=stSidebarContent]{padding:1.2rem .6rem}
[data-testid=stSidebar] div[role=radiogroup]{gap:.35rem}
[data-testid=stSidebar] div[role=radiogroup] label{padding:.65rem .9rem;border-radius:12px;width:100%;transition:background .15s}
[data-testid=stSidebar] div[role=radiogroup] label > div:first-child{display:none}
[data-testid=stSidebar] div[role=radiogroup] label:hover{background:rgba(94,234,212,.12)}
[data-testid=stSidebar] div[role=radiogroup] label:has(input:checked){background:linear-gradient(90deg,rgba(14,124,134,.55),rgba(34,211,238,.25));box-shadow:inset 3px 0 0 #22D3EE}
[data-testid=stSidebar] div[role=radiogroup] label p{font-size:.95rem}
[data-testid=stSidebar] hr{border-color:rgba(255,255,255,.12)}
</style>""", unsafe_allow_html=True)
ss = st.session_state
for k, v in dict(data=None, val=None, meta={}, prompt="").items(): ss.setdefault(k, v)

def hero(t, s): st.markdown(f"<div class='hero'><h1>{t}</h1><p>{s}</p></div>", unsafe_allow_html=True)
def card(c, l, v): c.markdown(f"<div class='card'><div class='l'>{l}</div><div class='v'>{v}</div></div>", unsafe_allow_html=True)
def money(x): return f"₹{x:,.0f}"
def need():
    if ss.data is None:
        st.markdown("<div class='empty'><h3>No dataset yet</h3><p>Open <b>AI Data Studio</b> (or Scenario Simulator), describe your clinic and click Generate.</p></div>", unsafe_allow_html=True)
        st.stop()
    return ss.data
def vc(s): d = s.value_counts().reset_index(); d.columns = ["k", "n"]; return d
def show(kind, df, **k):
    f = getattr(px, kind)(df, color_discrete_sequence=C.PALETTE, **k)
    f.update_layout(margin=dict(l=10, r=10, t=45, b=10), height=320, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(f, width="stretch")
def pie(s, t): show("pie", vc(s), names="k", values="n", hole=.5, title=t)
def bar(s, t): d = vc(s); show("bar", d, x="k", y="n", title=t, labels={"k": "", "n": "count"})
def full(d):
    a = d["appointments"].merge(d["patients"][["patient_id", "animal_name", "animal_type", "breed"]], on="patient_id")
    return a.merge(d["veterinarians"][["veterinarian_id", "veterinarian_name"]], on="veterinarian_id")
def run(cfg, meta):
    ss.data = G.generate(cfg); ss.val = V.run(ss.data); ss.meta = {**meta, "cfg": cfg}

def dashboard():
    hero("Overview Dashboard", "Transforming Veterinary Operations Through Generative Intelligence.")
    d = need(); a, b = d["appointments"], d["billing"]
    m = [("Synthetic Patients", len(d["patients"])), ("Veterinarians", len(d["veterinarians"])), ("Appointments", len(a)),
         ("Completed", (a.appointment_status == "Completed").sum()), ("Cancelled", (a.appointment_status == "Cancelled").sum()),
         ("Emergency Cases", (a.appointment_type == "Emergency").sum()), ("Total Revenue", money(b.total_amount.sum())),
         ("Outstanding", money(b.total_amount[b.payment_status != "Paid"].sum()))]
    for row in (m[:4], m[4:]):
        for c, (l, v) in zip(st.columns(4), row): card(c, l, v)
    c1, c2 = st.columns(2)
    with c1: pie(a.appointment_status, "Appointment status")
    with c2: pie(d["patients"].animal_type, "Animal population")
    with c1: show("line", a.groupby("appointment_date").size().reset_index(name="n"), x="appointment_date", y="n", title="Appointments over time")
    rev = d["treatments"].merge(b, on="appointment_id").groupby("treatment_category").total_amount.sum().reset_index()
    with c2: show("bar", rev, x="treatment_category", y="total_amount", title="Revenue by treatment category")
    with c1: pie(b.payment_status, "Payment status")
    w = a.merge(d["veterinarians"], on="veterinarian_id").veterinarian_name
    with c2: bar(w, "Veterinarian workload")
    pie(a.appointment_type.where(a.appointment_type == "Emergency", "Routine/Normal"), "Normal vs emergency")

def studio():
    hero("AI Data Studio", "Describe your clinic in plain English. Gemini interprets it; Python generates the records.")
    ex = ["Generate 1000 records for a busy urban clinic: 50% dogs, 30% cats, 10% rabbits, 10% birds, with emergencies, cancellations and unpaid bills.",
          "500 records for an emergency-heavy clinic with expensive treatments.", "Quiet rural clinic, 100 records, mostly dogs, almost everyone pays on time."]
    for c, e in zip(st.columns(3), ex):
        if c.button(e[:48] + "…", key=e): ss.prompt = e
    prompt = st.text_area("Your request", key="prompt", height=120)
    c1, c2, c3 = st.columns(3)
    size = c1.selectbox("Dataset size (fallback / default)", [100, 500, 1000, 5000], 1)
    seed = c2.number_input("Random seed", 0, 99999, 42)
    use_ai = c3.checkbox("Use Gemini", AI.available(), disabled=not AI.available(), help="Set GEMINI_API_KEY in .env")
    with st.expander("Manual configuration (used when Gemini is off or fails)"):
        an = st.multiselect("Animal types", list(C.BREEDS), ["Dog", "Cat", "Rabbit", "Bird"])
        e = st.slider("Emergency rate", 0., .6, .08); ca = st.slider("Cancellation rate", 0., .5, .1); un = st.slider("Unpaid rate", 0., .8, .15)
    if st.button("✨ Generate dataset", type="primary"):
        cfg = None
        with st.status("Generating…", expanded=True) as s:
            if use_ai and prompt.strip():
                try:
                    st.write("Gemini is interpreting your request…"); cfg, summ = AI.interpret(prompt, size); cfg["seed"] = int(seed)
                    meta = dict(mode="Gemini (GenAI interpretation)", summary=summ)
                except Exception as ex_:
                    st.warning(f"Gemini unavailable or returned invalid output ({type(ex_).__name__}). Using manual configuration."); cfg = None
            if cfg is None:
                cfg = C.clean(dict(size=size, seed=seed, emergency_rate=e, cancel_rate=ca, unpaid_rate=un, animal_mix={t: 1 for t in an}))
                meta = dict(mode="Manual configuration (NOT GenAI)", summary="Generated from the manual controls.")
            st.write("Generating connected datasets and validating…"); run(cfg, meta); s.update(label="Done", state="complete")
        st.success("Dataset ready. Explore the other pages.")
    if ss.data:
        m = ss.meta; st.subheader("What the system understood"); st.info(f"**{m['mode']}** — {m['summary']}"); st.json(m["cfg"], expanded=False)
        for t, tab in zip(ss.data, st.tabs(list(ss.data))): tab.dataframe(ss.data[t].head(100), width="stretch")

def scenario():
    hero("Scenario Simulator", "Each scenario reshapes the generation configuration.")
    name = st.selectbox("Scenario", list(C.SCENARIOS)); desc, ov = C.SCENARIOS[name]
    st.markdown(f"<div class='card'><div class='l'>Effect</div><div class='v' style='font-size:1.1rem'>{desc}</div></div>", unsafe_allow_html=True)
    base = {**C.DEFAULT, **ov}
    if name == "Custom Scenario":
        base.update(size=st.selectbox("Size", [100, 500, 1000, 5000], 1), emergency_rate=st.slider("Emergency", 0., .6, .1),
                    cancel_rate=st.slider("Cancellation", 0., .5, .1), unpaid_rate=st.slider("Unpaid", 0., .8, .15), cost_mult=st.slider("Price multiplier", .5, 3., 1.))
    cfg = C.clean({**base, "seed": st.number_input("Seed", 0, 99999, 42)})
    st.json({k: v for k, v in cfg.items() if k != "animal_mix"}, expanded=True)
    if st.button("Run scenario", type="primary"):
        run(cfg, dict(mode=f"Scenario: {name} (rule-based, NOT GenAI)", summary=desc)); st.success("Scenario generated.")

def explorer():
    hero("Patient Explorer", "Search patients and trace their appointments and treatments.")
    d = need(); p = d["patients"]; c1, c2, c3 = st.columns(3)
    q = c1.text_input("Patient ID contains"); at = c2.multiselect("Animal type", sorted(p.animal_type.unique()))
    br = c3.multiselect("Breed", sorted(p[p.animal_type.isin(at)].breed.unique() if at else p.breed.unique()))
    f = p[p.patient_id.str.contains(q.strip(), case=False)]
    if at: f = f[f.animal_type.isin(at)]
    if br: f = f[f.breed.isin(br)]
    st.caption(f"{len(f)} patients"); st.dataframe(f, width="stretch")
    if len(f):
        pid = st.selectbox("Patient detail", f.patient_id.head(500)); st.json(p[p.patient_id == pid].iloc[0].astype(str).to_dict())
        a = d["appointments"][d["appointments"].patient_id == pid]; st.write("**Appointments**"); st.dataframe(a, width="stretch")
        st.write("**Treatments**"); st.dataframe(d["treatments"][d["treatments"].appointment_id.isin(a.appointment_id)], width="stretch")

def appts():
    hero("Appointment Analytics", "Filter and analyse scheduling data."); d = need(); a = full(d); a["dt"] = pd.to_datetime(a.appointment_date)
    c1, c2, c3 = st.columns(3)
    s = c1.multiselect("Status", C.STATUSES); t = c2.multiselect("Animal type", sorted(a.animal_type.unique())); v = c3.multiselect("Veterinarian", sorted(a.veterinarian_name.unique()))
    r = st.date_input("Date range", (a.dt.min().date(), a.dt.max().date()))
    if s: a = a[a.appointment_status.isin(s)]
    if t: a = a[a.animal_type.isin(t)]
    if v: a = a[a.veterinarian_name.isin(v)]
    if len(r) == 2: a = a[(a.dt.dt.date >= r[0]) & (a.dt.dt.date <= r[1])]
    st.caption(f"{len(a)} appointments")
    if a.empty: st.warning("No records match."); return
    c1, c2 = st.columns(2)
    with c1: pie(a.appointment_status, "By status")
    with c2: bar(a.appointment_type, "By type")
    st.dataframe(a.drop(columns="dt"), width="stretch")

def treatments():
    hero("Treatment & Case Analytics", "All diagnoses are fictional test data, not medical advice."); d = need(); t = d["treatments"]
    if t.empty: st.warning("No treatments in this dataset."); return
    t = t.merge(d["appointments"][["appointment_id", "appointment_type"]], on="appointment_id"); t["case"] = t.appointment_type.where(t.appointment_type == "Emergency", "Routine")
    card(st.columns(3)[0], "Total treatment charges", money(t.treatment_cost.sum()))
    c1, c2 = st.columns(2)
    with c1: bar(t.treatment_category, "Treatment categories")
    with c2: pie(t.case, "Emergency vs routine")
    with c1: bar(t.diagnosis, "Diagnoses")
    with c2: bar(t.medication, "Medications")
    st.dataframe(t, width="stretch")

def billing():
    hero("Billing & Revenue", "total = consultation + treatment + 18% tax."); d = need(); b = d["billing"]
    if b.empty: st.warning("No billing records."); return
    paid = b.total_amount[b.payment_status == "Paid"].sum()
    for c, (l, v) in zip(st.columns(3), [("Total billed", b.total_amount.sum()), ("Paid", paid), ("Outstanding", b.total_amount.sum() - paid)]): card(c, l, money(v))
    c1, c2 = st.columns(2)
    with c1: bar(b.payment_method, "Payment methods")
    with c2: pie(b.payment_status, "Payment status")
    rev = d["treatments"].merge(b, on="appointment_id").groupby("treatment_category").total_amount.sum().reset_index()
    show("bar", rev, x="treatment_category", y="total_amount", title="Revenue by treatment category"); st.dataframe(b, width="stretch")

def validation():
    hero("Data Validation", "Automated integrity checks. Nothing is silently modified."); need(); v = ss.val
    c = st.columns(4); card(c[0], "Total checks", len(v)); card(c[1], "Passed", (v.status == "PASS").sum()); card(c[2], "Failed", (v.status == "FAIL").sum())
    card(c[3], "Status", "✅ VALID" if (v.status == "PASS").all() else "⚠️ ISSUES")
    st.dataframe(v, width="stretch"); st.download_button("Download validation report", v.to_csv(index=False), "validation_report.csv")

def export():
    hero("Export Center", "Download CSVs or everything as one ZIP."); d = need(); files = {f"{k}.csv": df.to_csv(index=False) for k, df in d.items()}
    files["validation_report.csv"] = ss.val.to_csv(index=False)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for n, t in files.items(): z.writestr(n, t)
    st.download_button("📦 Download all (ZIP)", buf.getvalue(), "vetopsynth_dataset.zip", type="primary")
    for n, t in files.items():
        c = st.columns([3, 1, 1, 1]); c[0].write(f"**{n}**"); c[1].write(f"{t.count(chr(10)) - 1:,} rows"); c[2].write(f"{len(t.encode()) / 1024:.1f} KB"); c[3].download_button("CSV", t, n, key=n)

def about():
    hero("About Project", "VetOpSynth AI — synthetic veterinary clinic data for testing management software.")
    st.markdown("""**Why GenAI?** Gemini converts free-text requirements into a validated JSON configuration (structured output). Python and Faker then generate the records, so Gemini never writes thousands of rows and AI output is never executed.

**Flow:** prompt → Gemini → JSON → Python validation (`config.clean`) → generator → validator → dashboards → export.

**Fallback:** without an API key, manual controls and scenarios still work and are labelled as *not GenAI*. All data is artificial; diagnoses are fictional.""")
    if st.button("Reset all data") or ss.get("ask"): ss.ask = True
    if ss.get("ask"):
        st.warning("This clears all generated datasets.")
        if st.button("Yes, reset"): ss.data = ss.val = None; ss.meta = {}; ss.ask = False; st.rerun()

PAGES = {"📊 Overview Dashboard": dashboard, "✨ AI Data Studio": studio, "🧪 Scenario Simulator": scenario, "🐕 Patient Explorer": explorer,
         "📅 Appointment Analytics": appts, "💊 Treatment & Case Analytics": treatments, "💰 Billing & Revenue": billing,
         "✅ Data Validation": validation, "📦 Export Center": export, "ℹ️ About Project": about}
with st.sidebar:
    st.markdown("## 🐾 VetOpSynth **AI**"); st.caption("Synthetic veterinary operations data")
    st.divider()
    page = st.radio("Navigate", list(PAGES), label_visibility="collapsed")
    st.divider()
    st.caption("🟢 Gemini connected" if AI.available() else "⚪ Fallback mode (no API key)")
PAGES[page]()