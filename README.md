# faker-healthcare-provider

Generate realistic, **medically accurate, and correlated** healthcare/medical test data in **6 languages**: English, Spanish, Portuguese, Chinese, French, and German.

This provider generates **correlated clinical data** based on the **WHO ICD-10 and ICD-10-CM (CDC/NCHS) classifications**, ensuring that symptoms, medications, specialties, and diagnostic codes match the generated disease.

## Installation

```bash
pip install faker-healthcare-provider
```

## Quick Start

```python
from faker import Faker
from faker_healthcare import HealthcareProvider
from faker_healthcare.es_ES import Provider as SpanishProvider

# English (default)
fake = Faker()
fake.add_provider(HealthcareProvider)

# Generate a complete patient scenario
scenario = fake.patient_scenario()
print(scenario)
# {
#   'disease': 'Type 2 Diabetes',
#   'icd10': 'E11.9',
#   'symptoms': ['Fatigue', 'Blurred Vision', 'Frequent Urination'],
#   'medications': ['Metformin', 'Insulin Glargine'],
#   'medical_specialty': 'Endocrinology'
# }

# Or generate individual data
fake.disease()                    # 'Essential Hypertension'
fake.diagnosis()                  # 'Type 2 Diabetes (E11.9)'
fake.disease_medical_specialty()  # 'Cardiology'

# Use a different language: add that locale's Provider, not the base one
fake_es = Faker('es_ES')
fake_es.add_provider(SpanishProvider)
fake_es.disease()                 # 'Diabetes mellitus tipo 2'
fake_es.diagnosis()               # 'Diabetes mellitus tipo 2 (E11.9)'
```

> **The locale `Provider` is what loads the translated catalogue.** Adding the base
> `HealthcareProvider` to a `Faker('es_ES')` gives you Spanish names and addresses from
> Faker itself, but **English** clinical data from this package. Import
> `faker_healthcare.<locale>` and add its `Provider` instead. Every example below does.

💡 **Tip**: Run `python showcase.py` to see all available features and examples!

## Supported Locales

- 🇺🇸 **English** (`en_US`) - Default
- 🇪🇸 **Spanish** (`es_ES`)
- 🇧🇷 **Portuguese** (`pt_BR` - Brazil)
- 🇨🇳 **Chinese** (`zh_CN` - Simplified)
- 🇫🇷 **French** (`fr_FR`)
- 🇩🇪 **German** (`de_DE`)

## Usage

### Basic Usage (English)

```python
from faker import Faker
from faker_healthcare import HealthcareProvider

fake = Faker()
fake.add_provider(HealthcareProvider)

fake.diagnosis()                  # 'Type 2 Diabetes (E11.9)'
fake.disease()                    # 'Essential Hypertension'
fake.icd10_code()                 # 'I10'
fake.generic_drug()               # 'Metformin'
fake.intervention()               # 'Pelvic Floor Exercises'
fake.disease_medical_specialty()  # 'Cardiology'
fake.blood_type()                 # 'O+'
```

### Multi-Language Support

Each locale ships its own `Provider`. Import it from `faker_healthcare.<locale>` and add
**that** provider — the base `HealthcareProvider` always carries the English catalogue.

```python
from faker import Faker
from faker_healthcare.de_DE import Provider as GermanProvider
from faker_healthcare.es_ES import Provider as SpanishProvider
from faker_healthcare.fr_FR import Provider as FrenchProvider
from faker_healthcare.pt_BR import Provider as PortugueseProvider
from faker_healthcare.zh_CN import Provider as ChineseProvider

# Spanish
fake_es = Faker('es_ES')
fake_es.add_provider(SpanishProvider)
fake_es.disease()  # 'Diabetes mellitus tipo 2'

# Portuguese (Brazil)
fake_pt = Faker('pt_BR')
fake_pt.add_provider(PortugueseProvider)
fake_pt.disease()  # 'Diabetes mellitus tipo 2'

# Chinese (Simplified)
fake_zh = Faker('zh_CN')
fake_zh.add_provider(ChineseProvider)
fake_zh.disease()  # '非胰岛素依赖型糖尿病'

# French
fake_fr = Faker('fr_FR')
fake_fr.add_provider(FrenchProvider)
fake_fr.disease()  # 'Diabète sucré de type 2'

# German
fake_de = Faker('de_DE')
fake_de.add_provider(GermanProvider)
fake_de.disease()  # 'Diabetes mellitus Typ 2'
```

