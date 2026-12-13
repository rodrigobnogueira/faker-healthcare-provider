"""Comment le catalogue fr_FR rédige une note clinique (`clinical_note()`).

Les mots seulement : la structure de la note vit dans `faker_healthcare/clinical_notes.py`.
Conventions d'un dossier hospitalier français : IPP, dates jour-mois-année, virgule
décimale, posologie « 2 fois/j », et l'alcool en grammes par semaine, car les unités
britanniques du paquet (8 g) ne sont pas le verre standard français (10 g).

Les médicaments restent en anglais, comme dans le catalogue fr_FR (voir AGENTS.md). Les
gabarits évitent de placer un nom de médicament après « de », qui demanderait une élision
(« d'Amlodipine ») que le gabarit ne peut pas faire.
"""

from ..types import NoteLanguage


NOTE_LANGUAGE: NoteLanguage = {
    "templates": {
        "header": (
            "{facility} - Compte rendu de consultation du {note_date}",
            "Note clinique - {facility} - {note_date}",
            "Date : {note_date}. Établissement : {facility}",
        ),
        "identity": (
            "Patient : {patient_name}. Date de naissance : {dob}. IPP : {record_number}",
            "{patient_name} (DDN {dob} ; IPP {record_number})",
            "Nom : {patient_name} - Date de naissance : {dob} - N° de dossier : {record_number}",
        ),
        "kin": (
            "Accompagnant : {kin_name} ({kin_relationship}).",
            "Personne de confiance : {kin_name}, {kin_relationship}.",
            "Informations recueillies auprès de {kin_name} ({kin_relationship}).",
        ),
        "presentation": (
            "{patient_ref}, {age} ans. Motif de consultation : {symptom}.",
            "{patient_ref} ({age} ans). Plainte principale : {symptom}.",
            "Âge : {age} ans. Motif : {symptom}.",
        ),
        "alcohol": (
            "Alcool : {alcohol_grams} g/semaine ({alcohol_category}).",
            "Consommation d'alcool d'environ {alcohol_grams} g par semaine ({alcohol_category}).",
            "Habitudes : alcool {alcohol_grams} g/semaine ({alcohol_category}).",
        ),
        "alcohol_none": (
            "Pas de consommation d'alcool ({alcohol_category}).",
            "Alcool : non ({alcohol_category}).",
            "Ne consomme pas d'alcool ({alcohol_category}).",
        ),
        "medication_current": (
            "Traitement en cours : {medication_line}.",
            "Poursuite du traitement : {medication_line}.",
            "Traitement habituel : {medication_line}.",
        ),
        "medication_past": (
            "Ancien traitement : {medication_line} (arrêté).",
            "Traitement arrêté : {medication_line}.",
            "Antécédent de traitement par {medication_line}.",
        ),
        "medication_future": (
            "Conduite à tenir : débuter {medication_line}.",
            "À introduire : {medication_line}.",
            "Prévu : {medication_line}.",
        ),
        "lab": (
            "Bilan biologique : {lab_line}.",
            "Résultats récents : {lab_line}.",
            "Biologie : {lab_line}.",
        ),
        "assessment": (
            "Échelles : {assessment_line}.",
            "Score : {assessment_line}.",
            "Évaluation standardisée : {assessment_line}.",
        ),
        "impression": (
            "Diagnostic retenu : {diagnosis} ({icd10}).",
            "Diagnostic : {diagnosis}, CIM-10 {icd10}.",
            "Hypothèse diagnostique : {diagnosis} [{icd10}].",
        ),
        "signature": (
            "{clinician_name}, {job_title}",
            "Signé : {clinician_name} ({job_title})",
            "Rédigé par {clinician_name}, {job_title}.",
        ),
    },
    "full_name": "{given} {family}",
    "patient_references": {
        "female": ("{given} {family}", "Mme {family}", "Mme {given} {family}"),
        "male": ("{given} {family}", "M. {family}", "M. {given} {family}"),
        "x": ("{given} {family}",),
    },
    "month_names": ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"),
    "date_formats": ("{dd}/{mm}/{yyyy}", "{d} {month} {yyyy}", "{dd}-{mm}-{yyyy}"),
    "decimal_separator": ",",
    "route_shorthand": {
        "oral": "per os",
        "intravenous": "IV",
        "subcutaneous": "SC",
        "inhaled": "en inhalation",
        "sublingual": "sublingual",
        "ophthalmic": "en collyre",
    },
    "frequency_shorthand": {
        "once_daily": "1 fois/j",
        "twice_daily": "2 fois/j",
        "three_times_daily": "3 fois/j",
        "four_times_daily": "4 fois/j",
        "at_night": "le soir",
        "as_required": "si besoin",
        "once_weekly": "1 fois/semaine",
        "every_three_weeks": "toutes les 3 semaines",
    },
    "unit_words": {"mg": "mg", "µg": "µg", "g": "g", "mL": "mL", "IU": "UI", "drop": "goutte"},
    "medication_line": "{medication} {dose} {unit} {route} {frequency}",
    "lab_line": "{analyte} {value} {unit}",
    "abnormal_lab_line": "{analyte} {value} {unit} ({flag})",
    "assessment_line": "{instrument} {score}/{max_score} ({severity})",
    "vital_line": "{vital} {value} {unit}",
    "vital_units": {"mmHg": "mmHg", "bpm": "bpm", "breaths/min": "cycles/min", "°C": "°C", "%": "%"},
    "facility_address": "{street_address}\n{postcode} {place}",
    "padding_templates": {
        "history": (
            "Signale également : {symptom}.",
            "{patient_ref} rapporte depuis quelques semaines : {symptom}.",
            "Anamnèse complémentaire : {symptom}.",
            "À l'interrogatoire : {symptom}.",
        ),
        "observation": (
            "Constantes : {vital_line}.",
            "À l'examen : {vital_line}.",
            "Mesure en consultation : {vital_line}.",
            "Contrôle : {vital_line}.",
        ),
        "plan": (
            "Diagnostic de {diagnosis} expliqué, questions abordées.",
            "{patient_ref} adhère au projet de soins.",
            "Consignes de reconsultation données en cas d'aggravation : {symptom}.",
            "Information écrite remise sur : {diagnosis}.",
            "Réévaluation de la prise en charge ({diagnosis}) à la prochaine consultation.",
        ),
        "follow_up": (
            "Prochain rendez-vous en consultation dans six semaines.",
            "À revoir dans trois mois, plus tôt si besoin.",
            "Courrier adressé au médecin traitant.",
            "Pas d'examen complémentaire demandé à ce stade.",
        ),
    },
}
