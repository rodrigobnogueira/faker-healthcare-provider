"""Cómo redacta una nota clínica el catálogo es_ES (`clinical_note()`).

Solo las palabras: la estructura de la nota vive en `faker_healthcare/clinical_notes.py`.
Convenciones de una historia clínica española: número de historia clínica (NHC), fechas
con el día primero, coma decimal, pauta "cada 12 h", y el alcohol en gramos por semana,
porque las unidades británicas del paquete (8 g) no son la UBE española (10 g).
"""

from ..types import NoteLanguage


NOTE_LANGUAGE: NoteLanguage = {
    "templates": {
        "header": (
            "{facility}. Informe de consulta, {note_date}",
            "Nota clínica - {facility} - {note_date}",
            "Fecha: {note_date}. Centro: {facility}",
        ),
        "identity": (
            "Paciente: {patient_name}. Fecha de nacimiento: {dob}. NHC: {record_number}",
            "{patient_name} (F. nac. {dob}; NHC {record_number})",
            "Nombre: {patient_name} - Nacimiento: {dob} - N.º de historia clínica: {record_number}",
        ),
        "kin": (
            "Acude con {kin_name} ({kin_relationship}).",
            "Familiar de referencia: {kin_name}, {kin_relationship}.",
            "Información aportada por {kin_name} ({kin_relationship}).",
        ),
        "presentation": (
            "{patient_ref}, {age} años. Motivo de consulta: {symptom}.",
            "{patient_ref} ({age} años). Consulta por: {symptom}.",
            "Edad: {age} años. Motivo de consulta: {symptom}.",
        ),
        "alcohol": (
            "Alcohol: {alcohol_grams} g/semana ({alcohol_category}).",
            "Consumo de alcohol de unos {alcohol_grams} g a la semana ({alcohol_category}).",
            "Hábitos tóxicos: alcohol {alcohol_grams} g/semana ({alcohol_category}).",
        ),
        "alcohol_none": (
            "No consume alcohol ({alcohol_category}).",
            "Alcohol: no ({alcohol_category}).",
            "Hábitos tóxicos: niega consumo de alcohol ({alcohol_category}).",
        ),
        "medication_current": (
            "Tratamiento actual: {medication_line}.",
            "Continúa con {medication_line}.",
            "En tratamiento con {medication_line}.",
        ),
        "medication_past": (
            "Tratamiento previo: {medication_line} (suspendido).",
            "Tratamiento suspendido: {medication_line}.",
            "Ha tomado {medication_line} anteriormente.",
        ),
        "medication_future": (
            "Plan: iniciar {medication_line}.",
            "Se pauta {medication_line}.",
            "Pendiente de iniciar {medication_line}.",
        ),
        "lab": (
            "Analítica: {lab_line}.",
            "Resultados recientes: {lab_line}.",
            "Laboratorio: {lab_line}.",
        ),
        "assessment": (
            "Escalas: {assessment_line}.",
            "Puntuación en escala: {assessment_line}.",
            "Valoración estandarizada: {assessment_line}.",
        ),
        "impression": (
            "Juicio clínico: {diagnosis} ({icd10}).",
            "Diagnóstico: {diagnosis}, CIE-10 {icd10}.",
            "Impresión diagnóstica: {diagnosis} [{icd10}].",
        ),
        "signature": (
            "Fdo.: {clinician_name}, {job_title}",
            "{clinician_name} ({job_title})",
            "Profesional: {clinician_name}, {job_title}.",
        ),
    },
    "full_name": "{given} {family}",
    "patient_references": {
        "female": ("{given} {family}", "Sra. {family}", "{given}"),
        "male": ("{given} {family}", "Sr. {family}", "{given}"),
        "x": ("{given} {family}", "Paciente {given} {family}", "{given}"),
    },
    "month_names": ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"),
    "date_formats": ("{dd}/{mm}/{yyyy}", "{d} de {month} de {yyyy}", "{dd}-{mm}-{yyyy}"),
    "decimal_separator": ",",
    "route_shorthand": {
        "oral": "VO",
        "intravenous": "IV",
        "subcutaneous": "SC",
        "inhaled": "inhalada",
        "sublingual": "SL",
        "ophthalmic": "vía oftálmica",
    },
    "frequency_shorthand": {
        "once_daily": "cada 24 h",
        "twice_daily": "cada 12 h",
        "three_times_daily": "cada 8 h",
        "four_times_daily": "cada 6 h",
        "at_night": "por la noche",
        "as_required": "si precisa",
        "once_weekly": "semanal",
        "every_three_weeks": "cada 3 semanas",
    },
    "unit_words": {"mg": "mg", "µg": "mcg", "g": "g", "mL": "ml", "IU": "UI", "drop": "gota"},
    "medication_line": "{medication} {dose} {unit} {route} {frequency}",
    "lab_line": "{analyte} {value} {unit}",
    "abnormal_lab_line": "{analyte} {value} {unit} ({flag})",
    "assessment_line": "{instrument} {score}/{max_score} ({severity})",
    "vital_line": "{vital} {value} {unit}",
    "vital_units": {"mmHg": "mmHg", "bpm": "lpm", "breaths/min": "rpm", "°C": "°C", "%": "%"},
    "facility_address": "{street_address}\n{postcode} {place}",
    "padding_templates": {
        "history": (
            "Refiere además: {symptom}.",
            "{patient_ref} describe en las últimas semanas: {symptom}.",
            "Anamnesis ampliada: {symptom}, persistente.",
            "A la anamnesis dirigida: {symptom}.",
        ),
        "observation": (
            "Constantes: {vital_line}.",
            "Exploración física: {vital_line}.",
            "Registro en consulta: {vital_line}.",
            "Nueva toma: {vital_line}.",
        ),
        "plan": (
            "Se explica el diagnóstico de {diagnosis} y se resuelven dudas.",
            "{patient_ref} comprende y acepta el plan.",
            "Se indica reconsultar si empeora el síntoma referido ({symptom}).",
            "Se entrega información por escrito sobre {diagnosis}.",
            "Revisar el tratamiento de {diagnosis} en la próxima consulta.",
        ),
        "follow_up": (
            "Revisión en consultas externas en seis semanas.",
            "Nueva cita en tres meses, antes si precisa.",
            "Se remite informe a su médico de atención primaria.",
            "No se solicitan nuevas pruebas por el momento.",
        ),
    },
}