Every example in this README is executed by `tests/test_readme.py`, so a broken snippet
fails CI.

## Available Methods

| Method | Example |
|--------|---------|
| `diagnosis()` | Type 2 Diabetes (E11.9) |
| `disease()` | Essential Hypertension, Asthma |
| `icd10_code()` | E11.9, I10, J45.909 |
| `patient_scenario()` | A correlated disease / code / symptoms / medications record |
| `disease_medical_specialty()` | Cardiology, Neurology |
| `hospital_department()` | Emergency, ICU, Radiology |
| `generic_drug()` | Metformin, Lisinopril |
| `intervention()` | Surgery, Pelvic Floor Exercises, Hearing Aids |
| `brand_drug()` | Zolpraxen, Vyrativa, Trovadex *(fictitious, from a screened list)* |
| `symptom()` | Fever, Headache, Fatigue |
| `blood_type()` | A+, O-, AB+ |
| `allergy()` | Penicillin, Peanuts |
| `medical_procedure()` | MRI Scan, Blood Test |
| `insurance_plan()` | PPO, HMO, Medicare |
| `vital_sign()` | Blood Pressure, Heart Rate *(the name of a sign)* |
| `blood_pressure()` | {'systolic': 118, 'diastolic': 76, 'unit': 'mmHg'} |
| `vital_sign_measurement()` | {'name': 'Heart Rate', 'value': 72, 'unit': 'bpm'} |
| `vital_sign_measurements()` | All six vital signs at once, with a coherent blood pressure |
| `body_measurements()` | {'height_cm': 176.0, 'weight_kg': 84.2, 'bmi': 27.2} *(`sex='x'` measures as one of the two profiles, at random)* |
| `alcohol_units_per_week()` | 0, 6, 21 *(UK units; 0 is a common, valid answer)* |
| `alcohol_intake_category()` | Non-drinker, Low risk, Increasing risk, Higher risk |
| `lab_result()` | One flagged result with the reference interval beside it |
| `lab_panel()` | 4-8 distinct results, correlated when `disease=` is given |
| `medication_order()` | {'medication': 'Metformin', 'dose': 850, 'unit': 'mg', 'route': 'Oral', 'frequency': 'Twice daily', 'status': 'Current'} |
| `medication_orders()` | 1-4 distinct orders, past / current / future |
| `assessment_score()` | {'instrument': 'PHQ-9', 'score': 16, 'max_score': 27, 'severity': 'Moderately severe'} |
| `nhs_number()` | 999 043 7718 *(reserved test range by default; Modulus 11 valid)* |
| `patient()` | A scenario plus a sex, age and date of birth the condition allows; `sex='x'` opts in to a patient recorded as neither |
| `patient_record()` | The whole thing in one call: demographics, scenario, vitals, labs, medications; takes `sex=` too |
| `medical_job_title()` | Consultant Psychiatrist, Specialty Registrar, Staff Nurse *(the country's own grades per locale; `sex='x'` gives the neutral form, Pflegefachperson)* |
| `next_of_kin_relationship()` | Daughter, Husband, Carer |
| `healthcare_facility_name()` | Kestrelford General Hospital *(fictional, from a screened list)* |
| `healthcare_facility()` | {'name': 'Klinikum Tannwalde', 'address': 'Erlenweg 4\n34567 Tannwalde'} |
| `healthcare_facility_address()` | 'Rookstead Mental Health Unit\n974 Eaton Key Apt. 752\nRookstead\n80575' |
| `alcohol_history()` | Alcohol: 14 units/week (Low risk) *(the note's phrasings, on their own)* |
| `clinical_note()` | A free-text note plus the exact span of every identifier in it; `min_words=` pads it to a length |

`generic_drug()` draws only from drug substances. Treatments that are not drugs —
surgery, devices, diets, "No Medications" — come from `intervention()`. A condition's
own treatment list (`medication(disease=...)`, `medications(...)`, `patient_scenario()`)
still contains both, because that is what makes the record realistic.

Accessors that take a `disease=` argument (`icd10_code`, `symptom`, `medication`,
`disease_symptoms`, `medications`, `patient_scenario`, `blood_pressure`,
`vital_sign_measurement`, `vital_sign_measurements`, `lab_result`, `lab_panel`,
`medication_order`, `medication_orders`, `assessment_score`, `patient`, `patient_record`,
and `clinical_note(patient=...)` for a patient whose disease it does not know)
raise `ValueError` for a disease that is not in the catalogue; they never fall back to an
unrelated condition's data.

## Measurements and Lab Results

Numbers, not just the names of measurements — and correlated with the diagnosis the same
way symptoms and medications are.

```python
from faker import Faker
from faker_healthcare import HealthcareProvider

fake = Faker()
fake.add_provider(HealthcareProvider)

fake.blood_pressure()                         # {'systolic': 118, 'diastolic': 76, 'unit': 'mmHg'}
fake.body_measurements(sex='female', age=54)  # {'height_cm': 163.2, 'weight_kg': 71.4, 'bmi': 26.8}
fake.alcohol_units_per_week()                 # 6
fake.alcohol_intake_category(units=21)        # 'Increasing risk'

# A panel for a condition always carries the analytes that condition moves.
for result in fake.lab_panel(disease='Type 2 Diabetes'):
    print(result)
# {'analyte': 'Hemoglobin A1c (HbA1c)', 'value': 58, 'unit': 'mmol/mol',
#  'reference_low': 20, 'reference_high': 41, 'flag': 'High'}
# {'analyte': 'Fasting Glucose', 'value': 8.1, 'unit': 'mmol/L',
#  'reference_low': 3.9, 'reference_high': 5.5, 'flag': 'High'}
# {'analyte': 'Sodium', 'value': 139, 'unit': 'mmol/L',
#  'reference_low': 135, 'reference_high': 145, 'flag': 'Normal'}
```

What the correlation guarantees, for the 40-odd conditions that have an entry — type 2
diabetes, CKD, hypothyroidism, cirrhosis, iron-deficiency anaemia, sepsis and the rest:

- an analyte that condition moves lands **outside** the reference interval, on the side
  the condition pushes it, with a `flag` that agrees with the value;
- every other analyte lands **inside** it;
- a condition with no entry produces in-range values — an honest "nothing specific
  here" rather than an invented finding;
- `systolic` is always greater than `diastolic`, by a plausible pulse pressure;
- `bmi` is computed from the `height_cm` and `weight_kg` returned beside it, never drawn
  separately.

It models **direction, not severity**: a diabetic HbA1c is high, but nothing here knows
how well controlled that diabetes is. Two further simplifications are stated in
`clinical_values.py`: reference intervals are sex- and age-combined, and analytes are
correlated with the *diagnosis* rather than with each other — so the eGFR is not computed
from the creatinine printed beside it, and the lipids do not satisfy the Friedewald
relationship.

**Units are SI** (mmol/L, µmol/L, g/L, IFCC mmol/mol for HbA1c) — the units UK, Irish,
European, Australian and New Zealand laboratories report in. `clinical_values.py` lists
the conversions to US conventional units.

**Reference ranges, units and bounds are locale-neutral.** They live once in
`faker_healthcare/clinical_values.py`, keyed by stable IDs (`heart_rate`, `hba1c`) that
you pass to `vital_sign_measurement(name=...)` and `lab_result(analyte=...)`. Each locale
translates only the display labels, so `lab_panel(disease='Diabetes mellitus tipo 2')` on
the Spanish provider returns Spanish analyte names and flags with the same numbers.

## Patient Records

Medications with doses, scored assessments, an NHS number, and demographics that the
diagnosis actually allows — plus one call that returns all of it, correlated.

```python
from faker import Faker
from faker_healthcare import HealthcareProvider

fake = Faker()
fake.add_provider(HealthcareProvider)

fake.medication_order(disease='Type 2 Diabetes')
# {'medication': 'Metformin', 'dose': 850, 'unit': 'mg', 'route': 'Oral',
#  'frequency': 'Twice daily', 'status': 'Current'}

fake.medication_orders(disease='Asthma', count=2)
# [{'medication': 'Albuterol', 'dose': 200, 'unit': 'µg', 'route': 'Inhaled',
#   'frequency': 'As required', 'status': 'Current'},
#  {'medication': 'Montelukast', 'dose': 10, 'unit': 'mg', 'route': 'Oral',
#   'frequency': 'At night', 'status': 'Past'}]

fake.assessment_score(instrument='phq9', disease='Depression')
# {'instrument': 'PHQ-9', 'score': 16, 'max_score': 27, 'severity': 'Moderately severe'}

fake.nhs_number()                       # '999 043 7718'
fake.nhs_number(official_test_range=False)  # '628 730 4189' — opt in deliberately

patient = fake.patient(disease='Preeclampsia')
(patient['sex'], patient['age'])        # ('female', 31) — never male, never a child

record = fake.patient_record(disease='Depression')
sorted(record)
# ['age', 'assessment', 'date_of_birth', 'disease', 'icd10', 'lab_panel',
#  'medical_specialty', 'medication_orders', 'medications', 'sex', 'symptoms',
#  'vital_signs']
```

**Medication orders carry a dose the substance is actually dispensed at.** `status` is
`past`, `current` or `future` — a record needs what the patient used to take and is
booked to start, not only today's list. Dose, route and frequency all come from one
ladder per substance, so insulin is subcutaneous, methotrexate is weekly, and salbutamol
is inhaled as required. For a substance with no verified adult ladder — a drug *class*
like "Antibiotics", or a cytotoxic whose real dose is body-surface-area based — the dose,
unit, route and frequency come back as `None` rather than as an invented number. Drawn
without a `disease=`, the pool is the substances that have a ladder, so an order always
carries a dose.

**Assessment scores carry the score and nothing else.** Instrument name, score, maximum,
severity band — for PHQ-9, GAD-7, MMSE, MADRS, AUDIT-C and CAGE. The instruments' items,
questions, response options and scoring instructions are **not** in this package and must
never be added: most of them are under active copyright, while a score is a number about
a fictional patient. `faker_healthcare/assessments.py` states the boundary in full. The
MMSE is handled the right way up — on that one a *low* score is the abnormal one — and
`assessment_score(disease=...)` puts a correlated condition past the published cut-off,
so a depression record does not come back with a PHQ-9 of 2.

**Demographics that the condition allows.** The catalogue has seven female-only
conditions, three male-only ones and conditions of early childhood, so
`clinical_values.DEMOGRAPHIC_CONSTRAINTS` — one locale-neutral map, keyed by ICD-10 code —
is what `patient()` consults before drawing a sex and an age. No male preeclampsia
patients, no eighty-year-olds with bronchiolitis, and a `date_of_birth` that agrees with
the `age` beside it. `patient()` will generate a child; `patient_record()` is **adults
only**, because the reference intervals, dose ladders and anthropometry here are adult
data, and it refuses a paediatric-only condition rather than ageing the patient up.

**Skewed conditions are weighted, not faked absolute.** Most conditions are neither locked
to one sex nor evenly split, so the same map carries a *weighting* beside the lock: breast
cancer generates 99% female patients, because male breast cancer is under 1% of cases and a
package that could never produce one would be wrong in the other direction. Fourteen
conditions carry a sourced skew — osteoporosis, gout, lupus, Sjögren's, aortic aneurysm,
Alzheimer's, hypothyroidism, rheumatoid arthritis, MS, autism, ADHD — and four of them
carry an age *shape* rather than a flat range, because two-thirds of people living with
congenital heart disease are adults and cystic fibrosis is lifelong but not evenly spread
across a lifetime. Every weight cites the figure it came from in the comment beside it, and
the test suite measures the generated split against it over thousands of seeded draws.

**NHS numbers default to the reserved test range.** `nhs_number()` returns a ten-digit
number that passes the NHS Modulus 11 check, formatted the conventional 3-3-4 way,
beginning **999** — the range NHS England reserves for testing and never issues to a
patient, so a generated number cannot collide with a real person's.
`nhs_number(official_test_range=False)` draws from the full range and is deliberately
opt-in. The algorithm is implemented from the NHS Data Model and Dictionary specification,
which `faker_healthcare/identifiers.py` cites.

Everything above is localized the same way the measurements are: routes, frequencies,
statuses and severity bands are translated, the numbers are not, and the substance is
named the way that locale's catalogue names it.

```python
from faker import Faker
from faker_healthcare.es_ES import Provider as SpanishProvider

fake_es = Faker('es_ES')
fake_es.add_provider(SpanishProvider)

fake_es.medication_order(disease='Diabetes mellitus tipo 2')
# {'medication': 'Metformina', 'dose': 850, 'unit': 'mg', 'route': 'Vía oral',
#  'frequency': 'Dos veces al día', 'status': 'Tratamiento actual'}
```

## Free-Text Notes for De-identification Testing

`clinical_note()` writes a short clinical note that embeds a patient's identifiers — name,
date of birth, hospital record number (and in English an NHS Number from the reserved 999
range), a relative's name and relationship, the facility, the clinician — alongside an
alcohol history, a medication line in clinical shorthand, a lab value and the diagnosis.
It returns the **exact position of every one of them**, which is the ground truth a
de-identification test needs and the thing a hand-written note cannot give you.

```python
from datetime import date

from faker import Faker
from faker_healthcare import HealthcareProvider

fake = Faker()
fake.add_provider(HealthcareProvider)
fake.seed_instance(7)

record = fake.patient_record(disease='Depression', reference_date=date(2026, 6, 15))
note = fake.clinical_note(patient=record, reference_date=date(2026, 6, 15))
print(note['text'])
# 15/06/2026: seen in clinic at Fernhallow Mental Health Unit
# Patient: Justin Montgomery (DOB: 2003-07-30; NHS No: 999 319 4875; MRN: 56100526)
# Attended with Michael Patterson (Partner).
# Justin Montgomery (22) - main concern: Insomnia.
# Alcohol: 10 units/week (Low risk).
# Past medication: Duloxetine 60 mg PO OD.
# Recent results: White Blood Cell Count 4.6 x10^9/L.
# Scores: PHQ-9 14/27 (Moderate).
# Working diagnosis: Depression [F32.9].
# Julie Mclean, Specialty Registrar

for span in note['spans']:
    assert note['text'][span['start']:span['end']] == span['value']

to_scrub = {span['value'] for span in note['spans'] if span['identifying']}
must_survive = {span['value'] for span in note['spans'] if span['kind'] == 'medication'}

fake.medical_job_title(role='consultant_psychiatrist')  # 'Consultant Psychiatrist'
fake.next_of_kin_relationship(patient_age=80)           # 'Son' (never 'Mother' at 80)
fake.healthcare_facility()
# {'name': 'Rookstead Mental Health Unit', 'address': '797 Mary Groves Suite 104\nRookstead\n85321'}

# Several notes about one patient: pass the identifiers your own records hold.
nhs = fake.nhs_number()
notes = [
    fake.clinical_note(patient=record, reference_date=date(2026, 6, 15), given_name='Ada', family_name='Lovelace', nhs_number=nhs, record_number='55501234')
    for _ in range(3)
]
assert all(nhs in each['text'] for each in notes)

# A child gets a note without the adult-only lines.
child = fake.patient(disease='Croup', reference_date=date(2026, 6, 15))
print(fake.clinical_note(patient=child, reference_date=date(2026, 6, 15))['text'])
# Clinic note, Elderwyke Mental Health Unit, 15/06/2026
# Re: Joann Dunn, DOB 09/09/2025, NHS number 999 233 0791, hospital no. 34473646
# Attended with Robert Dunn (Father).
# Joann Dunn (0) - main concern: Barking Cough.
# Working diagnosis: Croup [J05.0].
# Signed: Victoria Vega (General Practitioner)
```

- **Spans are exact by construction.** Each value is rendered into the text by a renderer
  that records where it landed, never found by searching afterwards — a search would find
  the patient's family name inside the relative's too. `kind` says what each span is
  (`patient_given_name`, `date_of_birth`, `nhs_number`, `medication`, `lab_value`, …) and
  `identifying` says whether a scrubber should remove it; the clinical content is marked as
  well, so a test can check it survived.
- **The note agrees with its patient.** Diagnosis, ICD-10 code, symptom, sex, age and date
  of birth are the record's; the drug is one of the record's own medication orders, the lab
  value comes from its panel (an abnormal one when there is one), and a score appears only
  for a condition this package scores. Pass a `patient()` or `patient_record()`, or let the
  method generate a record. It refuses a patient who is not their stated age on
  `reference_date`.
- **Signed by someone who would see the patient**: a GP or a specialty registrar, the
  consultant of the condition's specialty (psychiatry for chapter F, neurology for G,
  cardiology for I), and a geriatrician from 75.
- **Children get a shorter note.** For a patient under 18 the note leaves out the alcohol
  history, the medication line, the lab value and the assessment, which all quote adult
  data, refers to the child by name rather than "Mr" or "Mrs", and is signed by a
  paediatrician or a GP. Every identifier is still in it.
- **Several notes about one patient.** `given_name=`, `family_name=`, `nhs_number=` and
  `record_number=` write your patient's identifiers into the note exactly as given, so a
  series of notes can share them; anything not passed is invented per note.
- **Every locale writes its own note**: the NHS Number only in English, a hospital record
  number everywhere, the country's date layouts and decimal separator, and its own
  prescribing shorthand — `BD`/`nocte` in English, `1-0-1` in German, `cada 12 h` in
  Spanish, `bid`/`qn` in Chinese. Outside English, alcohol is written in grams per week,
  because the UK unit (8 g) is not the standard drink anywhere else.
- **Facility names are fictional and come from a screened list**, never from Faker's city
  provider (which returns real cities in several locales). `healthcare_facility()` puts the
  address in the facility's own fictional town; `healthcare_facility_address()` returns the
  name and address as one letterhead-style block.

### A patient recorded as neither male nor female (`sex='x'`)

Some health records and identity documents record a sex of **X**. Every method that takes
a `sex=` (`patient()`, `patient_record()`, `body_measurements()`, `medical_job_title()`,
and `clinical_note()` when it generates its own record) accepts `'x'`, case-insensitively.
It is **opt-in only**: a default draw is still male or female, exactly as before, so a
pinned seed keeps producing the same data.

```python
from datetime import date

from faker import Faker
from faker_healthcare import HealthcareProvider
from faker_healthcare.de_DE import Provider as GermanProvider

fake = Faker()
fake.add_provider(HealthcareProvider)
fake.seed_instance(5)

patient = fake.patient(sex='x', reference_date=date(2026, 6, 15))
(patient['disease'], patient['sex'], patient['age'])   # ('Psoriasis', 'x', 60)

try:
    fake.patient(disease='Preeclampsia', sex='x')
except ValueError as error:
    print(error)
# Disease 'Preeclampsia' (O14.90) occurs only in female patients; it cannot be given
# to a patient of sex 'x'

fake.patient(disease='Breast Cancer', sex='X')['sex']  # 'x' — a weighting is not a lock
fake.body_measurements(sex='x')                         # {'height_cm': 169.4, 'weight_kg': 65.9, 'bmi': 23.0}
fake.medical_job_title(role='staff_nurse', sex='x')     # 'Staff Nurse'

fake_de = Faker('de_DE')
fake_de.add_provider(GermanProvider)
fake_de.medical_job_title(role='staff_nurse', sex='x')              # 'Pflegefachperson'
fake_de.medical_job_title(role='consultant_cardiologist', sex='x')  # 'Oberarzt Kardiologie'

note = fake.clinical_note(sex='x', reference_date=date(2026, 6, 15))
print(note['text'])
# Sallowfield Health Centre - outpatient clinic letter, 15 June 2026
# Re: Eric Cardenas, DOB 25/09/1967, NHS number 999 865 6907, hospital no. 70776774
# Next of kin: Michael Olson, Son.
# Mx Cardenas (58) - main concern: Bradykinesia.
# EtOH 47 u/wk (Higher risk).
# Remains on Amantadine.
# Labs - Estimated GFR (eGFR) 119 mL/min/1.73m^2.
# Diagnosis: Parkinson's Disease, ICD-10 G20.
# Signed: Anthony Hester (General Practitioner)
```

- **Conditions locked to one sex are not open to `'x'`.** Preeclampsia, endometriosis,
  prostate cancer and the rest of the absolute locks raise `ValueError` when asked for
  together with `'x'` (or with the other sex), and a random draw for an `'x'` patient never
  picks one. A *weighting* (`female_probability`: breast cancer, gout, lupus) does not
  exclude anyone, so those stay open.
- **Body measurements** have no third reference profile to draw from, so `'x'` measures as
  one of the two existing profiles, chosen at random.
- **Notes** refer to the patient by name in each language's neutral forms: "Mx Cardenas" or
  the full name in English, the full name or "Paciente Ana Souza" in Portuguese and Spanish,
  the full name in French and German (which have no neutral honorific), "患者陈斌" in Chinese.
  No template refers to the patient by pronoun, and the given name is drawn from either of
  Faker's two name lists.
- **Job titles** for `'x'` are the language's established neutral title where there is one
  (Pflegefachperson, Stationsleitung, Psiquiatra, Kinésithérapeute) and otherwise the form
  that country's health services use generically (Oberarzt, Enfermero, Praticien
  hospitalier).
