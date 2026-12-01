"""
Comprehensive DOCX thesis generator
Title: An Adaptive Multi-Agent Learning Framework for Near-Earth Object
Threat Assessment and Intelligent Acoustic Risk Monitoring

Usage:
    pip install python-docx pandas numpy matplotlib
    python generate_thesis.py

Run this script from the ROOT of your existing project folder.
It reads source files and CSV datasets if present. It does NOT invent
experimental results. Missing evidence is clearly marked for completion.
"""

from pathlib import Path
import os
import math
import textwrap
from datetime import date

import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


# -------------------- PROJECT CONFIGURATION --------------------

TITLE = (
    "AN ADAPTIVE MULTI-AGENT LEARNING FRAMEWORK FOR "
    "NEAR-EARTH OBJECT THREAT ASSESSMENT AND "
    "INTELLIGENT ACOUSTIC RISK MONITORING"
)
STUDENT_NAME = "Taeefa Farhana"
DEGREE = "Bachelor of Science (Honours) in Information and Communication Technology"
DEPARTMENT = "Department of Information and Communication Technology"
UNIVERSITY = "Islamic University, Bangladesh"
SUPERVISOR = "Professor Dr. Md. Sadek Ali"
SESSION = "2020–2021"

ROOT = Path(".")
OUTPUT_DIR = ROOT / "thesis"
OUTPUT_FILE = OUTPUT_DIR / "thesis.docx"

SOURCE_FILES = [
    ("A.1 Space Agent Data Collection", "space_agent/data_collection.py"),
    ("A.2 Space Agent Preprocessing", "space_agent/preprocessing.py"),
    ("A.3 Space Agent Model Training", "space_agent/model_training.py"),
    ("A.4 Space Agent Evaluation", "space_agent/evaluation.py"),
    ("A.5 Sound Agent Audio Preprocessing", "sound_agent/audio_preprocessing.py"),
    ("A.6 Sound Agent Baseline Classification", "sound_agent/classification.py"),
    ("A.7 Sound Agent Adaptive Filtering", "sound_agent/adaptive_filtering.py"),
    ("A.8 Sound Agent Evaluation", "sound_agent/evaluation.py"),
    ("A.9 Shared Performance Tracker", "adaptive_manager/performance_tracker.py"),
    ("A.10 Shared Adaptive Model Manager", "adaptive_manager/model_manager.py"),
    ("A.11 Streamlit Dashboard", "dashboard/app.py"),
]

NEO_CSV = Path("datasets/nasa_data/nasa_neo_raw.csv")
LOG_CSV = Path("results/tables/adaptive_system_logs.csv")


# -------------------- DOCUMENT HELPERS --------------------

doc = Document()

def set_cell_shading(cell, fill="D9EAF7"):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)

def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)

def setup_document():
    section = doc.sections[0]
    section.top_margin = Inches(0.85)
    section.bottom_margin = Inches(0.85)
    section.left_margin = Inches(1.25)
    section.right_margin = Inches(0.9)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)

    for style_name, size in [
        ("Title", 20), ("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 12)
    ]:
        st = styles[style_name]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0, 0, 0)

    # Header and footer
    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.CENTER
    header.add_run("ADAPTIVE MULTI-AGENT LEARNING FRAMEWORK").italic = True

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("Islamic University, Bangladesh  |  ")
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    footer._p.append(fld)

def add_paragraph(text="", bold_lead=None, align=None):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    if bold_lead and text.startswith(bold_lead):
        p.add_run(bold_lead).bold = True
        p.add_run(text[len(bold_lead):])
    else:
        p.add_run(str(text))
    p.paragraph_format.line_spacing = 1.5
    return p

def add_body(text):
    return add_paragraph(text)

def add_heading(text, level=1):
    return doc.add_heading(text, level=level)

def add_bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(text)
    return p

def add_number(text):
    p = doc.add_paragraph(style="List Number")
    p.add_run(text)
    return p

def add_table(headers, rows, style="Table Grid"):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = style
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    header_cells = table.rows[0].cells
    set_repeat_table_header(table.rows[0])
    for cell, heading in zip(header_cells, headers):
        cell.text = str(heading)
        set_cell_shading(cell)
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.name = "Times New Roman"
            run.font.size = Pt(10)
    for row in rows:
        cells = table.add_row().cells
        for cell, value in zip(cells, row):
            cell.text = str(value)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(9)
    doc.add_paragraph()
    return table

