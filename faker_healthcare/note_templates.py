"""How the English catalogue writes a clinical note (`clinical_note()`).

Words only. The slots, their order, the placeholders each one may use and which values
are identifying live once in `faker_healthcare/clinical_notes.py`; every locale's copy of
this module defines the same keys, and `tests/test_notes.py` checks each template against
the placeholders its slot allows.

The English note follows NHS record conventions: it carries an NHS Number, day-first
dates, British clinical shorthand (BD, TDS, nocte, PRN) and "units" written out, the way
UK prescribing guidance asks. The clinical catalogue it quotes (disease names, analyte
labels) is US English, like the rest of the base data; the note does not respell it.

Templates are clinical phrasing written for this package. None of them reproduces an
assessment instrument's items: the assessment line carries the instrument's name, the
score, the maximum and the band, and nothing else (see `assessments.py`).
"""

from .types import NoteLanguage


NOTE_LANGUAGE: NoteLanguage = {
    "templates": {
        "header": (
            "{facility} - outpatient clinic letter, {note_date}",
            "Clinic note, {facility}, {note_date}",
            "{note_date}: seen in clinic at {facility}",
        ),
        "identity": (
            "Re: {patient_name}, DOB {dob}, NHS number {nhs_number}, hospital no. {record_number}",
            "Patient: {patient_name} (DOB: {dob}; NHS No: {nhs_number}; MRN: {record_number})",
            "Name: {patient_name}  D.O.B. {dob}  NHS {nhs_number}  Hosp. no. {record_number}",
        ),
        "kin": (
            "Attended with {kin_name} ({kin_relationship}).",
            "Next of kin: {kin_name}, {kin_relationship}.",
            "Collateral history from {kin_name} ({kin_relationship}).",
        ),
        "presentation": (
            "{patient_ref}, aged {age}. Presenting complaint: {symptom}.",
            "{patient_ref} ({age}) - main concern: {symptom}.",
            "Age {age}. PC: {symptom}.",
        ),
        "alcohol": (
            "Alcohol: {alcohol_units} units/week ({alcohol_category}).",
            "Drinks approximately {alcohol_units} units of alcohol per week ({alcohol_category}).",
            "EtOH {alcohol_units} u/wk ({alcohol_category}).",
        ),
        "alcohol_none": (
            "Alcohol: none ({alcohol_category}).",
            "Does not drink alcohol ({alcohol_category}).",
            "EtOH: {alcohol_units} units/week ({alcohol_category}).",
        ),
        "medication_current": (
            "Current medication: {medication_line}.",
            "Remains on {medication_line}.",
            "Rx: {medication_line}.",
        ),
        "medication_past": (
            "Previously on {medication_line}, since stopped.",
            "Past medication: {medication_line}.",
            "Stopped: {medication_line}.",
        ),
        "medication_future": (
            "Plan: start {medication_line}.",
            "To commence {medication_line}.",
            "Planned: {medication_line}.",
        ),
        "lab": (
            "Bloods: {lab_line}.",
            "Recent results: {lab_line}.",
            "Labs - {lab_line}.",
        ),
        "assessment": (
            "Scores: {assessment_line}.",
            "Rating scale today: {assessment_line}.",
            "Standardised assessment: {assessment_line}.",
        ),
        "impression": (
            "Impression: {diagnosis} ({icd10}).",
            "Diagnosis: {diagnosis}, ICD-10 {icd10}.",
            "Working diagnosis: {diagnosis} [{icd10}].",
        ),
        "signature": (
            "{clinician_name}, {job_title}",
            "Signed: {clinician_name} ({job_title})",
            "Seen by {clinician_name}, {job_title}.",
        ),
    },
    "full_name": "{given} {family}",
    "patient_references": {
        "female": ("{given} {family}", "Ms {family}", "Mrs {family}", "{given}"),
        "male": ("{given} {family}", "Mr {family}", "{given}"),
        "x": ("{given} {family}", "Mx {family}", "{given}"),
    },
    "month_names": ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"),
    "date_formats": ("{dd}/{mm}/{yyyy}", "{d} {month} {yyyy}", "{yyyy}-{mm}-{dd}"),
    "decimal_separator": ".",
    "route_shorthand": {
        "oral": "PO",
        "intravenous": "IV",
        "subcutaneous": "SC",
        "inhaled": "INH",
        "sublingual": "SL",
        "ophthalmic": "to both eyes",
    },
    "frequency_shorthand": {
        "once_daily": "OD",
        "twice_daily": "BD",
        "three_times_daily": "TDS",
        "four_times_daily": "QDS",
        "at_night": "nocte",
        "as_required": "PRN",
        "once_weekly": "once weekly",
        "every_three_weeks": "every 3 weeks",
    },
    "unit_words": {"mg": "mg", "µg": "micrograms", "g": "g", "mL": "mL", "IU": "units", "drop": "drop"},
    "medication_line": "{medication} {dose} {unit} {route} {frequency}",
    "lab_line": "{analyte} {value} {unit}",
    "abnormal_lab_line": "{analyte} {value} {unit} ({flag})",
    "assessment_line": "{instrument} {score}/{max_score} ({severity})",
    "vital_line": "{vital} {value} {unit}",
    "vital_units": {"mmHg": "mmHg", "bpm": "bpm", "breaths/min": "breaths/min", "°C": "°C", "%": "%"},
    "facility_address": "{street_address}\n{place}\n{postcode}",
    "padding_templates": {
        "history": (
            "Also reports: {symptom}.",
            "{patient_ref} reports, over recent weeks: {symptom}.",
            "Further history: {symptom}, ongoing.",
            "On direct questioning: {symptom}.",
        ),
        "observation": (
            "Observations: {vital_line}.",
            "On examination: {vital_line}.",
            "Recorded in clinic: {vital_line}.",
            "Repeat observation: {vital_line}.",
        ),
        "plan": (
            "Diagnosis of {diagnosis} explained and questions answered.",
            "{patient_ref} understands and agrees with the plan.",
            "Safety-netting advice given regarding {symptom}.",
            "Written information about {diagnosis} provided.",
            "Management of {diagnosis} to be reviewed at the next appointment.",
        ),
        "follow_up": (
            "Follow-up in the outpatient clinic in six weeks.",
            "Review in clinic in three months, sooner if needed.",
            "Copy of this letter to the general practitioner.",
            "No further investigations requested at this stage.",
        ),
    },
}