- **Relatives keep a male or female sex.** Only the patient can be `'x'`; a next-of-kin
  relationship ("Daughter", "Hijo") names its own sex, as before.

### Notes of a given length (`min_words=`)

`clinical_note(min_words=1_000)` keeps writing until the note has at least that many words.
The extra lines are clinical, about the same patient, and marked like everything else:
more history from the patient's own symptoms, observations from the record's vital signs,
the record's other results and medication orders, and plan and follow-up lines, each placed
where a reader expects it. The sections take turns, one line each per round, and nothing is
repeated while any of them still has something new to say. Only once every fact and phrasing
has been used do they go round again (the result the note quoted is never quoted twice);
there is no lorem ipsum and nothing that contradicts the record.

```python
from datetime import date

from faker import Faker
from faker_healthcare import HealthcareProvider
from faker_healthcare.clinical_notes import word_count

fake = Faker()
fake.add_provider(HealthcareProvider)
fake.seed_instance(5)

note = fake.clinical_note(reference_date=date(2026, 6, 15), min_words=1_000)
assert word_count(note['text']) >= 1_000
assert all(note['text'][span['start']:span['end']] == span['value'] for span in note['spans'])

short = fake.clinical_note(reference_date=date(2026, 6, 15), min_words=0)  # already long enough: unchanged

word_count('Labs - Urea 6.7 mmol/L.')   # 4: words contain a letter or a digit, so '-' is not one
word_count('血钾 3.5 mmol/L。')          # 4: in Chinese each Han character is a word
```

