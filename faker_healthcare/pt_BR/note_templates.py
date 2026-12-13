"""Como o catálogo pt_BR redige uma nota clínica (`clinical_note()`).

Só as palavras: a estrutura da nota fica em `faker_healthcare/clinical_notes.py`.
Convenções de um prontuário brasileiro: número de prontuário, datas com o dia primeiro,
vírgula decimal, posologia "12/12h", e o álcool em gramas por semana, porque as unidades
britânicas do pacote (8 g) não são a dose-padrão usada no Brasil.
"""

from ..types import NoteLanguage


NOTE_LANGUAGE: NoteLanguage = {
    "templates": {
        "header": (
            "{facility} - Evolução ambulatorial, {note_date}",
            "Nota clínica - {facility} - {note_date}",
            "Data: {note_date}. Unidade: {facility}",
        ),
        "identity": (
            "Paciente: {patient_name}. Data de nascimento: {dob}. Prontuário: {record_number}",
            "{patient_name} (DN {dob}; prontuário nº {record_number})",
            "Nome: {patient_name} - Nascimento: {dob} - Registro: {record_number}",
        ),
        "kin": (
            "Comparece com {kin_name} ({kin_relationship}).",
            "Responsável: {kin_name}, {kin_relationship}.",
            "Informações fornecidas por {kin_name} ({kin_relationship}).",
        ),
        "presentation": (
            "{patient_ref}, {age} anos. Queixa principal: {symptom}.",
            "{patient_ref} ({age} anos). Queixa: {symptom}.",
            "Idade: {age} anos. QP: {symptom}.",
        ),
        "alcohol": (
            "Etilismo: {alcohol_grams} g/semana ({alcohol_category}).",
            "Consumo de álcool de cerca de {alcohol_grams} g por semana ({alcohol_category}).",
            "Álcool: {alcohol_grams} g/semana ({alcohol_category}).",
        ),
        "alcohol_none": (
            "Nega etilismo ({alcohol_category}).",
            "Não consome bebidas alcoólicas ({alcohol_category}).",
            "Álcool: não ({alcohol_category}).",
        ),
        "medication_current": (
            "Em uso de {medication_line}.",
            "Medicação atual: {medication_line}.",
            "Mantém {medication_line}.",
        ),
        "medication_past": (
            "Uso prévio de {medication_line}, suspenso.",
            "Medicação anterior: {medication_line}.",
            "Medicação suspensa: {medication_line}.",
        ),
        "medication_future": (
            "Plano: iniciar {medication_line}.",
            "Programado início de {medication_line}.",
            "Conduta: iniciar {medication_line}.",
        ),
        "lab": (
            "Exames: {lab_line}.",
            "Resultados recentes: {lab_line}.",
            "Laboratório: {lab_line}.",
        ),
        "assessment": (
            "Escalas: {assessment_line}.",
            "Pontuação: {assessment_line}.",
            "Escala aplicada: {assessment_line}.",
        ),
        "impression": (
            "Hipótese diagnóstica: {diagnosis} ({icd10}).",
            "Diagnóstico: {diagnosis}, CID-10 {icd10}.",
            "HD: {diagnosis} [{icd10}].",
        ),
        "signature": (
            "{clinician_name}, {job_title}",
            "Assinado: {clinician_name} ({job_title})",
            "Profissional responsável: {clinician_name}, {job_title}.",
        ),
    },
    "full_name": "{given} {family}",
    "patient_references": {
        "female": ("{given} {family}", "Sra. {family}", "{given}"),
        "male": ("{given} {family}", "Sr. {family}", "{given}"),
        "x": ("{given} {family}", "Paciente {given} {family}", "{given}"),
    },
    "month_names": ("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"),
    "date_formats": ("{dd}/{mm}/{yyyy}", "{d} de {month} de {yyyy}", "{dd}.{mm}.{yyyy}"),
    "decimal_separator": ",",
    "route_shorthand": {
        "oral": "VO",
        "intravenous": "EV",
        "subcutaneous": "SC",
        "inhaled": "via inalatória",
        "sublingual": "SL",
        "ophthalmic": "via oftálmica",
    },
    "frequency_shorthand": {
        "once_daily": "1x/dia",
        "twice_daily": "12/12h",
        "three_times_daily": "8/8h",
        "four_times_daily": "6/6h",
        "at_night": "à noite",
        "as_required": "se necessário",
        "once_weekly": "1x/semana",
        "every_three_weeks": "a cada 3 semanas",
    },
    "unit_words": {"mg": "mg", "µg": "mcg", "g": "g", "mL": "mL", "IU": "UI", "drop": "gota"},
    "medication_line": "{medication} {dose} {unit} {route} {frequency}",
    "lab_line": "{analyte} {value} {unit}",
    "abnormal_lab_line": "{analyte} {value} {unit} ({flag})",
    "assessment_line": "{instrument} {score}/{max_score} ({severity})",
    "vital_line": "{vital} {value} {unit}",
    "vital_units": {"mmHg": "mmHg", "bpm": "bpm", "breaths/min": "irpm", "°C": "°C", "%": "%"},
    "facility_address": "{street_address}\n{place}\nCEP {postcode}",
    "padding_templates": {
        "history": (
            "Refere também: {symptom}.",
            "{patient_ref} relata nas últimas semanas: {symptom}.",
            "História adicional: {symptom}, em curso.",
            "Ao interrogatório dirigido: {symptom}.",
        ),
        "observation": (
            "Sinais vitais: {vital_line}.",
            "Ao exame: {vital_line}.",
            "Aferição na consulta: {vital_line}.",
            "Reavaliação: {vital_line}.",
        ),
        "plan": (
            "Diagnóstico de {diagnosis} explicado; dúvidas esclarecidas.",
            "{patient_ref} ciente e de acordo com a conduta.",
            "Oriento retorno imediato em caso de piora: {symptom}.",
            "Entregues orientações por escrito sobre {diagnosis}.",
            "Reavaliar o manejo de {diagnosis} na próxima consulta.",
        ),
        "follow_up": (
            "Retorno ambulatorial em seis semanas.",
            "Retorno em três meses ou antes, se necessário.",
            "Seguimento compartilhado com a equipe de Atenção Primária.",
            "Sem novos exames solicitados no momento.",
        ),
    },
}
