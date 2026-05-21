from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT

OUTPUT = r"C:\Users\Lenovo\Desktop\MP_Workflow_Design.pdf"

# ── Palette ──────────────────────────────────────────────────────────────────
NAVY    = colors.HexColor("#1B2A4A")
TEAL    = colors.HexColor("#0D7377")
MUTED   = colors.HexColor("#4A6080")
LIGHT   = colors.HexColor("#F4F7FA")
LIGHTER = colors.HexColor("#FAFBFC")
BORDER  = colors.HexColor("#D0D9E8")
CODE_BG = colors.HexColor("#EEF1F5")
WHITE   = colors.white
GREY    = colors.HexColor("#6B7280")
ACCENT  = colors.HexColor("#E8F4F4")

W = A4[0] - 5*cm   # usable width

# ── Style factory ─────────────────────────────────────────────────────────────
def S(name, **kw):
    base = dict(fontName="Helvetica", fontSize=10, leading=15,
                textColor=colors.black, spaceAfter=0, spaceBefore=0)
    base.update(kw)
    return ParagraphStyle(name, **base)

STYLES = {
    "title"    : S("title",    fontName="Helvetica-Bold",   fontSize=24, textColor=NAVY,  leading=30),
    "subtitle" : S("subtitle", fontName="Helvetica",         fontSize=12, textColor=TEAL,  leading=18),
    "meta"     : S("meta",     fontName="Helvetica",         fontSize=8.5,textColor=GREY,  leading=13),
    "h1"       : S("h1",       fontName="Helvetica-Bold",   fontSize=14, textColor=NAVY,  leading=20, spaceBefore=18, spaceAfter=4),
    "h2"       : S("h2",       fontName="Helvetica-Bold",   fontSize=10.5,textColor=TEAL, leading=15, spaceBefore=10, spaceAfter=3),
    "body"     : S("body",     fontName="Helvetica",         fontSize=10, textColor=colors.black, leading=15, spaceAfter=5),
    "bullet"   : S("bullet",   fontName="Helvetica",         fontSize=10, textColor=colors.black, leading=14, leftIndent=14, spaceAfter=3),
    "subbullet": S("sub",      fontName="Helvetica",         fontSize=9.5,textColor=GREY,  leading=13, leftIndent=28, spaceAfter=2),
    "code"     : S("code",     fontName="Courier",           fontSize=8,  textColor=NAVY,  leading=12, leftIndent=10, spaceAfter=1),
    "callout"  : S("callout",  fontName="Helvetica-Oblique", fontSize=10, textColor=NAVY,  leading=15, leftIndent=10, rightIndent=10, spaceAfter=6),
    "footer"   : S("footer",   fontName="Helvetica",         fontSize=8,  textColor=GREY,  alignment=TA_CENTER),
    "th"       : S("th",       fontName="Helvetica-Bold",   fontSize=9,  textColor=WHITE, leading=13),
    "th_dark"  : S("th_dark",  fontName="Helvetica-Bold",   fontSize=9,  textColor=WHITE, leading=13),
    "td"       : S("td",       fontName="Helvetica",         fontSize=9,  textColor=colors.black, leading=13),
    "td_bold"  : S("td_bold",  fontName="Helvetica-Bold",   fontSize=9,  textColor=NAVY,  leading=13),
    "td_muted" : S("td_muted", fontName="Helvetica",         fontSize=9,  textColor=GREY,  leading=13),
    "td_teal"  : S("td_teal",  fontName="Helvetica-Bold",   fontSize=9,  textColor=TEAL,  leading=13),
    "tag"      : S("tag",      fontName="Helvetica-Bold",   fontSize=8,  textColor=TEAL,  leading=11),
}

def p(text, style="body"): return Paragraph(text, STYLES[style])
def sp(h=6):               return Spacer(1, h)
def hr(color=BORDER, t=0.5): return HRFlowable(width="100%", thickness=t, color=color, spaceAfter=4, spaceBefore=4)

