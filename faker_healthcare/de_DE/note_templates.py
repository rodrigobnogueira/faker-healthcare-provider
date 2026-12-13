"""Wie der Katalog de_DE eine klinische Notiz formuliert (`clinical_note()`).

Nur die Wörter: der Aufbau der Notiz steht in `faker_healthcare/clinical_notes.py`.
Konventionen eines deutschen Arztbriefs: Patienten- oder Fallnummer, Datum mit Punkt,
Dezimalkomma, das Dosierschema "1-0-1", und Alkohol in Gramm pro Woche, weil die
britischen Einheiten des Pakets (8 g) im deutschen Befund nicht üblich sind.

Arzneimittelnamen stehen ohne Artikel, so dass keine Vorlage einen Namen deklinieren
muss ("Beginn mit Metformin", nicht "des Metformins").
"""

from ..types import NoteLanguage


NOTE_LANGUAGE: NoteLanguage = {
    "templates": {
        "header": (
            "{facility} - Ambulanter Arztbrief vom {note_date}",
            "Verlaufsnotiz, {facility}, {note_date}",
            "Datum: {note_date}. Einrichtung: {facility}",
        ),
        "identity": (
            "Name: {patient_name}, geb. am {dob}, Patienten-ID {record_number}",
            "{patient_name} (geb. {dob}; Fall-Nr. {record_number})",
            "Name: {patient_name} - Geburtsdatum: {dob} - Patientennummer: {record_number}",
        ),
        "kin": (
            "In Begleitung von {kin_name} ({kin_relationship}).",
            "Kontaktperson: {kin_name}, {kin_relationship}.",
            "Fremdanamnese durch {kin_name} ({kin_relationship}).",
        ),
        "presentation": (
            "{patient_ref}, {age} Jahre. Vorstellungsgrund: {symptom}.",
            "{patient_ref} ({age} J.). Hauptbeschwerde: {symptom}.",
            "Alter: {age} Jahre. Vorstellungsgrund: {symptom}.",
        ),
        "alcohol": (
            "Alkohol: ca. {alcohol_grams} g/Woche ({alcohol_category}).",
            "Alkoholkonsum: {alcohol_grams} g pro Woche ({alcohol_category}).",
            "Genussmittel: Alkohol {alcohol_grams} g/Woche ({alcohol_category}).",
        ),
        "alcohol_none": (
            "Kein Alkoholkonsum ({alcohol_category}).",
            "Alkohol: verneint ({alcohol_category}).",
            "Genussmittel: Alkohol wird verneint ({alcohol_category}).",
        ),
        "medication_current": (
            "Aktuelle Medikation: {medication_line}.",
            "Weiterhin {medication_line}.",
            "Dauermedikation: {medication_line}.",
        ),
        "medication_past": (
            "Frühere Medikation: {medication_line} (abgesetzt).",
            "Abgesetzt: {medication_line}.",
            "Vormedikation: {medication_line}.",
        ),
        "medication_future": (
            "Procedere: Beginn mit {medication_line}.",
            "Geplant: {medication_line}.",
            "Neu anzusetzen: {medication_line}.",
        ),
        "lab": (
            "Labor: {lab_line}.",
            "Aktuelle Laborwerte: {lab_line}.",
            "Laborbefund: {lab_line}.",
        ),
        "assessment": (
            "Testpsychologie: {assessment_line}.",
            "Skalenwert: {assessment_line}.",
            "Standardisierte Erhebung: {assessment_line}.",
        ),
        "impression": (
            "Diagnose: {diagnosis} ({icd10}).",
            "Beurteilung: {diagnosis}, ICD-10 {icd10}.",
            "Verdachtsdiagnose: {diagnosis} [{icd10}].",
        ),
        "signature": (
            "{clinician_name}, {job_title}",
            "gez. {clinician_name} ({job_title})",
            "Mit freundlichen Grüßen, {clinician_name}, {job_title}",
        ),
    },
    "full_name": "{given} {family}",
    "patient_references": {
        "female": ("{given} {family}", "Frau {family}", "Frau {given} {family}"),
        "male": ("{given} {family}", "Herr {family}", "Herr {given} {family}"),
        "x": ("{given} {family}",),
    },
    "month_names": ("Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"),
    "date_formats": ("{dd}.{mm}.{yyyy}", "{d}. {month} {yyyy}", "{yyyy}-{mm}-{dd}"),
    "decimal_separator": ",",
    "route_shorthand": {
        "oral": "p.o.",
        "intravenous": "i.v.",
        "subcutaneous": "s.c.",
        "inhaled": "inhalativ",
        "sublingual": "s.l.",
        "ophthalmic": "in beide Augen",
    },
    "frequency_shorthand": {
        "once_daily": "1-0-0",
        "twice_daily": "1-0-1",
        "three_times_daily": "1-1-1",
        "four_times_daily": "1-1-1-1",
        "at_night": "0-0-1",
        "as_required": "bei Bedarf",
        "once_weekly": "1x wöchentlich",
        "every_three_weeks": "alle 3 Wochen",
    },
    "unit_words": {"mg": "mg", "µg": "µg", "g": "g", "mL": "ml", "IU": "I.E.", "drop": "Tropfen"},
    "medication_line": "{medication} {dose} {unit} {route} {frequency}",
    "lab_line": "{analyte} {value} {unit}",
    "abnormal_lab_line": "{analyte} {value} {unit} ({flag})",
    "assessment_line": "{instrument} {score}/{max_score} ({severity})",
    "vital_line": "{vital} {value} {unit}",
    "vital_units": {"mmHg": "mmHg", "bpm": "Schläge/min", "breaths/min": "Atemzüge/min", "°C": "°C", "%": "%"},
    "facility_address": "{street_address}\n{postcode} {place}",
    "padding_templates": {
        "history": (
            "Weiterhin angegeben: {symptom}.",
            "{patient_ref} berichtet seit einigen Wochen über: {symptom}.",
            "Erweiterte Anamnese: {symptom}.",
            "Auf gezielte Nachfrage: {symptom}.",
        ),
        "observation": (
            "Vitalparameter: {vital_line}.",
            "Klinischer Befund: {vital_line}.",
            "In der Sprechstunde gemessen: {vital_line}.",
            "Kontrollmessung: {vital_line}.",
        ),
        "plan": (
            "Diagnose {diagnosis} erläutert, Fragen beantwortet.",
            "{patient_ref} ist mit dem Procedere einverstanden.",
            "Bei Verschlechterung ({symptom}) umgehende Wiedervorstellung empfohlen.",
            "Schriftliche Informationen zu {diagnosis} ausgehändigt.",
            "Therapie bei {diagnosis} beim nächsten Termin überprüfen.",
        ),
        "follow_up": (
            "Wiedervorstellung in der Ambulanz in sechs Wochen.",
            "Kontrolle in drei Monaten, bei Bedarf früher.",
            "Brief nachrichtlich an die Hausarztpraxis.",
            "Derzeit keine weitere Diagnostik geplant.",
        ),
    },
}