- **What counts as a word** is `clinical_notes.word_count()`: a whitespace-separated run
  containing at least one letter or digit. Chinese has no spaces, so there each Han
  character counts as one word (the 字数 convention), plus the Latin and numeric runs
  between them.
- **The note you would have got comes first, unchanged.** Padding draws only after the
  ordinary note is written, so `min_words=None` (the default) and any target the note
  already meets return exactly the same note for the same seed.
- **Children get padding too, without adult data**: history, plan and follow-up lines, no
  observations, results or medication lines.
- `min_words` must be an `int` (`TypeError` otherwise), not negative, and at most
  `clinical_notes.MAX_NOTE_WORDS` (50,000) (`ValueError`).

## Locale-Specific Features

Each locale includes:
- **Translated medical terminology** (diseases, symptoms, procedures)
- **Locale-specific insurance systems**:
  - 🇺🇸 US: Medicare, Medicaid, PPO, HMO, TRICARE, ACA Marketplace
  - 🇪🇸 Spain: Seguridad Social, Seguro Privado (Cuadro Médico / Reembolso), Mutualidades (MUFACE/ISFAS/MUGEJU)
  - 🇧🇷 Brazil: Plano Individual, Familiar, Empresarial, com/sem Coparticipação
  - 🇨🇳 China: 商业保险, 雇主赞助保险, 牙科保险
  - 🇫🇷 France: Assurance Maladie, Mutuelle, Complémentaire santé
  - 🇩🇪 Germany: GKV (AOK, Barmer, TK, …), PKV, Zusatzversicherungen