def add_code_block(code, max_chars=50000):
    # Keep source readable and avoid excessively long individual paragraphs.
    code = code[:max_chars]
    for line in code.splitlines():
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(line if line else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(8)

def add_page_break():
    doc.add_page_break()

def add_section_page(title, paragraphs, bullets=None):
    add_heading(title, 2)
    for para in paragraphs:
        add_body(para)
    if bullets:
        for item in bullets:
            add_bullet(item)

def add_chapter(chapter_title, intro, sections):
    add_page_break()
    add_heading(chapter_title, 1)
    add_body(intro)
    for heading, paragraphs, bullets in sections:
        add_section_page(heading, paragraphs, bullets)

def add_placeholder(label, explanation):
    p = doc.add_paragraph()
    r = p.add_run(f"[{label}: {explanation}]")
    r.bold = True
    r.font.color.rgb = RGBColor(160, 70, 0)


# -------------------- FRONT MATTER --------------------

setup_document()

# Cover
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("\n\n\n" + UNIVERSITY + "\n").bold = True
p.add_run(DEPARTMENT + "\n\n")
p.add_run(TITLE + "\n\n").bold = True
p.add_run("A Thesis Submitted in Partial Fulfilment of the Requirements\n")
p.add_run("for the Degree of\n" + DEGREE + "\n\n")
p.add_run("Submitted by\n").bold = True
p.add_run(STUDENT_NAME + "\n")
p.add_run("Session: " + SESSION + "\n\n")
p.add_run("Supervisor\n").bold = True
p.add_run(SUPERVISOR + "\n\n")
p.add_run("Department of Information and Communication Technology\n")
p.add_run("Islamic University, Kushtia, Bangladesh\n")
p.add_run(str(date.today().year))
add_page_break()

add_heading("DECLARATION", 1)
add_body(
    "I hereby declare that this thesis entitled “" + TITLE +
    "” is the result of work carried out by me under the supervision "
    "of " + SUPERVISOR + ". The work has not been submitted, either "
    "in whole or in part, to any other institution for an academic award. "
    "All external sources used in the preparation of this thesis must be "
    "properly acknowledged in the final submitted version."
)
add_body("Signature of the Student: ____________________")
add_body("Date: ____________________")
add_page_break()

add_heading("SUPERVISOR'S CERTIFICATE", 1)
add_body(
    "This is to certify that the thesis entitled “" + TITLE +
    "”, submitted by " + STUDENT_NAME + ", has been prepared under my "
    "supervision. The thesis is submitted to the Department of Information "
    "and Communication Technology, Islamic University, Bangladesh, in "
    "partial fulfilment of the requirements for the degree stated above."
)
add_body("Supervisor's Signature: ____________________")
add_body("Date: ____________________")
add_page_break()

add_heading("ACKNOWLEDGEMENT", 1)
add_body(
    "First and foremost, I express my gratitude to Almighty Allah for "
    "granting me the patience and strength to complete this research work. "
    "I sincerely thank my supervisor, " + SUPERVISOR +
    ", for academic guidance, constructive suggestions and encouragement. "
    "I also acknowledge the support of the faculty members and laboratory "
    "staff of the Department of Information and Communication Technology, "
    "Islamic University, Bangladesh. Finally, I am grateful to my family "
    "and well-wishers for their continued support."
)
add_page_break()

add_heading("ABSTRACT", 1)
add_body(
    "This thesis presents the design and development of an adaptive "
    "multi-agent learning framework that brings together two distinct "
    "intelligent monitoring tasks: near-Earth object (NEO) threat assessment "
    "and acoustic risk monitoring. The proposed architecture separates the "
    "application domains into a Space Agent and a Sound Agent while providing "
    "a shared adaptive manager and performance tracker for coordination, "
    "logging and model-management functions. The Space Agent is intended to "
    "collect and preprocess NEO observations, derive relevant features, "
    "train machine-learning models and estimate risk-related outputs. The "
    "Sound Agent is intended to preprocess audio signals, extract acoustic "
    "features, classify sound conditions and apply adaptive filtering or "
    "risk-response logic. A dashboard provides a unified view of agent "
    "outputs and system status. The framework is evaluated using the actual "
    "datasets, model outputs and execution logs generated by the project. "
    "Quantitative performance values must be populated from reproducible "
    "experiments; this document generator deliberately does not fabricate "
    "accuracy, latency or risk results. The work demonstrates a modular "
    "approach to multi-domain intelligent monitoring and identifies "
    "limitations and opportunities for future validation."
)
add_body("Keywords: Multi-agent system, machine learning, near-Earth objects, acoustic monitoring, adaptive learning, risk assessment.")
add_page_break()

add_heading("TABLE OF CONTENTS", 1)
p = doc.add_paragraph()
run = p.add_run()
fld = OxmlElement("w:fldSimple")
fld.set(qn("w:instr"), 'TOC \\o "1-3" \\h \\z \\u')
p._p.append(fld)
add_body("In Microsoft Word, right-click the table of contents and select “Update Field” → “Update entire table”.")
add_page_break()

add_heading("LIST OF FIGURES", 1)
add_body("Figure 3.1: Overall proposed multi-agent architecture")
add_body("Figure 3.2: Space Agent processing pipeline")
add_body("Figure 3.3: Sound Agent processing pipeline")
add_body("Figure 3.4: Shared adaptive manager workflow")
add_body("Figure 5.1: Dashboard layout")
add_body("Figure 6.1 onward: Experimental plots generated from actual evaluation outputs.")
add_page_break()

add_heading("LIST OF TABLES", 1)
for item in [
    "Table 2.1: Comparison of related research themes",
    "Table 3.1: Functional requirements",
    "Table 3.2: Non-functional requirements",
    "Table 4.1: NEO dataset attributes",
    "Table 4.2: Acoustic feature groups",
    "Table 5.1: Software and hardware environment",
    "Table 6.1: Space Agent evaluation results",
    "Table 6.2: Sound Agent evaluation results",
    "Table B.1: Sample NEO records",
    "Table B.2: Adaptive system execution logs",
]:
    add_body(item)
add_page_break()

add_heading("LIST OF ABBREVIATIONS", 1)
add_table(
    ["Abbreviation", "Meaning"],
    [
        ("AI", "Artificial Intelligence"),
        ("ML", "Machine Learning"),
        ("MAS", "Multi-Agent System"),
        ("NEO", "Near-Earth Object"),
        ("NASA", "National Aeronautics and Space Administration"),
        ("API", "Application Programming Interface"),
        ("CSV", "Comma-Separated Values"),
        ("RMS", "Root Mean Square"),
        ("FFT", "Fast Fourier Transform"),
        ("GUI", "Graphical User Interface"),
        ("UI", "User Interface"),
        ("ROC", "Receiver Operating Characteristic"),
        ("F1", "F1-score"),
    ],
)


# -------------------- CHAPTER 1 --------------------

chapter1 = [
("1.1 Background of the Study", [
    "Intelligent monitoring systems increasingly rely on data-driven methods to identify patterns, estimate risk and support decisions. Many real-world monitoring problems involve continuous streams of observations, uncertainty, changing conditions and the need to present understandable outputs to users. A modular software architecture can separate specialised processing tasks while retaining a common coordination layer.",
    "Near-Earth objects are asteroids and comets whose orbits bring them into the vicinity of Earth's orbit. Monitoring their physical and orbital characteristics is important for scientific observation and planetary-defence research. Publicly accessible NEO data services provide measurements and classifications that can be used to build data-processing and decision-support workflows. A machine-learning model may learn patterns in available attributes, but its output must not be interpreted as an authoritative impact prediction unless validated against suitable orbital and physical evidence.",
    "Acoustic monitoring is another important sensing problem. Audio signals contain information about sound events and environmental conditions. A sound-monitoring agent can transform a waveform into numerical features, classify the acoustic scene and support an appropriate response. Signal-processing choices, microphone characteristics, sampling rate and the quality of labelled data influence the reliability of the result.",
    "This project explores a shared adaptive multi-agent architecture for these two different application domains. The purpose of combining them is architectural: each agent retains its own data and models, while a shared manager offers common logging, status tracking and model-management interfaces."
], ["Separate domain-specific agents can be developed and tested independently.",
    "A shared manager can standardise status reporting and performance tracking.",
    "The dashboard can help users inspect outputs without directly interacting with model internals."]),
("1.2 Problem Statement", [
    "Many prototype intelligent-monitoring applications are developed as isolated scripts. Such implementations can become difficult to extend, compare and maintain when they use different data formats, evaluation methods and reporting conventions. A second challenge is that model outputs may be displayed without sufficient information about confidence, input quality or the action taken by the system.",
    "The research problem addressed in this thesis is how to organise two specialised learning agents within one reusable framework while preserving domain-specific processing and evaluation. The project also considers how execution events and model status can be tracked consistently. The framework is a software prototype and does not claim that NEO and acoustic risks are physically equivalent or that one model can replace domain-specific expert systems."
], None),
("1.3 Aim and Objectives", [
    "The main aim is to design and implement an adaptive multi-agent learning framework for NEO threat assessment and intelligent acoustic risk monitoring. The framework is intended to provide modular data pipelines, model execution, evaluation and a unified dashboard."
], [
    "Develop a Space Agent for NEO data acquisition and preprocessing.",
    "Prepare features and train suitable machine-learning models for the available NEO labels or target variables.",
    "Develop a Sound Agent for audio preprocessing, feature extraction and sound classification.",
    "Implement adaptive filtering or response logic supported by the available audio pipeline.",
    "Develop a shared performance tracker and adaptive model manager.",
    "Integrate agent outputs into an interactive Streamlit dashboard.",
    "Evaluate each agent using appropriate metrics and reproducible test data."
]),
("1.4 Research Questions", [
    "The work is guided by the following questions. Can a modular multi-agent architecture support two distinct monitoring pipelines without merging their domain-specific assumptions? Can common tracking interfaces make agent behaviour and performance easier to inspect? Which evaluation measures are appropriate for each agent, and what limitations arise from the available datasets and labels?"
], None),
("1.5 Scope and Delimitations", [
    "The scope covers software architecture, data ingestion, preprocessing, model development, evaluation, logging and dashboard integration. The Space Agent uses the NEO fields available in the project's downloaded or API-retrieved dataset. The Sound Agent uses the audio files or feature data actually available in the project. The precise model types, sampling configuration and target labels must be taken from the source code and experiment records.",
    "The prototype is not a certified planetary-defence system, a clinical diagnostic device or a calibrated sound-level meter unless separate validation and calibration have been performed. Any claims about real-world hazard probability, patient safety or regulatory compliance require additional domain-specific validation."
], None),
("1.6 Contributions", [
    "The principal contribution is a software architecture that organises specialised learning components under a common management layer. The Space Agent and Sound Agent can evolve independently, while shared tracking functions provide a consistent mechanism for recording outputs and system actions. The dashboard offers a consolidated interface for observing the agents.",
    "The contribution should be judged against the implemented code and measured results. In the final submission, each claimed contribution should be linked to a module, a design decision or an experiment. Features that are only planned should be described as future work rather than completed contributions."
], None),
("1.7 Thesis Organisation", [
    "Chapter 1 introduces the research problem, aims, objectives, scope and contributions. Chapter 2 reviews the technical background and related research. Chapter 3 describes the system requirements and proposed architecture. Chapter 4 explains data acquisition, preprocessing and feature engineering. Chapter 5 documents implementation details. Chapter 6 presents experimental evaluation based on actual outputs. Chapter 7 discusses findings, limitations and future directions. The appendices provide source code, sample data and execution logs."
], None),
]

add_chapter(
    "CHAPTER 1: INTRODUCTION",
    "This chapter establishes the motivation, problem definition and objectives of the proposed adaptive multi-agent monitoring framework.",
    chapter1
)


# -------------------- CHAPTER 2 --------------------

chapter2 = [
("2.1 Multi-Agent Systems", [
    "A multi-agent system consists of multiple autonomous or semi-autonomous computational entities that interact within an environment. An agent typically receives observations, maintains an internal state, performs reasoning or computation and produces actions or outputs. Agents may cooperate through message exchange, shared services or a common environment.",
    "A modular agent architecture is useful when subtasks have different data sources or algorithms. In this project, the Space Agent and Sound Agent are separated because orbital-object observations and audio waveforms require different preprocessing, features and evaluation criteria. The shared manager is a coordination component rather than a universal model that combines the two domains."
], ["Modularity reduces coupling between domain-specific code.",
    "A common interface can simplify logging and dashboard integration.",
    "Agent failures should be isolated and reported rather than silently hidden."]),
("2.2 Machine Learning for Risk-Related Assessment", [
    "Machine learning identifies statistical relationships between input features and target labels. Supervised learning requires labelled examples, while unsupervised learning seeks structure without target labels. The choice of method depends on the target variable, sample size, feature quality and intended use.",
    "A risk-related classifier may estimate membership in a defined category, but its prediction is only meaningful relative to the dataset's labelling process. Class imbalance, missing values, data leakage and distribution shift can make headline accuracy misleading. Evaluation should therefore include a confusion matrix and class-sensitive metrics where appropriate."
], None),
("2.3 Near-Earth Objects", [
    "NEO observations may include object name, absolute magnitude, estimated diameter, relative velocity, miss distance and a potential-hazard flag. The exact fields depend on the data source and API response. Absolute magnitude is related to an object's intrinsic brightness, but diameter estimation also depends on assumptions about reflectivity. Relative velocity and miss distance describe encounter geometry and should be interpreted with their units and reference frame.",
    "A dataset field such as is_potentially_hazardous is a source-defined classification, not a complete impact-probability label. A model trained to reproduce that field predicts the source classification under the training distribution. It does not independently calculate orbital impact probability."
], None),
("2.4 Audio Signal Processing", [
    "A digital audio signal is a sequence of samples acquired at a selected sampling frequency. Preprocessing may include resampling, channel conversion, amplitude normalisation, segmentation and noise handling. The Nyquist criterion requires the sampling frequency to exceed twice the highest frequency represented without aliasing.",
    "Time-domain features can include root-mean-square amplitude, zero-crossing rate and signal energy. Frequency-domain features can include spectral centroid, bandwidth, roll-off and Mel-frequency cepstral coefficients. Feature selection should match the classification task and be computed consistently during training and inference.",
    "Filtering changes the frequency content of a signal. A low-pass filter attenuates frequencies above its cutoff, while a high-pass filter attenuates frequencies below its cutoff. A band-pass filter retains a selected frequency interval. Filter design must consider phase response, order, cutoff frequency and stability."
], None),
("2.5 Adaptive Learning and Model Management", [
    "An adaptive system changes its model, thresholds or processing strategy in response to new observations or measured performance. Adaptation may be periodic, event-driven or based on drift detection. A safe implementation should retain a known baseline model, record the reason for each update and allow rollback if the new model performs poorly.",
    "The shared adaptive manager in this project is intended to coordinate model status and related decisions. The exact adaptation policy must be documented from the implemented source code. If the current implementation only selects a mode or records performance, it should not be described as online model retraining."
], None),
("2.6 Evaluation Metrics", [
    "For classification, accuracy is the proportion of correct predictions. Precision measures the proportion of predicted positives that are correct, while recall measures the proportion of actual positives that are detected. The F1-score is the harmonic mean of precision and recall. These metrics should be reported with the class definitions and test-set composition.",
    "For regression, common measures include mean absolute error, mean squared error and the coefficient of determination. For real-time systems, execution time and latency should be measured under a stated hardware and workload configuration. Audio-system evaluation may additionally require signal-to-noise ratio, spectral measures or listening tests, depending on the objective."
], None),
("2.7 Research Gap and Design Motivation", [
    "A practical gap in many small research prototypes is the lack of a reusable integration layer across independently developed processing modules. A project may have separate scripts for data collection, model training and inference, yet lack standardised logs and a unified status view. This thesis addresses that software-engineering gap through a shared manager and dashboard.",
    "The novelty claim should remain proportionate. Combining two application domains in one software framework is an architectural integration contribution; it is not automatically a new learning algorithm. A defensible comparison should identify prior systems, their actual capabilities and the specific difference demonstrated by this implementation."
], None),
("2.8 Chapter Summary", [
    "This chapter introduced the concepts needed to understand the framework: agents, machine learning, NEO attributes, audio processing, adaptation and evaluation. These concepts inform the requirements and design decisions presented in the next chapter."
], None),
]
add_chapter(
    "CHAPTER 2: LITERATURE REVIEW AND TECHNICAL BACKGROUND",
    "This chapter reviews the concepts underpinning the two agents and the shared adaptive architecture. Verified bibliographic sources should be added to the reference list before submission.",
    chapter2
)


# -------------------- CHAPTER 3 --------------------

chapter3 = [
("3.1 System Overview", [
    "The proposed system consists of two domain-specific agents and a shared management layer. The Space Agent receives NEO records and performs data preparation, prediction and evaluation. The Sound Agent receives audio data and performs signal preprocessing, feature extraction, classification and any implemented filtering. The adaptive manager collects status and performance information, while the dashboard presents selected outputs.",
    "The system is designed as a modular pipeline. Each module has a defined input and output so that data collection can be tested independently from model training and dashboard rendering. This separation also supports replacement of a model without rewriting unrelated data-ingestion code."
], None),
("3.2 Functional Requirements", [
    "Functional requirements describe services the system must provide. The implemented system should be checked against each requirement during testing."
], [
    "FR-01: Acquire or load NEO observations from the configured data source.",
    "FR-02: Validate and preprocess the NEO records.",
    "FR-03: Train and evaluate the Space Agent model using defined data splits.",
    "FR-04: Load or process audio input for the Sound Agent.",
    "FR-05: Extract the audio features required by the selected classifier.",
    "FR-06: Produce sound-classification outputs and any implemented filter response.",
    "FR-07: Record agent outputs and system actions in a shared log.",
    "FR-08: Display available agent status and results in the dashboard."
]),
("3.3 Non-Functional Requirements", [
    "The software should be maintainable, reproducible and understandable. Modules should expose clear interfaces, errors should be reported, and configuration values should not be scattered throughout the code. Data files and trained models should be stored with traceable names and documented versions."
], [
    "Reliability: handle missing files, invalid records and unavailable services.",
    "Maintainability: keep domain-specific logic in separate modules.",
    "Reproducibility: record random seeds, dataset versions and model settings.",
    "Usability: provide readable dashboard labels and explanations.",
    "Performance: measure runtime on the actual execution hardware.",
    "Traceability: record timestamps, agent names, modes and actions where available."
]),
("3.4 Space Agent Architecture", [
    "The Space Agent pipeline begins with data collection. The raw records are checked for required fields and converted into a consistent tabular representation. Preprocessing handles missing values, duplicate records, data types and feature selection. Model training then uses a defined target and a reproducible split between training and test data.",
    "The inference stage applies the same preprocessing transformations used during training. The evaluation module compares predictions with held-out labels and reports suitable metrics. The model should be saved together with preprocessing metadata so that later predictions use the same feature order and transformations."
], None),
("3.5 Sound Agent Architecture", [
    "The Sound Agent begins with audio input. The preprocessing module converts the input into the format expected by the feature-extraction and classification stages. Depending on the actual code, this may include segmentation, resampling, amplitude normalisation and filtering.",
    "The classification module produces a class prediction or score. The adaptive-filtering module applies the filtering or response logic implemented by the project. The evaluation module measures classification performance and, where relevant, signal-processing behaviour. The final report must state whether the input is a recorded file, microphone stream or simulated signal."
], None),
("3.6 Shared Adaptive Manager", [
    "The shared manager provides a common place to record agent status, active modes, prediction summaries and system actions. A performance tracker can store measurements over time and provide data for later analysis. The manager should avoid assuming that Space Agent and Sound Agent metrics are directly comparable; each agent retains domain-specific metrics.",
    "If the manager selects models or modes based on performance, the selection rule must be stated explicitly. A possible policy is to compare a candidate model against a baseline on a validation set and activate the candidate only when a defined acceptance criterion is met. This is a design pattern, not a claim that the project implements that exact policy."
], None),
("3.7 Data Flow and Interaction", [
    "At runtime, each agent receives its own input and processes it independently. The agent sends a structured result to the shared manager. The manager records the event and makes the available information accessible to the dashboard. Errors should be represented as explicit status events so that an unavailable agent is not mistaken for a successful run.",
    "A structured event may contain a timestamp, agent identifier, active mode, prediction, confidence or score, execution duration and action. The exact schema must match the project's CSV or in-memory implementation."
], None),
("3.8 Security, Privacy and Ethical Considerations", [
    "The project should use public or appropriately authorised datasets. API keys must be stored outside source code and excluded from the thesis appendix. Audio recordings may contain personal or sensitive information; collection and storage should follow consent and institutional requirements. The dashboard should avoid exposing credentials or unnecessary personal data.",
    "Automated outputs should be presented as decision support. A NEO risk label is not a substitute for professional orbital analysis, and an acoustic class is not a medical diagnosis. Users should be informed about uncertainty and known limitations."
], None),
("3.9 Chapter Summary", [
    "This chapter defined the architecture and requirements of the system. The next chapter explains the data and preprocessing steps required to implement the two pipelines."
], None),
]
add_chapter(
    "CHAPTER 3: SYSTEM ANALYSIS AND PROPOSED METHODOLOGY",
    "The proposed architecture separates NEO and audio processing while providing shared logging and model-management services.",
    chapter3
)


# -------------------- CHAPTER 4 --------------------

chapter4 = [
("4.1 Data Acquisition Strategy", [
    "The quality of a machine-learning system depends strongly on the quality and provenance of its input data. Each dataset should be accompanied by its source, retrieval date, licence or usage conditions, field definitions and any filtering applied. For remote APIs, the project should record the endpoint and relevant query parameters without publishing secret credentials.",
    "The NEO pipeline should preserve the raw downloaded file and create a separate processed dataset. The audio pipeline should preserve source audio or a documented manifest and create derived features separately. This makes it possible to repeat preprocessing and investigate unexpected results."
], None),
("4.2 NEO Dataset Description", [
    "The available NEO CSV may contain fields such as object name, absolute magnitude, estimated diameter, relative velocity and a source-defined potentially-hazardous flag. The generator inspects the CSV and includes a sample table when the expected columns are present. The final thesis should include the total number of records, date range, missing-value counts and class distribution calculated from the actual file."
], None),
("4.3 NEO Data Cleaning", [
    "Data cleaning includes checking column names, parsing numeric values, identifying missing entries, removing or resolving duplicate records and validating physical ranges. For example, negative diameter or velocity values should be investigated rather than silently accepted. Records with missing target labels should be handled according to a documented policy.",
    "The order of cleaning operations matters. Any transformation learned from data, such as imputation or scaling, should be fitted using the training partition only and then applied to validation and test partitions. This prevents information leakage from the test set."
], None),
("4.4 Feature Engineering for NEO Records", [
    "Feature engineering converts raw fields into model inputs. Numeric attributes may be scaled where required by the chosen algorithm. Categorical identifiers may need encoding, although object names should not be treated as predictive physical properties without justification. Derived features should be mathematically defined and checked for unit consistency.",
    "The target variable must be explicitly stated. If the target is the source's potentially-hazardous flag, the model learns to reproduce that label. It should not be described as estimating collision probability unless a validated probability target and suitable orbital data are used."
], None),
("4.5 Audio Data Preparation", [
    "Audio preparation begins by documenting sample rate, bit depth, channel count, duration and file format. If files have different sample rates, they may need resampling to a common rate. Audio segments should be created consistently, with a documented window length and overlap. Training and test partitions should be separated by recording or source where possible to reduce leakage between near-duplicate segments.",
    "Amplitude normalisation can improve consistency but may remove absolute loudness information. If sound pressure level is a target, the recording chain must be calibrated and the relationship between digital amplitude and physical sound pressure must be established. Uncalibrated waveform amplitude should not be reported as dB SPL."
], None),
("4.6 Audio Feature Extraction", [
    "RMS amplitude summarises signal magnitude over a frame and can be defined as the square root of the mean squared sample values. Zero-crossing rate counts sign changes and can provide a coarse indication of signal texture. Spectral centroid represents the centre of mass of the magnitude spectrum. MFCCs describe the short-term spectral envelope and are commonly used in audio classification.",
    "Feature extraction parameters must be fixed and documented. These include frame size, hop length, FFT size, window function, number of Mel filters and number of retained coefficients. The same settings must be used for training and inference."
], None),
("4.7 Train, Validation and Test Strategy", [
    "A training set is used to fit model parameters, a validation set supports model selection and a test set estimates generalisation on unseen examples. For small datasets, stratified splitting or cross-validation may be appropriate. Where data have temporal or source dependencies, random splitting may overestimate performance; group-based or time-based splitting should be considered.",
    "The final report should state the split proportions, random seed, class distribution and whether preprocessing was fitted only on training data. Any hyperparameter search should use validation data or cross-validation, not the final test set."
], None),
("4.8 Data Quality and Limitations", [
    "Public datasets may contain measurement uncertainty, missing fields, imbalanced labels and collection biases. Audio datasets may differ in microphone, room acoustics, distance and background noise. A model can learn these recording conditions instead of the intended sound categories. Data quality checks and error analysis are therefore essential.",
    "The thesis should distinguish between limitations observed in the actual data and general limitations that may affect similar systems. Any quantitative statement must be supported by the dataset inspection or experiment output."
], None),
]
add_chapter(
    "CHAPTER 4: DATA COLLECTION AND PREPROCESSING",
    "This chapter documents the acquisition and preparation of the NEO and acoustic datasets. The final experimental values should be generated from the project's real data.",
    chapter4
)


# -------------------- CHAPTER 5 --------------------

chapter5 = [
("5.1 Development Environment", [
    "The implementation uses Python as the primary programming language. The exact Python version and library versions should be recorded from the working environment. The project may use libraries for data handling, numerical computation, machine learning, audio processing and dashboard development. The final version table should be populated from the environment in which the experiments were run."
], None),
("5.2 Space Agent: Data Collection Module", [
    "The data collection module retrieves NEO observations from the configured source or loads an existing local dataset. A robust implementation should handle connection failures, HTTP errors, malformed responses, empty results and rate limits. Raw data should be saved before transformations so that the acquisition stage remains auditable.",
    "The module should avoid hard-coded secrets. If an API requires a key, it should be read from an environment variable or a local configuration file excluded from version control."
], None),
("5.3 Space Agent: Preprocessing Module", [
    "The preprocessing module converts raw observations into model-ready records. It should define the selected feature columns and target, handle missing values, encode categorical fields where required and ensure consistent data types. The fitted preprocessing object should be persisted with the trained model when appropriate.",
    "The module should provide clear errors when required columns are absent. Silent column substitution can lead to incorrect predictions and should be avoided."
], None),
("5.4 Space Agent: Model Training Module", [
    "The training module defines the estimator, training data, target variable and hyperparameters. It should set random seeds where supported and save the fitted model together with metadata. Model selection should be based on validation performance and should not use the final test set repeatedly.",
    "The final thesis must identify the actual algorithm used by the code. Do not list algorithms as implemented unless they are present in the source or experiment configuration."
], None),
("5.5 Space Agent: Evaluation Module", [
    "The evaluation module applies the saved model to held-out data and calculates metrics appropriate to the target. For classification, the report should include accuracy, precision, recall, F1-score and a confusion matrix where meaningful. For regression, it should report error metrics and explain the scale of the target.",
    "Results should include the test-set size and class distribution. If a class is absent from the test set, the report should explain how the metric was handled."
], None),
("5.6 Sound Agent: Audio Preprocessing Module", [
    "The audio preprocessing module reads audio data and transforms it into a consistent representation. Depending on the implementation, this may include mono conversion, resampling, segmentation, normalisation, filtering and feature extraction. Each transformation should be parameterised and repeatable.",
    "The module should validate empty files, unsupported formats, invalid sample rates and unexpected channel counts. Processing failures should be recorded with enough context to identify the input file and stage."
], None),
("5.7 Sound Agent: Classification Module", [
    "The classification module maps extracted features to a sound class or risk category. It should apply exactly the same feature ordering and scaling used during training. If the model returns probabilities, the thesis should explain their calibration status; an uncalibrated classifier score is not necessarily a reliable probability.",
    "The system should define how low-confidence predictions are handled. A reject or uncertain class may be safer than forcing every input into a known category."
], None),
("5.8 Sound Agent: Adaptive Filtering Module", [
    "The adaptive filtering module implements the signal modification or response logic present in the project. The thesis should state the filter family, cutoff frequencies, order, update rule and whether filtering is causal or offline. If the module changes parameters based on measured conditions, the adaptation rule should be expressed mathematically or as pseudocode.",
    "Filtering does not automatically reduce perceived loudness or guarantee hearing protection. The effect depends on the input, output device, acoustic environment and calibration. Claims about safety or attenuation require measured evidence."
], None),
("5.9 Shared Performance Tracker", [
    "The performance tracker records selected events and measurements from both agents. A useful log schema may include event time, agent, mode, prediction, confidence, action and execution duration. Missing fields should be represented explicitly rather than silently replaced with misleading values.",
    "The tracker can support time-series analysis of system activity. It should preserve the original event values and use a consistent timestamp format. If logs are written to CSV, concurrent writes and file corruption should be considered."
], None),
("5.10 Shared Adaptive Model Manager", [
    "The model manager provides a common interface for model status and selection. The exact implementation may load models, select active modes, compare performance or coordinate updates. The thesis must describe only the functions that are implemented in the actual source code.",
    "A robust manager should validate model files, record model versions and provide a fallback when a candidate model cannot be loaded. It should not activate an unvalidated model solely because it is newer."
], None),
("5.11 Streamlit Dashboard", [
    "The dashboard provides a user-facing view of system outputs. Typical elements include agent status, latest predictions, confidence or score, performance summaries and recent logs. The dashboard should label units and clearly distinguish missing data from a zero value.",
    "Interactive controls should validate user input and should not expose internal file paths or credentials. Expensive operations should be separated from routine page rendering where possible."
], None),
("5.12 Error Handling and Reproducibility", [
    "The implementation should log exceptions with the module and operation that failed. Reproducibility requires recording dataset versions, preprocessing settings, model hyperparameters, random seeds and software versions. A requirements.txt file or environment specification should accompany the project.",
    "The source-code appendix is generated from the files found in the project directory. Missing modules are reported explicitly. The generator does not create fake source files to make the appendix appear complete."
], None),
]
add_chapter(
    "CHAPTER 5: SYSTEM IMPLEMENTATION",
    "This chapter describes the software modules and their responsibilities. Exact implementation details should be cross-checked against the supplied source files.",
    chapter5
)


# -------------------- CHAPTER 6 --------------------

chapter6 = [
("6.1 Experimental Setup", [
    "Experiments should be conducted using a documented hardware and software environment. The processor, memory, operating system, Python version and relevant package versions should be recorded. For timing measurements, report whether the system was idle or under other workloads and state the number of repeated runs.",
    "The NEO and Sound Agents should be evaluated separately because they solve different tasks. Their metrics should not be combined into one accuracy score. The shared manager can be evaluated for event capture, integration success and overhead."
], None),
("6.2 Space Agent Results", [
    "The Space Agent evaluation should report the number of samples in the training and test sets, target class distribution and the metrics produced by the evaluation module. A confusion matrix helps identify false positives and false negatives. In a risk-screening context, the cost of missed positive cases may differ from the cost of false alarms.",
    "Insert the actual evaluation output below. Do not substitute example or expected values for measured results."
], None),
("6.3 Sound Agent Results", [
    "The Sound Agent evaluation should report the number of audio recordings or segments, class distribution, split strategy and classification metrics. If the project evaluates filtering, provide the exact measurement method and before/after values. Listening-based judgements should be described as subjective unless a formal listening protocol was used.",
    "Insert the actual evaluation output below. If no calibrated acoustic measurement was performed, do not report physical sound pressure level or hearing-safety claims."
], None),
("6.4 Shared Manager and Integration Results", [
    "Integration testing should verify that each agent can run independently, submit a result to the shared manager and make its status visible in the dashboard. Tests should cover normal operation, missing input, invalid data, model-loading failure and unavailable external services.",
    "The execution log can be inspected to confirm whether the expected fields were recorded. The final report should quantify successful and failed test cases using the actual test records."
], None),
("6.5 Performance and Runtime Analysis", [
    "Runtime measurements should identify the operation being timed, input size, hardware and number of repetitions. Report mean and standard deviation or median and interquartile range where appropriate. A single timing measurement is not sufficient to establish stable real-time performance.",
    "Memory use and model size may also be relevant for deployment. If the system is intended for edge hardware, benchmark on that hardware rather than extrapolating from a desktop computer."
], None),
("6.6 Error Analysis", [
    "Error analysis examines examples that the model classified incorrectly or processed unsuccessfully. For the Space Agent, inspect false positives and false negatives against the source labels and relevant object attributes. For the Sound Agent, listen to or inspect misclassified segments and consider background noise, overlapping events and recording conditions.",
    "Errors should be categorised systematically. Possible categories include ambiguous labels, low signal quality, missing features, distribution shift and software defects. The final thesis should include representative cases only when data-use permissions allow."
], None),
("6.7 Results Interpretation", [
    "Performance metrics describe behaviour on a particular dataset and test protocol. They do not automatically establish generalisation to other sensors, observation periods or environments. A strong result should be interpreted alongside dataset size, class balance, confidence intervals and the limitations of the evaluation design.",
    "The shared architecture should be assessed on integration and maintainability evidence in addition to model metrics. The project should explain what the shared manager adds beyond running two independent scripts."
], None),
("6.8 Chapter Summary", [
    "This chapter defines the evidence required to evaluate the proposed system. Actual values should be inserted from the project's evaluation files and reproducible test runs before academic submission."
], None),
]
add_chapter(
    "CHAPTER 6: EXPERIMENTAL RESULTS AND PERFORMANCE EVALUATION",
    "This chapter is structured to report reproducible results. The generator inserts available CSV records in Appendix B but intentionally leaves unsupported numerical claims unfilled.",
    chapter6
)

add_heading("6.9 Experimental Results Entry Sheet", 2)
add_table(
    ["Experiment", "Metric", "Measured value", "Evidence file / notes"],
    [
        ("Space Agent", "Accuracy / F1 / precision / recall", "TO BE INSERTED", "Use actual evaluation output"),
        ("Sound Agent", "Accuracy / F1 / precision / recall", "TO BE INSERTED", "Use actual evaluation output"),
        ("Filtering", "Defined signal metric", "TO BE INSERTED", "State measurement method"),
        ("Integration", "Successful test cases", "TO BE INSERTED", "Attach test log"),
        ("Runtime", "Mean processing time", "TO BE INSERTED", "State hardware and repetitions"),
    ],
)


# -------------------- CHAPTER 7 --------------------

chapter7 = [
("7.1 Summary of the Work", [
    "This thesis presented a modular adaptive multi-agent framework for two monitoring domains: NEO threat-related assessment and acoustic risk monitoring. The architecture contains a Space Agent, a Sound Agent, a shared adaptive manager, a performance tracker and an interactive dashboard. The agents preserve domain-specific processing while the shared layer provides common status and logging capabilities."
], None),
("7.2 Achievement of Objectives", [
    "The final version of this section should map each objective from Chapter 1 to evidence in the implementation and evaluation chapters. An objective should be marked completed only when the corresponding functionality exists and has been tested. Partially implemented objectives should be described honestly."
], [
    "Objective 1: cite the Space Agent data-collection module and its test.",
    "Objective 2: cite preprocessing, training and evaluation outputs.",
    "Objective 3: cite the Sound Agent modules and classification results.",
    "Objective 4: cite the filtering implementation and measured evaluation.",
    "Objective 5: cite manager and tracker logs.",
    "Objective 6: cite dashboard screenshots and interaction tests.",
]),
("7.3 Limitations", [
    "The reliability of both agents depends on the quality and representativeness of the available datasets. NEO source labels may not represent a complete physical impact-risk calculation. Audio classification can be affected by microphone response, background noise and recording conditions. If the acoustic chain is not calibrated, waveform values cannot be treated as physical sound pressure levels.",
    "The framework's adaptive behaviour is limited to the policies actually implemented. A shared manager and performance log do not by themselves demonstrate continual learning, autonomous coordination or improved prediction accuracy. These claims require explicit algorithms and comparative experiments."
], None),
("7.4 Future Work", [
    "Future work may include richer orbital features and time-aware NEO modelling, uncertainty estimation, external validation and carefully defined risk-calibration methods. The Sound Agent may be extended with more diverse labelled recordings, robust noise augmentation, edge deployment and calibrated acoustic measurements.",
    "The shared manager could be extended with formal agent communication, drift detection, model versioning, safe rollback and policy-based orchestration. A deployment study could measure resource use, latency and reliability under realistic workloads."
], None),
("7.5 Conclusion", [
    "The project provides a software framework for organising two specialised intelligent monitoring pipelines under a common management layer. Its value lies in modularity, integration and the ability to inspect agent outputs through shared tracking and a dashboard. The strength of the final conclusions depends on the quality of the implemented modules and the reproducibility of the reported experiments. Further validation is required before the prototype can be used for operational NEO risk decisions, calibrated acoustic safety monitoring or other high-stakes applications."
], None),
]
add_chapter(
    "CHAPTER 7: DISCUSSION, LIMITATIONS AND CONCLUSION",
    "This chapter summarises the work, reviews objective completion and identifies limitations and future research directions.",
    chapter7
)


# -------------------- REFERENCES --------------------

add_page_break()
add_heading("REFERENCES", 1)
references = [
    "[1] NASA, “Near Earth Object Web Service (NeoWs),” NASA Open APIs. Available: https://api.nasa.gov/ (Accessed: insert actual access date).",
    "[2] NASA/JPL Center for Near Earth Object Studies, “CNEOS,” Jet Propulsion Laboratory. Available: https://cneos.jpl.nasa.gov/ (Accessed: insert actual access date).",
    "[3] S. Russell and P. Norvig, Artificial Intelligence: A Modern Approach, 4th ed. Pearson, 2021.",
    "[4] C. M. Bishop, Pattern Recognition and Machine Learning. Springer, 2006.",
    "[5] I. Goodfellow, Y. Bengio, and A. Courville, Deep Learning. MIT Press, 2016.",
    "[6] S. Theodoridis, Machine Learning: A Bayesian and Optimization Perspective, 2nd ed. Academic Press, 2020.",
    "[7] J. G. Proakis and D. G. Manolakis, Digital Signal Processing: Principles, Algorithms, and Applications, 4th ed. Pearson, 2007.",
    "[8] L. R. Rabiner and R. W. Schafer, Theory and Applications of Digital Speech Processing. Pearson, 2011.",
    "[9] D. P. Kingma and J. Ba, “Adam: A Method for Stochastic Optimization,” arXiv:1412.6980, 2014.",
    "[10] F. Pedregosa et al., “Scikit-learn: Machine Learning in Python,” Journal of Machine Learning Research, vol. 12, pp. 2825–2830, 2011.",
    "[11] W. McKinney, “Data Structures for Statistical Computing in Python,” in Proceedings of the 9th Python in Science Conference, pp. 56–61, 2010.",
    "[12] Streamlit, “Streamlit Documentation.” Available: https://docs.streamlit.io/ (Accessed: insert actual access date).",
    "[13] Python Software Foundation, “Python Documentation.” Available: https://docs.python.org/3/ (Accessed: insert actual access date).",
    "[14] NumPy Developers, “NumPy Documentation.” Available: https://numpy.org/doc/ (Accessed: insert actual access date).",
    "[15] pandas Development Team, “pandas Documentation.” Available: https://pandas.pydata.org/docs/ (Accessed: insert actual access date).",
]
for ref in references:
    p = doc.add_paragraph(ref)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.first_line_indent = Inches(-0.25)

add_body(
    "Important: verify every bibliographic entry, edition, publication detail and access date against the original source. Add the specific papers and documentation actually used in the implementation. Do not cite a source merely because it appears in this starter list."
)


# -------------------- APPENDIX A: SOURCE CODE --------------------

add_page_break()
add_heading("APPENDIX A: COMPLETE SOURCE CODE", 1)
add_body(
    "This appendix includes source files found at the configured project paths. "
    "The code is included as-is so that the thesis remains traceable to the implementation."
)

for section_title, file_path in SOURCE_FILES:
    add_heading(section_title, 2)
    path = ROOT / file_path
    if path.is_file():
        try:
            source = path.read_text(encoding="utf-8")
            if source.strip():
                add_code_block(source)
            else:
                add_placeholder("EMPTY SOURCE FILE", file_path)
        except UnicodeDecodeError:
            add_placeholder("UNREADABLE SOURCE FILE", file_path)
    else:
        add_placeholder("SOURCE FILE NOT FOUND", file_path)
        add_body("Place the actual module at this path and rerun the generator.")
    add_page_break()


# -------------------- APPENDIX B: DATA AND LOGS --------------------

add_heading("APPENDIX B: SAMPLE DATASETS AND EXECUTION LOGS", 1)

add_heading("B.1 Sample NASA Near-Earth Object Records", 2)
add_body(
    "The following table shows up to 20 rows from the local NEO dataset. "
    "Column names are checked before the table is generated."
)
if NEO_CSV.is_file():
    try:
        df = pd.read_csv(NEO_CSV).head(20)
        preferred = [
            "name", "absolute_magnitude_h", "diameter_max_km",
            "relative_velocity_km_s", "is_potentially_hazardous"
        ]
        selected = [c for c in preferred if c in df.columns]
        if selected:
            rows = []
            for _, record in df[selected].iterrows():
                rows.append([
                    "N/A" if pd.isna(v) else
                    (round(float(v), 4) if isinstance(v, (float,)) else str(v))
                    for v in record.tolist()
                ])
            add_table(selected, rows)
        else:
            add_placeholder("DATASET SCHEMA CHECK REQUIRED", "Expected NEO columns were not found.")
            add_body("Available columns: " + ", ".join(map(str, df.columns)))
    except Exception as exc:
        add_placeholder("DATASET READ ERROR", str(exc))
else:
    add_placeholder("NEO DATASET NOT FOUND", str(NEO_CSV))

add_heading("B.2 Adaptive Manager Execution Logs", 2)
add_body(
    "The following table shows up to 35 rows from the execution log, "
    "when the configured log file is available."
)
if LOG_CSV.is_file():
    try:
        df = pd.read_csv(LOG_CSV).head(35)
        preferred = ["Agent", "Active_Mode", "Prediction", "Confidence", "System_Action"]
        selected = [c for c in preferred if c in df.columns]
        if selected:
            rows = []
            for _, record in df[selected].iterrows():
                rows.append(["N/A" if pd.isna(v) else str(v) for v in record.tolist()])
            add_table(selected, rows)
        else:
            add_placeholder("LOG SCHEMA CHECK REQUIRED", "Expected log columns were not found.")
            add_body("Available columns: " + ", ".join(map(str, df.columns)))
    except Exception as exc:
        add_placeholder("LOG FILE READ ERROR", str(exc))
else:
    add_placeholder("EXECUTION LOG NOT FOUND", str(LOG_CSV))


# -------------------- APPENDIX C: TEST PLAN --------------------

add_page_break()
add_heading("APPENDIX C: SYSTEM TEST PLAN", 1)
add_body(
    "The following test cases provide a minimum verification checklist. "
    "Record the actual result, date, environment and evidence for each test."
)
test_rows = [
    ("TC-01", "Load NEO dataset", "Valid CSV is loaded and row count is recorded", "Not executed"),
    ("TC-02", "Missing NEO column", "Clear validation error is produced", "Not executed"),
    ("TC-03", "NEO preprocessing", "Output contains expected features and target", "Not executed"),
    ("TC-04", "Train Space Agent", "Model is saved and metadata is recorded", "Not executed"),
    ("TC-05", "Evaluate Space Agent", "Metrics and confusion matrix are generated", "Not executed"),
    ("TC-06", "Load audio sample", "Audio metadata and waveform are read", "Not executed"),
    ("TC-07", "Audio preprocessing", "Expected sample rate and feature shape are produced", "Not executed"),
    ("TC-08", "Sound classification", "Prediction is produced for a valid sample", "Not executed"),
    ("TC-09", "Adaptive filtering", "Filter output is generated and parameters are logged", "Not executed"),
    ("TC-10", "Performance tracker", "Agent event is stored with required fields", "Not executed"),
    ("TC-11", "Model manager", "Model status and failure path are handled", "Not executed"),
    ("TC-12", "Dashboard", "Dashboard loads and displays available data", "Not executed"),
]
add_table(["Test ID", "Test", "Expected outcome", "Actual status"], test_rows)
add_placeholder("TEST EXECUTION REQUIRED", "Replace 'Not executed' with actual pass/fail results and attach evidence.")


# -------------------- APPENDIX D: REPRODUCIBILITY --------------------

add_page_break()
add_heading("APPENDIX D: REPRODUCIBILITY CHECKLIST", 1)
for item in [
    "Record the exact Python version and operating system.",
    "Export installed package versions to requirements.txt.",
    "Record dataset source, retrieval date and dataset checksum.",
    "Record preprocessing configuration and feature order.",
    "Record random seeds and train/validation/test split strategy.",
    "Record model type, hyperparameters and saved model version.",
    "Keep test data separate from model selection.",
    "Record hardware and repeated runtime measurements.",
    "Retain raw data, processed data, logs and experiment outputs.",
    "Remove API keys, passwords and private recordings from the thesis appendix.",
    "Update the table of contents and page fields in Microsoft Word.",
    "Verify every citation and reference against the original publication.",
]:
    add_bullet(item)


# -------------------- SAVE DOCUMENT --------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
doc.save(OUTPUT_FILE)

print("\nThesis document generated successfully:")
print(OUTPUT_FILE.resolve())
print("\nIMPORTANT:")
print("- Open the DOCX in Microsoft Word.")
print("- Update the Table of Contents and page fields.")
print("- Replace all TO BE INSERTED / NOT EXECUTED placeholders.")
print("- Verify references and actual experiment results.")
print("- Page count depends on real source-code length, figures, tables and Word layout.")
