"""zh_CN 目录撰写临床记录的方式（`clinical_note()`）。

只有措辞：记录的结构在 `faker_healthcare/clinical_notes.py`。
遵循中国病历习惯：病案号/住院号，"年月日"日期，用药简写（po、ih、bid、qn、prn），
饮酒量以每周克数表示（本包的英国酒精单位为 8 克，中国病历不使用）。
`month_names` 为保持各语言键一致而定义，中文日期格式不使用月份名称。
"""

from ..types import NoteLanguage


NOTE_LANGUAGE: NoteLanguage = {
    "templates": {
        "header": (
            "{facility} 门诊病历 {note_date}",
            "{facility}病程记录（{note_date}）",
            "就诊日期：{note_date}，就诊机构：{facility}",
        ),
        "identity": (
            "患者：{patient_name}，出生日期：{dob}，病案号：{record_number}",
            "{patient_name}（出生日期 {dob}；住院号 {record_number}）",
            "姓名：{patient_name}　出生日期：{dob}　门诊号：{record_number}",
        ),
        "kin": (
            "由{kin_relationship}{kin_name}陪同就诊。",
            "联系人：{kin_name}（{kin_relationship}）。",
            "病史由{kin_relationship}{kin_name}代述。",
        ),
        "presentation": (
            "{patient_ref}，{age}岁。主诉：{symptom}。",
            "{patient_ref}（{age}岁），因{symptom}就诊。",
            "年龄：{age}岁。主诉：{symptom}。",
        ),
        "alcohol": (
            "饮酒史：约{alcohol_grams}克/周（{alcohol_category}）。",
            "饮酒约每周{alcohol_grams}克（{alcohol_category}）。",
            "个人史：饮酒，每周约{alcohol_grams}克（{alcohol_category}）。",
        ),
        "alcohol_none": (
            "否认饮酒史（{alcohol_category}）。",
            "不饮酒（{alcohol_category}）。",
            "个人史：无饮酒（{alcohol_category}）。",
        ),
        "medication_current": (
            "目前用药：{medication_line}。",
            "继续{medication_line}。",
            "现用药：{medication_line}。",
        ),
        "medication_past": (
            "既往用药：{medication_line}（已停用）。",
            "已停用{medication_line}。",
            "曾使用{medication_line}。",
        ),
        "medication_future": (
            "计划：加用{medication_line}。",
            "拟开始{medication_line}。",
            "处理：予{medication_line}。",
        ),
        "lab": (
            "化验：{lab_line}。",
            "近期检查结果：{lab_line}。",
            "实验室检查：{lab_line}。",
        ),
        "assessment": (
            "量表评估：{assessment_line}。",
            "评分：{assessment_line}。",
            "量表：{assessment_line}。",
        ),
        "impression": (
            "初步诊断：{diagnosis}（{icd10}）。",
            "诊断：{diagnosis}，ICD-10 {icd10}。",
            "印象：{diagnosis}［{icd10}］。",
        ),
        "signature": (
            "{job_title} {clinician_name}",
            "签名：{clinician_name}（{job_title}）",
            "记录者：{job_title}{clinician_name}",
        ),
    },
    "full_name": "{family}{given}",
    "patient_references": {
        "female": ("{family}{given}", "{family}女士", "患者{family}{given}"),
        "male": ("{family}{given}", "{family}先生", "患者{family}{given}"),
        "x": ("{family}{given}", "患者{family}{given}"),
    },
    "month_names": ("一月", "二月", "三月", "四月", "五月", "六月", "七月", "八月", "九月", "十月", "十一月", "十二月"),
    "date_formats": ("{yyyy}年{m}月{d}日", "{yyyy}-{mm}-{dd}", "{yyyy}/{mm}/{dd}"),
    "decimal_separator": ".",
    "route_shorthand": {
        "oral": "po",
        "intravenous": "iv",
        "subcutaneous": "ih",
        "inhaled": "吸入",
        "sublingual": "舌下含服",
        "ophthalmic": "滴眼",
    },
    "frequency_shorthand": {
        "once_daily": "qd",
        "twice_daily": "bid",
        "three_times_daily": "tid",
        "four_times_daily": "qid",
        "at_night": "qn",
        "as_required": "prn",
        "once_weekly": "每周一次",
        "every_three_weeks": "每3周一次",
    },
    "unit_words": {"mg": "mg", "µg": "μg", "g": "g", "mL": "ml", "IU": "IU", "drop": "滴"},
    "medication_line": "{medication} {dose} {unit} {route} {frequency}",
    "lab_line": "{analyte} {value} {unit}",
    "abnormal_lab_line": "{analyte} {value} {unit}（{flag}）",
    "assessment_line": "{instrument} {score}/{max_score}（{severity}）",
    "vital_line": "{vital} {value} {unit}",
    "vital_units": {"mmHg": "mmHg", "bpm": "次/分", "breaths/min": "次/分", "°C": "℃", "%": "%"},
    "facility_address": "{place}{street_address}\n邮编：{postcode}",
    "padding_templates": {
        "history": (
            "另诉{symptom}。",
            "{patient_ref}近数周出现{symptom}。",
            "补充病史：{symptom}，持续存在。",
            "追问病史：{symptom}。",
        ),
        "observation": (
            "生命体征：{vital_line}。",
            "查体：{vital_line}。",
            "门诊测量：{vital_line}。",
            "复测：{vital_line}。",
        ),
        "plan": (
            "已解释{diagnosis}的诊断，解答相关疑问。",
            "{patient_ref}知晓病情，同意治疗方案。",
            "如{symptom}加重，及时复诊。",
            "已发放{diagnosis}相关健康教育资料。",
            "下次复诊时评估{diagnosis}的治疗效果。",
        ),
        "follow_up": (
            "六周后门诊复诊。",
            "三个月后复查，如有不适随时就诊。",
            "病历摘要抄送社区全科医生。",
            "目前暂不安排进一步检查。",
        ),
    },
}