**Universal data** (same across all languages):
- ICD-10 codes (international standard)
- Blood types (universal notation)

## Disclaimer

All data generated by this provider is **synthetic test data** for development and testing only, and **must not be used for medical diagnosis, treatment, or any clinical or healthcare decision**. The combinations produced are random.

- **Assessment instruments: scores only, never items.** A generated assessment carries the
  instrument's name, a score, the maximum and a severity band. The items, questions,
  response options and scoring instructions of PHQ-9, GAD-7, MMSE, MADRS, AUDIT-C and
  CAGE are **not** reproduced anywhere in this package and must not be contributed: most
  of these instruments are under active copyright, and their translations are separately
  licensed works. A score is a number about a fictional patient; the questionnaire is
  somebody's literary property. If you need the items, get them from the rights holder.

- **Generated dose figures are not dosing guidance.** They are the dispensed strengths of
  the substance, chosen so a synthetic order looks like an order; they ignore renal and
  hepatic function, weight, age, interaction and indication.

- **NHS numbers default to the officially reserved 999 test range**, so a generated
  identifier cannot be a real patient's. The unreserved range exists behind
  `nhs_number(official_test_range=False)` and is opt-in for exactly that reason.

- **Reference intervals are not a laboratory's reference intervals.** The ranges in `clinical_values.py` are round adult values from widely published references, chosen so generated records look plausible. Real intervals vary by assay, analyser, population, sex, age and pregnancy, and every real report carries its own. Never interpret a generated value against them.