def h1(story, text):
    story.append(sp(14))
    story.append(p(text, "h1"))
    story.append(HRFlowable(width="100%", thickness=1, color=TEAL, spaceAfter=6))

def h2(story, text):
    story.append(p(text, "h2"))

def body(story, text):
    story.append(p(text, "body"))

def bullets(story, items, level=1):
    style = "bullet" if level == 1 else "subbullet"
    sym   = "•" if level == 1 else "–"
    for item in items:
        story.append(p(f"{sym}  {item}", style))

def callout(story, text):
    data = [[p(text, "callout")]]
    t = Table(data, colWidths=[W])
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), ACCENT),
        ("LEFTPADDING",  (0,0),(-1,-1), 12),
        ("RIGHTPADDING", (0,0),(-1,-1), 12),
        ("TOPPADDING",   (0,0),(-1,-1), 8),
        ("BOTTOMPADDING",(0,0),(-1,-1), 8),
        ("LINEAFTER",    (0,0),(0,-1),  2, TEAL),
    ]))
    story.append(t)
    story.append(sp(6))

def code_box(story, lines):
    data = [[p(line, "code")] for line in lines]
    t = Table(data, colWidths=[W])
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), CODE_BG),
        ("LEFTPADDING",  (0,0),(-1,-1), 12),
        ("RIGHTPADDING", (0,0),(-1,-1), 12),
        ("TOPPADDING",   (0,0),(-1,-1), 2),
        ("BOTTOMPADDING",(0,0),(-1,-1), 2),
    ]))
    story.append(sp(4))
    story.append(t)
    story.append(sp(6))

# depth: 0=root  1=top-level folder  2=sub-folder
_DEPTH_BG   = [NAVY, colors.HexColor("#0D5E61"), LIGHT]
_DEPTH_FG   = [WHITE, WHITE, NAVY]
_DEPTH_FONT = ["Helvetica-Bold", "Helvetica-Bold", "Helvetica"]
_DEPTH_PAD  = [10, 22, 36]
_DEPTH_SIZE = [9.5, 9, 9]

def struct_table(story, rows):
    """rows: list of (depth, folder_name, description)"""
    data = []
    styles = []
    for i, (depth, name, desc) in enumerate(rows):
        lpad = _DEPTH_PAD[depth]
        name_style = S(f"sn{i}",
            fontName=_DEPTH_FONT[depth], fontSize=_DEPTH_SIZE[depth],
            textColor=_DEPTH_FG[depth], leading=13)
        desc_style = S(f"sd{i}",
            fontName="Helvetica", fontSize=8.5,
            textColor=WHITE if depth < 2 else GREY, leading=13)
        data.append([Paragraph(name, name_style), Paragraph(desc, desc_style)])
        styles += [
            ("BACKGROUND",   (0,i),(1,i),  _DEPTH_BG[depth]),
            ("LEFTPADDING",  (0,i),(0,i),  lpad),
            ("LEFTPADDING",  (1,i),(1,i),  8),
            ("RIGHTPADDING", (0,i),(1,i),  10),
            ("TOPPADDING",   (0,i),(1,i),  6 if depth == 0 else 5),
            ("BOTTOMPADDING",(0,i),(1,i),  6 if depth == 0 else 5),
            ("VALIGN",       (0,i),(1,i),  "MIDDLE"),
        ]
        if i > 0:
            styles.append(("LINEABOVE", (0,i),(1,i), 0.3,
                colors.HexColor("#FFFFFF") if depth < 2 else BORDER))

    t = Table(data, colWidths=[5.5*cm, W - 5.5*cm])
    t.setStyle(TableStyle(styles))
    story.append(t)
    story.append(sp(10))

