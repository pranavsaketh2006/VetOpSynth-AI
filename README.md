# VetOpSynth AI
**Intelligent Synthetic Veterinary Clinic Operations Data Generator**
*Transforming Veterinary Operations Through Generative Intelligence.*

## 1. Introduction
VetOpSynth AI is a Streamlit application that turns a plain-English description of a veterinary clinic into a complete, interconnected, artificial operational dataset. It is **not** a diagnosis tool or a clinic management system; it is a synthetic data platform for testing such systems.

## 2. Problem Statement
Veterinary clinic chains need realistic data to test appointment scheduling, patient management, treatment management and billing software. Real clinic data is hard to obtain, expensive, and raises privacy concerns.

## 3. Proposed Solution
Users describe the dataset they need ("1000 records, busy urban clinic, 50% dogs..."). Gemini interprets the request into a structured JSON configuration, Python validates it, and a Python generator produces five linked datasets, validates them, and shows analytics and exports.

## 4. Objectives
- Let non-technical users specify test data in natural language.
- Produce realistic but entirely artificial, relationally consistent data.
- Verify data integrity automatically and report every problem found.
- Provide scenario-based generation and downloadable outputs.

## 5. Technology Stack
Python, Streamlit (UI), Google Gemini API (GenAI), Pandas / NumPy (processing), Faker (synthetic identities), Plotly (charts), python-dotenv (environment variables), standard `zipfile` / `io` (exports).

## 6. Architecture
```
 User prompt
     |
     v
 ai_engine.py --(Gemini, structured JSON)--> raw config
     |
     v
 config.clean()  (validates + clamps every value; nothing is executed)
     |
     v
 generator.py (NumPy + Faker) --> patients, veterinarians, appointments, treatments, billing
     |
     v
 validator.py --> validation report
     |
     v
 app.py (Streamlit session state) --> dashboards, explorers, analytics, exports
```
| File | Role |
|---|---|
| `app.py` | UI, styling, navigation, all pages |
| `ai_engine.py` | Gemini call and JSON parsing |
| `config.py` | Defaults, scenarios, breeds, treatment catalogue, `clean()` |
| `generator.py` | Synthetic data generation |
| `validator.py` | Integrity checks |

## 7. Workflow
1. User enters a request in **AI Data Studio**.
2. The request is sent to Gemini with a response schema.
3. Gemini returns JSON (size, animal mix, emergency / cancellation / unpaid rates, price multiplier, summary).
4. `config.clean()` validates and clamps the configuration (size 100-5000, rates within safe bounds, known animal types only).
5. `generator.py` builds all datasets from the configuration and the random seed.
6. `validator.py` runs the integrity checks.
7. The app displays what Gemini understood, previews the data and updates every page.
8. The user downloads CSVs or a ZIP from the Export Center.

## 8. Why This Is a Generative AI Project
Gemini performs the language understanding step: it converts free-form, ambiguous requirements into precise generation parameters, including parameters the user never stated (for example, inferring a high emergency rate from "emergency-heavy"). The design is deliberate:
- Gemini never writes thousands of records (slow, costly, inconsistent). It writes a **configuration**, and Python produces the data.
- Gemini output is parsed as JSON **data only** and is never executed as code.
- Every value is validated and clamped before use.
- If Gemini is unavailable or returns invalid output, the app shows a warning and falls back to manual controls. Fallback and scenario modes are labelled **"NOT GenAI"** in the interface.

The "What the system understood" panel in AI Data Studio shows Gemini's interpretation and the exact configuration used.

## 9. Synthetic Data Generation Methodology
- Dataset size = number of appointments (100-5000). Patients are about 60% of that number; veterinarians scale from 4 to 30.
- Animal types follow the configured mix; breeds depend on animal type.
- Appointment status, emergency status and payment status are drawn from the configured rates.
- Treatments and bills are created for **completed** appointments only. Emergency visits use emergency treatment categories and a consultation surcharge.
- `total_amount = consultation_charge + treatment_charge + tax` (tax is 18% of consultation + treatment).
- A configurable random seed makes any run reproducible.
- Names and contact details come from Faker. All diagnoses and medications are fictional placeholders for testing, **not medical advice**.

## 10. Datasets
| Dataset | Fields |
|---|---|
| patients | patient_id, owner_name, owner_contact, animal_name, animal_type, breed, age, gender, registration_date |
| veterinarians | veterinarian_id, veterinarian_name, specialization, experience_years, availability_status |
| appointments | appointment_id, patient_id, veterinarian_id, appointment_date, appointment_time, appointment_type, appointment_status, reason_for_visit |
| treatments | treatment_id, appointment_id, diagnosis, treatment_category, treatment_description, medication, treatment_cost |
| billing | bill_id, appointment_id, consultation_charge, treatment_charge, tax, total_amount, payment_method, payment_status, billing_date |

## 11. Validation Methodology
`validator.py` runs 19 checks and reports each as PASS/FAIL with the failing record IDs:
- Duplicate IDs and missing values (each of the 5 datasets).
- Invalid patient, veterinarian and appointment references.
- Billing total equals consultation + treatment + tax.
- Invalid appointment statuses and animal types.
- Negative billing amounts.
- Numeric data types.

Records are never silently modified. The report can be downloaded as `validation_report.csv`.

## 12. Installation
```
pip install -r requirements.txt
```
## 13. API Key Setup
```
copy .env.example .env      (Windows)   |   cp .env.example .env   (macOS/Linux)
```
Edit `.env`:
```
GEMINI_API_KEY=your_real_key
GEMINI_MODEL=gemini-flash-lite-latest
```
Get a key at https://aistudio.google.com/apikey. Never commit `.env` (it is in `.gitignore`). Model names change over time; if you get a 404, check https://ai.google.dev/gemini-api/docs/models and update `GEMINI_MODEL`.

## 14. Running
```
python -m streamlit run app.py
```
Open http://localhost:8501. Restart the app after editing `.env`.

## 15. Example Prompts
- Generate 1000 veterinary clinic records for a busy urban clinic. Include 50% dogs, 30% cats, 10% rabbits and 10% birds. Include emergency appointments, cancelled appointments, completed treatments and unpaid bills.
- 500 records for an emergency-heavy clinic with expensive treatments.
- Quiet rural clinic, 100 records, mostly dogs, almost everyone pays on time.
- 300 records, mostly cats, lots of unpaid bills.

## 16. Features
Overview Dashboard (8 metrics, 7 charts) | AI Data Studio | Scenario Simulator (8 scenarios) | Patient Explorer | Appointment Analytics with filters | Treatment & Case Analytics | Billing & Revenue | Data Validation with report | Export Center (CSV + ZIP) | session-state persistence | reset with confirmation | no-key fallback mode.

## 17. Limitations
- Treatments and billing exist only for completed appointments.
- Gemini sets generation parameters; values it infers (e.g. cancellation rate) can vary slightly between runs of the same prompt.
- Data is statistical test data with no seasonal or time-of-day patterns.
- Currency is shown as ₹ with a fixed 18% tax.

## 18. Troubleshooting
- `streamlit` not recognised: use `python -m streamlit run app.py`.
- Gemini 404: model retired; change `GEMINI_MODEL`.
- Gemini 503 / timeout: model overloaded; retry or choose another model.
- Gemini failure in the app: the app falls back to manual mode and says so.