- **Facility names are curated fictional names**, drawn from a fixed list per locale (`facility_names.py`, written by `scripts/generate_facility_names.py`): a few invented place names crossed with that country's facility patterns. Each place name was screened on **2026-12-12** against an append-only denylist and against every place name Faker's address providers ship, and read in an **LLM reading pass**. The same day every place name was searched in **OpenStreetMap** for its country, and the English ones in the **NHS Organisation Data Service**; eleven found as real settlements were replaced and went into the denylist. The other national registers (CNES, FINESS, the Spanish and German hospital catalogues, a Chinese registry) were not searched. Reports of a collision are welcome and land in the denylist.

- **Diagnoses & ICD-10 codes** are drawn from real classifications so records look realistic. Granular codes are **ICD-10-CM** (produced by CDC/NCHS and distributed free by the U.S. government); base codes are **WHO ICD-10**, © World Health Organization, used under [**CC BY-ND 3.0 IGO**](https://creativecommons.org/licenses/by-nd/3.0/igo/) — reproduced verbatim, with attribution.
- **Generic drug names** are real non-proprietary names: the WHO **International Nonproprietary Name (INN)**, which WHO formally places in the public domain, or the name adopted in that locale's clinical use where it differs (the English catalogue uses *Acetaminophen* and *Albuterol*, the US-adopted names for INN paracetamol and salbutamol).
- **Brand drug names are curated fictional names**, drawn from a fixed list of 245 (`BRAND_DRUG_NAMES`) rather than assembled at random. Each was built from invented morphemes and then screened, on **2026-08-16**, against: WHO INN class stems; an append-only denylist of real products (including two FDA veterinary products that an earlier, human-brands-only screen missed); a list of offensive substrings; and every drug name this package itself ships. The list was then read name by name — which is only possible because it is 245 names and not the 31,500 the morphemes can produce, and is why it is a list at all.

  That is a **documented screen at a point in time, not a guarantee of global trademark non-collision** — no automated screen can give you that, and none was attempted. Brand names exist in every jurisdiction, class, and language, and new ones are registered daily. If one of these names collides with a real product, please [open an issue](https://github.com/rodrigobnogueira/faker-healthcare-provider/issues): it will be added to the denylist, which is append-only, and the list regenerated.

  The zh_CN Chinese names (`ZH_BRAND_NAMES`) go through the same screens plus one of their own — the characters that read as a generic drug rather than a brand (`维` = vitamin, `定` as in 安定/diazepam) — and then a **Simplified-Chinese reading pass**, asking of each pair: is it a real company or product, an ordinary word, a personal name, a place; does it read as a substance; does it read as a plausible invented brand at all. Two passes have run: **2026-08-16** read 64 candidates and rejected 58, and **2026-08-17** widened the character pool by eleven characters, read 370 more, rejected 337, and withdrew one of the six names the first pass had shipped (`复安`, the tail of 胃复安, the household name for metoclopramide). **25 names ship**, so a zh_CN `brand_drug()` draws 25 Chinese halves rather than 6.

  Twenty-five is the honest yield, not a target: the second pass read 370 candidates to add 20. Chinese pharmaceutical brands recycle `康`/`泰`/`瑞`/`舒`/`益`/`欣` across so many marketed products and companies that the pairs which sound most like a real brand are the likeliest to be one, and every rejection is recorded with its reason in `scripts/generate_brand_names.py`. Both passes were **an LLM reading pass — not a trademark search and not a native speaker's sign-off**; neither is claimed, and reports of a collision are welcome.

## Contributing

Bug reports, new conditions, and locale fixes are welcome. [CONTRIBUTING.md](CONTRIBUTING.md)
covers local setup, the six-locale parity rule, how medical facts and data licensing are
reviewed, and what tests a change needs.

## License

MIT