# ── Generic clean table ───────────────────────────────────────────────────────
def clean_table(story, headers, rows, col_widths, row_colors=None):
    row_colors = row_colors or [WHITE, LIGHT]
    header_row = [p(h, "th") for h in headers]
    body_rows  = []
    for i, row in enumerate(rows):
        body_rows.append([
            p(cell[0], cell[1]) if isinstance(cell, tuple) else p(cell, "td")
            for cell in row
        ])
    data = [header_row] + body_rows
    t = Table(data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0),  NAVY),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), row_colors),
        ("LINEBELOW",     (0,0), (-1,-1), 0.3, BORDER),
        ("TOPPADDING",    (0,0), (-1,-1), 7),
        ("BOTTOMPADDING", (0,0), (-1,-1), 7),
        ("LEFTPADDING",   (0,0), (-1,-1), 10),
        ("RIGHTPADDING",  (0,0), (-1,-1), 10),
        ("VALIGN",        (0,0), (-1,-1), "TOP"),
    ]))
    story.append(t)
    story.append(sp(10))

# ── Build ─────────────────────────────────────────────────────────────────────
def build():
    doc = SimpleDocTemplate(
        OUTPUT, pagesize=A4,
        leftMargin=2.5*cm, rightMargin=2.5*cm,
        topMargin=2.2*cm,  bottomMargin=2.2*cm,
        title="MP_Workflow Design Research",
    )
    story = []

    # ── Cover ────────────────────────────────────────────────────────────────
    story += [
        sp(8),
        p("MP_Workflow", "title"),
        sp(4),
        p("AI-Augmented Workflow for Decision Support Application Development", "subtitle"),
        sp(4),
        p("Design Research  ·  2026-05-21  ·  Confidential", "meta"),
        sp(10),
        HRFlowable(width="100%", thickness=2, color=TEAL),
        sp(6),
    ]

    # ── 1. Vision ─────────────────────────────────────────────────────────────
    h1(story, "1.  Vision")
    body(story,
        "MP_Workflow is a <b>workflow</b>, not a platform. The goal is to get useful, "
        "running decision support applications into the hands of domain experts and OR "
        "practitioners as fast as possible — with a simple technical scaffold underneath "
        "that grows only as needed.")
    story.append(sp(4))
    callout(story,
        "Principle — AI chat drives a model to ~80% completion through natural language. "
        "Human expertise (domain knowledge + OR skill) closes the remaining 20%. "
        "The workflow supports both roles working together on the same application.")

    # ── 2. Domain ─────────────────────────────────────────────────────────────
    h1(story, "2.  Domain")
    body(story, "Management decision-making across:")
    bullets(story, [
        "Supply chain planning and optimisation",
        "Operations management",
        "Production planning and scheduling",
        "OR applications — LP, MIP, Constraint Programming, Simulation, <b>Heuristics</b> "
        "(greedy, metaheuristics, genetic algorithms, simulated annealing)",
    ])

    # ── 3. User Roles ──────────────────────────────────────────────────────────
    h1(story, "3.  User Roles")
    body(story,
        "Two distinct roles collaborate on the same workflow. Neither is optional — "
        "the workflow is designed so each role contributes where they have expertise.")
    story.append(sp(6))

    clean_table(story,
        ["Role", "Who", "Strength", "Limitation"],
        [
            [("Domain Expert",  "td_bold"),
             ("Manager, planner, operations specialist", "td"),
             ("Understands the business problem, data, and valid outputs", "td"),
             ("Cannot code or build models", "td_muted")],
            [("OR Practitioner","td_bold"),
             ("Operations researcher, analyst, modeller", "td"),
             ("Builds and tunes mathematical models, handles edge cases", "td"),
             ("May lack deep domain / business context", "td_muted")],
        ],
        [3.5*cm, 4.5*cm, 5.5*cm, 3*cm],
    )

    # ── 4. Workflow & Roles combined ───────────────────────────────────────────
    h1(story, "4.  Workflow Stages, Modes & Roles")
    body(story,
        "The workflow has four stages. Each stage has a defined interaction mode and "
        "clear responsibilities for each role. Both roles can be active simultaneously "
        "within the same stage.")
    story.append(sp(6))

    clean_table(story,
        ["Stage", "Mode", "Domain Expert", "OR Practitioner", "AI"],
        [
            [("1  Initiation", "td_teal"),
             ("Chat", "td"),
             ("Describes problem, goals, constraints in plain language", "td"),
             ("(Optional) validates problem scope and model type", "td"),
             ("Asks clarifying questions, proposes model type and YAML structure", "td_muted")],

            [("2  Build  →80%", "td_teal"),
             ("AI Chat", "td"),
             ("Reviews plain-language explanation of model, flags gaps", "td"),
             ("Reviews generated YAML and model logic", "td"),
             ("Generates YAML spec, compiles to OR-Tools / heuristic code, explains", "td_muted")],

            [("3  Clarification Loop", "td_teal"),
             ("Hybrid", "td"),
             ("Answers domain questions (demand patterns, real constraints, exceptions)", "td"),
             ("Answers modelling questions (formulation, solver choice, data format)", "td"),
             ("Targets specific gaps, re-generates or patches model sections", "td_muted")],

            [("4  Refinement  →100%", "td_teal"),
             ("Traditional", "td"),
             ("Validates outputs against business rules, approves scenarios", "td"),
             ("Edits YAML / code directly, tunes solver, diagnoses infeasibility", "td"),
             ("Explains model behaviour, supports sensitivity analysis on request", "td_muted")],
        ],
        [2.5*cm, 2*cm, 3.8*cm, 3.8*cm, 4.4*cm],
    )

    # ── 5. Core Design Decisions ───────────────────────────────────────────────
    h1(story, "5.  Core Design Decisions")
    story.append(sp(4))

    clean_table(story,
        ["Layer", "Choice", "Rationale"],
        [
            [("Solver",         "td_bold"),
             ("OR-Tools  +  solver adapter interface", "td"),
             ("Swap to Gurobi / CPLEX by changing one adapter file. Heuristics implemented as Python modules alongside.", "td_muted")],
            [("Heuristics",     "td_bold"),
             ("Python modules (DEAP, custom)", "td"),
             ("Genetic algorithms, simulated annealing, greedy — for problems where exact solvers are too slow.", "td_muted")],
            [("Web UI",         "td_bold"),
             ("Streamlit (now) → FastAPI + React (later)", "td"),
             ("Fastest path to a running app. Architecture keeps UI separate from solver so migration is contained.", "td_muted")],
            [("Model format",   "td_bold"),
             ("YAML spec  +  compiled Python code", "td"),
             ("YAML is human-readable by both roles. Python is executable. Both are git-versioned.", "td_muted")],
            [("AI engine",      "td_bold"),
             ("Claude API with prompt caching", "td"),
             ("Long context preserves model state across sessions. Caching reduces cost on large specs.", "td_muted")],
            [("Existing tools", "td_bold"),
             ("User-provided tools adapted into framework", "td"),
             ("Wrap existing scripts / models as solver or shell modules. Reduces rebuild time.", "td_muted")],
        ],
        [3*cm, 4.5*cm, 9*cm],
    )

    # ── 6. Project Structure + open-source ─────────────────────────────────────
    h1(story, "6.  Project Structure & Open-Source Stack")
    body(story,
        "The scaffold is intentionally minimal — only what the workflow needs now. "
        "Open-source libraries cover the heavy lifting.")
    story.append(sp(6))

    struct_table(story, [
        (0, "MP_workflow/",          "Project root"),
        (1, "apps/",                 "DSS applications — each app is a self-contained folder"),
        (1, "framework/",            "Reusable workflow scaffold"),
        (2, "models/",               "Base classes: Variable · Constraint · Objective · Model"),
        (2, "solvers/",              "ORToolsAdapter · HeuristicAdapter — same interface, swap solvers here"),
        (2, "shells/",               "Streamlit page templates, one per problem type"),
        (2, "agents/",               "Claude API agents: Build · Explain · Modify · Validate"),
        (1, "tools/",                "User-provided existing tools, adapted and wrapped"),
        (1, "skills/",               "Claude Code skills for OR workflow tasks"),
        (1, "docs/",                 "Architecture decisions · YAML schema spec · role definitions"),
    ])

    story.append(sp(4))
    body(story, "Open-source libraries used at each layer:")
    story.append(sp(6))

    clean_table(story,
        ["Layer", "Library", "Purpose"],
        [
            [("Solver — exact",    "td_bold"), ("OR-Tools (Google)",    "td"), ("LP, MIP via SCIP, Constraint Programming via CP-SAT, routing", "td_muted")],
            [("Solver — heuristic","td_bold"), ("DEAP",                 "td"), ("Genetic algorithms, evolutionary strategies", "td_muted")],
            [("Solver — simple",   "td_bold"), ("scipy.optimize",       "td"), ("LP/NLP for small or prototype problems", "td_muted")],
            [("Simulation",        "td_bold"), ("SimPy",                "td"), ("Discrete-event simulation", "td_muted")],
            [("Data / network",    "td_bold"), ("Pandas · NetworkX",    "td"), ("Data wrangling; supply chain network graphs", "td_muted")],
            [("Web UI",            "td_bold"), ("Streamlit",            "td"), ("Rapid web app, scenario manager, results display", "td_muted")],
            [("Charts",            "td_bold"), ("Plotly",               "td"), ("Interactive Gantt, inventory, schedule charts", "td_muted")],
            [("Model schema",      "td_bold"), ("PyYAML · Pydantic",    "td"), ("YAML parsing and schema validation", "td_muted")],
            [("AI agents",         "td_bold"), ("Anthropic SDK",        "td"), ("Claude API with prompt caching and tool use", "td_muted")],
        ],
        [3.5*cm, 4*cm, 9*cm],
    )

    # ── 7. Build Phases ────────────────────────────────────────────────────────
    h1(story, "7.  Build Phases  —  ASAP First")
    body(story,
        "Phase 1 delivers a running app. Later phases add depth without breaking what works.")
    story.append(sp(6))

    clean_table(story,
        ["Phase", "Goal", "Deliverables", "Status"],
        [
            [("1  Core", "td_teal"),
             ("Running app", "td"),
             ("YAML schema · OR-Tools solver · YAML→code compiler · basic Streamlit UI (input + solve + results)", "td"),
             ("Next", "td_muted")],
            [("2  Workflow UX", "td_teal"),
             ("Both roles supported", "td"),
             ("Domain Expert chat mode · OR Practitioner YAML editor · scenario manager · Gantt / inventory charts", "td"),
             ("After 1", "td_muted")],
            [("3  AI Agents", "td_teal"),
             ("Chat → model pipeline", "td"),
             ("Build agent (NL→YAML) · Explain agent · Modify agent · Validate agent · session memory", "td"),
             ("After 2", "td_muted")],
            [("4  Tool Integration", "td_teal"),
             ("Existing tools onboarded", "td"),
             ("User-provided tools wrapped as solver / shell modules", "td"),
             ("Parallel", "td_muted")],
        ],
        [2.2*cm, 2.8*cm, 9.5*cm, 2*cm],
    )

    # ── 8. Open Questions ──────────────────────────────────────────────────────
    h1(story, "8.  Open Questions  —  Resolve Before Phase 1")
    story.append(sp(4))

    clean_table(story,
        ["#", "Question", "Options"],
        [
            [("Q1", "td_teal"),
             ("Component inventory replenishment", "td_bold"),
             ("A) Fixed initial stock consumed to zero  ·  B) Replenishment via purchase order / supply schedule in model", "td")],
            [("Q2", "td_teal"),
             ("Production quantity type", "td_bold"),
             ("A) Continuous → LP / GLOP  ·  B) Integer units → MIP / SCIP or CP-SAT", "td")],
        ],
        [1.2*cm, 5*cm, 10.3*cm],
    )

    # ── Footer ────────────────────────────────────────────────────────────────
    story += [
        sp(16),
        HRFlowable(width="100%", thickness=0.8, color=TEAL),
        sp(4),
        p("MP_Workflow Design Research  ·  2026-05-21  ·  Confidential", "footer"),
    ]

    doc.build(story)
    print(f"PDF created: {OUTPUT}")

if __name__ == "__main__":
    build()
