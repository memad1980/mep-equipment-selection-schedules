"""
Brief guide: HVAC equipment selection + schedule automation via Cursor Automations.
Envero Engineering Consultancy — MEP AI Automation System
"""

from datetime import date
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    HRFlowable,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

TEAL = colors.HexColor("#0D7377")
DARK = colors.HexColor("#1A1A2E")
LIGHT_GRAY = colors.HexColor("#F4F6F6")
MID_GRAY = colors.HexColor("#666666")

OUTPUT = Path(__file__).parent / "HVAC_Equipment_Selection_Cursor_Automation_Guide_v9.pdf"


def build_styles():
    base = getSampleStyleSheet()
    return {
        "cover_title": ParagraphStyle(
            "CoverTitle",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=28,
            textColor=colors.white,
            alignment=TA_CENTER,
            spaceAfter=10,
        ),
        "cover_sub": ParagraphStyle(
            "CoverSub",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=11,
            leading=15,
            textColor=colors.HexColor("#B8E0E2"),
            alignment=TA_CENTER,
            spaceAfter=6,
        ),
        "h1": ParagraphStyle(
            "H1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=18,
            textColor=TEAL,
            spaceBefore=12,
            spaceAfter=6,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=14,
            textColor=DARK,
            spaceBefore=8,
            spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13,
            textColor=DARK,
            alignment=TA_JUSTIFY,
            spaceAfter=5,
        ),
        "bul": ParagraphStyle(
            "Bul",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=12.5,
            textColor=DARK,
            leftIndent=12,
            spaceAfter=3,
        ),
        "code": ParagraphStyle(
            "Code",
            parent=base["Code"],
            fontName="Courier",
            fontSize=7.5,
            leading=9.5,
            textColor=DARK,
            leftIndent=8,
            spaceAfter=6,
        ),
        "foot": ParagraphStyle(
            "Foot",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.5,
            textColor=MID_GRAY,
        ),
        "tbl_head": ParagraphStyle(
            "TblHead",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10,
            textColor=colors.white,
        ),
        "tbl_cell": ParagraphStyle(
            "TblCell",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8,
            leading=10.5,
            textColor=DARK,
        ),
        "tbl_cell_bold": ParagraphStyle(
            "TblCellBold",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10.5,
            textColor=DARK,
        ),
    }


def h1(story, s, text):
    story.append(Paragraph(text, s["h1"]))
    story.append(HRFlowable(width="100%", thickness=1, color=TEAL, spaceAfter=5))


def h2(story, s, text):
    story.append(Paragraph(text, s["h2"]))


def body(story, s, text):
    story.append(Paragraph(text, s["body"]))


def bul(story, s, text):
    story.append(Paragraph(f"&bull; {text}", s["bul"]))


def tbl(story, styles, headers, rows, widths, bold_first_col=False):
    head = [Paragraph(h, styles["tbl_head"]) for h in headers]
    body_rows = []
    for row in rows:
        cells = []
        for i, text in enumerate(row):
            st = styles["tbl_cell_bold"] if bold_first_col and i == 0 else styles["tbl_cell"]
            cells.append(Paragraph(text, st))
        body_rows.append(cells)
    t = Table([head] + body_rows, colWidths=widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), TEAL),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_GRAY]),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CCCCCC")),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(t)
    story.append(Spacer(1, 6))


def cover(story, s):
    story.append(Spacer(1, 4.2 * cm))
    story.append(Paragraph("HVAC Equipment Selection<br/>&amp; Schedule Automation", s["cover_title"]))
    story.append(Spacer(1, 0.4 * cm))
    story.append(Paragraph("A Brief Guide Using Cursor Automations", s["cover_sub"]))
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph("IES Load Import &rarr; JSON Catalogue &rarr; Revit Schedules", s["cover_sub"]))
    story.append(Spacer(1, 1.2 * cm))
    story.append(
        Paragraph(
            f"Envero Engineering Consultancy &nbsp;|&nbsp; {date.today().strftime('%d %B %Y')}",
            s["cover_sub"],
        )
    )
    story.append(PageBreak())


def build_pdf():
    s = build_styles()
    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title="HVAC Equipment Selection — Cursor Automation Guide",
        author="Envero Engineering Consultancy",
    )
    story = []
    cover(story, s)

    # 1. Goal
    h1(story, s, "1. What You Are Automating")
    body(
        story,
        s,
        "After you run <b>IES Load Import</b> in Revit (pyRevit &rarr; IES), each Space receives "
        "<b>IES_Cooling_Load</b> (kW) and <b>IES_AirFlowRate</b> (l/s). You want a repeatable chain that "
        "(1) reads those values, (2) selects equipment from your prepared JSON vendor catalogue, and "
        "(3) fills the mechanical equipment schedules in your model.",
    )
    body(
        story,
        s,
        "<b>Pilot rule — AHU selection:</b> For each HVAC zone (e.g. <b>AHU-03</b> in the System Browser), "
        "sum <b>IES_AirFlowRate</b> and <b>IES_Cooling_Load</b> across <i>all Spaces assigned to that zone</i>, "
        "then select the matching AHU model and update the corresponding row in the "
        "<b>CHILLED WATER RECIRCULATING AIR HANDLING UNIT SCHEDULE</b>. Repeat for every AHU unit "
        "(AHU-01, AHU-02 … AHU-20) listed in that schedule.",
    )
    body(
        story,
        s,
        "<b>Same rule — FCU selection:</b> Group Spaces by <b>M-FCU NO.</b> (each FCU tag, e.g. FCU-GF-012). "
        "Whether the FCU serves <i>one Space or several</i>, sum <b>IES_AirFlowRate</b> and "
        "<b>IES_Cooling_Load</b> for every Space sharing that FCU tag, select the model from the FCU "
        "catalogue, and update the matching row in the "
        "<b>SCHEDULE OF CHILLED WATER FAN COIL UNITS</b>. A single-space FCU is simply a group of one.",
    )
    body(
        story,
        s,
        "<b>FAHU selection — different source:</b> FAHU size is <i>not</i> taken from IES space parameters. "
        "Read the Revit schedule <b>M-VENTILATION CALCULATIONS -FAHU NO.</b>, group rows by "
        "<b>M-FAHU NO.</b> (e.g. FAHU-03), and use the summed "
        "<b>Calculated Exhaust Air</b> and <b>Calculated EA</b> totals (ASHRAE 62.1 ventilation) "
        "to select the FAHU model and update the "
        "<b>CHILLED WATER FRESH AIR HANDLING UNIT SCHEDULE</b>.",
    )
    body(
        story,
        s,
        "<b>Chiller selection — plant total:</b> After AHU, FCU, and FAHU units are selected, "
        "sum the <b>cooling capacity (kW)</b> of every selected unit. The user chooses a chiller "
        "type from the catalogues (e.g. air-cooled). The <b>number of chillers</b> is calculated from "
        "the largest model in that catalogue: "
        "<b>count = roundup(total kW &divide; max catalogue kW)</b>. "
        "Example — KCS school total = 1,500 kW, max air-cooled chiller = 400 kW: "
        "1,500 &divide; 400 = 3.75 &rarr; <b>4 chillers</b>, each sized at the 400 kW catalogue model, "
        "written to the <b>SCHEDULE OF AIR COOLED WATER CHILLER</b>.",
    )
    body(
        story,
        s,
        "<b>CHW pump selection — after chillers:</b> Pump duty is based on the <b>total CHW flow rate (l/s)</b> "
        "from the selected chillers. Before sizing, the AI agent asks the user which "
        "<b>chilled water system arrangement</b> applies (primary–secondary or variable primary) and the "
        "<b>suggested pump head (m)</b> for each case. Pumps are then selected from the catalogue and "
        "written to the <b>SCHEDULE OF CHILLED WATER PUMPS</b>.",
    )
    body(
        story,
        s,
        "<b>Smoke extraction &amp; make-up fans:</b> Read the "
        "<b>M-SMOKE EXTRACTION CALCULATIONS</b> schedule, group by smoke zone (e.g. GF-01), "
        "and sum <b>Smoke Extraction</b> (Col G) and <b>Make-up Air</b> (Col H). The agent asks "
        "the user for the <b>number of fans</b> and <b>static pressure</b> for each fan type, "
        "then selects models from the GENERIC catalogues folder and updates "
        "<b>SCHEDULE OF SMOKE EXTRACTION FANS</b> and <b>SCHEDULE OF SMOKE MAKE UP FANS</b>.",
    )
    body(
        story,
        s,
        "<b>Ventilation fans (EXF):</b> Read the <b>M-VENTILATION CALCULATIONS</b> schedule, "
        "group by <b>M-VENTILATION/FAN NO.</b> (e.g. EXF-04), and use "
        "<b>Extract air from the zone</b> (Col K) as the required capacity (l/s). "
        "The agent asks the user for the <b>E.S.P (Pa)</b> value before selecting from the "
        "GENERIC catalogues and updating the <b>SCHEDULE OF VENTILATION FANS</b>.",
    )
    body(
        story,
        s,
        "<b>PI-VAV boxes:</b> Read the existing "
        "<b>SCHEDULE OF PRESSURE INDEPENDENT VARIABLE AIR VOLUME (VAV) BOXES</b>. "
        "UNIT NO. (Col A) and QTY. (Col B) are already in the model — "
        "<b>fill only the highlighted columns C–J</b> (flow max/min, inlet dia, pressure drop, "
        "max dBA, V, PH, HZ) from the master size table / TROX TVE catalogue. "
        "Do not overwrite REMARKS (Col K).",
    )
    body(
        story,
        s,
        "<b>Cursor Automations</b> is the orchestration layer: it runs a cloud agent when triggered, "
        "executes your selection logic against the JSON database, and produces a structured update manifest. "
        "Revit write-back is done by a small pyRevit companion script (deterministic and fast).",
    )

    # 2. Architecture
    h1(story, s, "2. Recommended Architecture (Simple)")
    story.append(
        Preformatted(
            "  IES Load Import (Revit)\n"
            "        |\n"
            "        v\n"
            "  pyRevit: export IES space data + ventilation schedule (FAHU)\n"
            "        |\n"
            "        v\n"
            "  POST webhook -> Cursor Automation\n"
            "        |\n"
            "        v\n"
            "  Agent: select AHU + FCU + FAHU -> sum plant cooling kW\n"
            "        |\n"
            "        v\n"
            "  Agent: chiller count = ceil(total / max catalogue kW)\n"
            "        |\n"
            "        v\n"
            "  Agent: read CHW system type + pump head (user input)\n"
            "        |\n"
            "        v\n"
            "  Agent: select CHW pumps from total chiller flow (l/s)\n"
            "        |\n"
            "        v\n"
            "  Agent: read M-SMOKE EXTRACTION CALCULATIONS schedule\n"
            "        |\n"
            "        v\n"
            "  Agent: ask fan count + static pressure -> select SMEF + SMAF\n"
            "        |\n"
            "        v\n"
            "  Agent: read M-VENTILATION CALCULATIONS -> ask E.S.P -> select EXF fans\n"
            "        |\n"
            "        v\n"
            "  pyRevit Apply: update all equipment schedules\n",
            s["code"],
        )
    )
    body(
        story,
        s,
        "<b>Why this split?</b> Cursor Automations cannot listen to Revit ribbon buttons directly. "
        "A webhook from your existing IES Load Import script is the most reliable trigger. "
        "Schedule parameter writes stay in pyRevit where Revit API access is guaranteed.",
    )

    # 3. Components
    h1(story, s, "3. Components to Prepare")
    path = '<font face="Courier" size="7">'
    tbl(
        story,
        s,
        ["Component", "Purpose", "Location"],
        [
            [
                "Equipment JSON catalogue",
                "Approved manufacturer models: capacity, airflow, fan motor kW, coil data. "
                "One JSON file per equipment category.",
                f"Git repo<br/>{path}catalogues/ahu_recirc.json</font><br/>"
                f"{path}catalogues/fcu_chw.json</font><br/>"
                f"{path}catalogues/fahu_chw.json</font><br/>"
                f"{path}catalogues/air_cooled_chiller.json</font><br/>"
                f"{path}catalogues/chw_pump.json</font><br/>"
                f"GENERIC folder (smoke fans):<br/>"
                f"{path}07_EQUIPMENT_CATALOGUES/GENERIC/</font>",
            ],
            [
                "Project config",
                "User decisions: chiller type, CHW system, pump head(s), smoke fan count "
                "and static pressure per zone. Agent prompts if missing.",
                f"Git repo<br/>{path}07_AI_System/project_config.json</font>",
            ],
            [
                "Selection script",
                "Python: terminal equipment &rarr; chillers &rarr; CHW pumps (flow from chillers, "
                "head from user config); map to schedules.",
                f"Git repo<br/>{path}scripts/select_equipment.py</font>",
            ],
            [
                "IES import hook",
                "Extend existing IES Load Import: export space loads to JSON "
                "and POST the Cursor Automation webhook.",
                f"pyRevit pushbutton<br/>{path}IES Load Import</font>",
            ],
            [
                "Schedule apply script",
                "Read equipment_selections.json and write shared parameters "
                "on existing schedule equipment rows.",
                f"pyRevit pushbutton<br/>{path}Apply Equipment Selections</font>",
            ],
        ],
        [3.6 * cm, 7.4 * cm, 5.5 * cm],
        bold_first_col=True,
    )

    # 4. JSON schema sketch
    h1(story, s, "4. JSON Catalogue Shape — AHU Example")
    story.append(
        Preformatted(
            '{\n'
            '  "category": "recirculating_ahu",\n'
            '  "schedule_name": "CHILLED WATER RECIRCULATING AIR HANDLING UNIT SCHEDULE",\n'
            '  "manufacturer": "Approved vendor",\n'
            '  "models": [\n'
            '    {\n'
            '      "model_id": "AHU-12000-180",\n'
            '      "supply_air_ls": 12000,\n'
            '      "total_cooling_kw": 180,\n'
            '      "return_air_ls": 9600,\n'
            '      "fan_motor_kw": 15.0,\n'
            '      "schedule_map": {\n'
            '        "SUPPLY AIR (L/S)": "supply_air_ls",\n'
            '        "COOLING COIL TOTAL COOLING (kW)": "total_cooling_kw",\n'
            '        "RETURN AIR (L/S)": "return_air_ls",\n'
            '        "TOTAL SUPPLY FAN MOTOR (kW)": "fan_motor_kw"\n'
            '      }\n'
            '    }\n'
            '  ]\n'
            '}',
            s["code"],
        )
    )
    body(
        story,
        s,
        "Selection uses the <b>summed zone totals</b> (not individual space values) as the required "
        "supply airflow and cooling capacity. Pick the smallest catalogue model where both "
        "supply_air_ls &ge; &Sigma;IES_AirFlowRate and total_cooling_kw &ge; &Sigma;IES_Cooling_Load "
        "(apply safety factor if required).",
    )
    body(
        story,
        s,
        "Keep <b>schedule_map</b> in JSON so the same catalogue drives the "
        "<b>CHILLED WATER RECIRCULATING AIR HANDLING UNIT SCHEDULE</b> column headers directly.",
    )

    # 5. AHU selection by zone
    h1(story, s, "5. AHU Selection by Zone (Primary Rule)")
    body(
        story,
        s,
        "Each AHU in your model serves a defined HVAC <b>Zone</b> (System Browser &rarr; Zones). "
        "Every Space inside that zone carries the same <b>M-AHU NO.</b> value (e.g. AHU-03) and the "
        "IES parameters imported from the load calculation.",
    )

    story.append(
        Preformatted(
            "  Zone AHU-03 (System Browser)\n"
            "    |-- Space GF-069  IES_AirFlowRate=571.3   IES_Cooling_Load=7.271\n"
            "    |-- Space GF-070  IES_AirFlowRate=420.0   IES_Cooling_Load=5.100\n"
            "    |-- Space ...     (all spaces in zone)\n"
            "         |\n"
            "         v  SUM\n"
            "    Total supply = 10,140 l/s    Total cooling = 174.3 kW\n"
            "         |\n"
            "         v  SELECT from catalogue\n"
            "    Schedule row UNIT NO. = AHU-03  -->  update SUPPLY AIR, COOLING COIL, etc.\n",
            s["code"],
        )
    )

    h2(story, s, "Step-by-step for every AHU row")
    tbl(
        story,
        s,
        ["Step", "Action", "Revit source"],
        [
            [
                "1",
                "Identify the zone name (e.g. AHU-03) — matches UNIT NO. in the schedule.",
                "System Browser &rarr; Zones, or Space param M-AHU NO.",
            ],
            [
                "2",
                "Collect all Spaces assigned to that zone.",
                "Zone.GetSpaces() or filter Spaces where M-AHU NO. = AHU-03",
            ],
            [
                "3",
                "Sum IES_AirFlowRate (l/s) and IES_Cooling_Load (kW) across those Spaces.",
                "Space parameters (Mechanical group)",
            ],
            [
                "4",
                "Select AHU model from catalogues/ahu_recirc.json using summed values.",
                "select_equipment.py",
            ],
            [
                "5",
                "Write totals + catalogue data to the matching schedule row.",
                "CHILLED WATER RECIRCULATING AIR HANDLING UNIT SCHEDULE",
            ],
            [
                "6",
                "Repeat steps 1–5 for AHU-01, AHU-02 … every row in the schedule.",
                "All UNIT NO. entries in schedule",
            ],
        ],
        [1.0 * cm, 8.5 * cm, 6.0 * cm],
    )

    h2(story, s, "Schedule column mapping (AHU-03 example)")
    tbl(
        story,
        s,
        ["Schedule column", "Source", "Example (AHU-03)"],
        [
            ["UNIT NO.", "Zone / M-AHU NO.", "AHU-03"],
            ["SUPPLY AIR (L/S)", "&Sigma; IES_AirFlowRate (all spaces in zone)", "10,140"],
            ["COOLING COIL TOTAL COOLING (kW)", "&Sigma; IES_Cooling_Load (all spaces in zone)", "174.3"],
            ["RETURN AIR (L/S)", "Catalogue model or rule (e.g. 80% of supply)", "8,096"],
            ["TOTAL SUPPLY FAN MOTOR (kW)", "From selected catalogue model", "29.80"],
            ["AREA SERVED", "Existing schedule value or zone description", "KIDS CLASS WING"],
        ],
        [5.5 * cm, 5.5 * cm, 4.5 * cm],
    )

    body(
        story,
        s,
        "Calculated totals always come from the zone sum. Catalogue fields (fan motor, coil flow, "
        "air conditions) come from the selected model once supply airflow and cooling capacity are matched.",
    )

    # 5b. FCU selection by grouping
    h1(story, s, "6. FCU Selection by Grouping (Same Concept)")
    body(
        story,
        s,
        "FCUs use the <b>same aggregation logic as AHUs</b>, but the grouping key is "
        "<b>M-FCU NO.</b> on each Space rather than the HVAC Zone name. One FCU tag may serve "
        "a single Space (e.g. one classroom) or multiple Spaces (e.g. two adjacent offices on one FCU). "
        "In both cases, sum all IES values for Spaces sharing that tag.",
    )

    story.append(
        Preformatted(
            "  FCU tag FCU-GF-012  (M-FCU NO. on Spaces)\n"
            "    |-- Space GF-069  IES_AirFlowRate=571.3   IES_Cooling_Load=7.271\n"
            "         |                              (single-space FCU — sum = one room)\n"
            "\n"
            "  FCU tag FCU-GF-045  (M-FCU NO. on Spaces)\n"
            "    |-- Space GF-101  IES_AirFlowRate=180.0   IES_Cooling_Load=3.500\n"
            "    |-- Space GF-102  IES_AirFlowRate=165.0   IES_Cooling_Load=3.200\n"
            "         |\n"
            "         v  SUM\n"
            "    Total supply = 345 l/s    Total cooling = 6.7 kW\n"
            "         |\n"
            "         v  SELECT from catalogue\n"
            "    Schedule row UNIT NO. = FCU-GF-045  -->  update FCU schedule columns\n",
            s["code"],
        )
    )

    h2(story, s, "Step-by-step for every FCU row")
    tbl(
        story,
        s,
        ["Step", "Action", "Revit source"],
        [
            [
                "1",
                "Identify the FCU tag (e.g. FCU-GF-012) — matches UNIT NO. in the FCU schedule.",
                "Space param M-FCU NO.",
            ],
            [
                "2",
                "Collect all Spaces where M-FCU NO. equals that tag (one or many).",
                "Filter Spaces by M-FCU NO.",
            ],
            [
                "3",
                "Sum IES_AirFlowRate (l/s) and IES_Cooling_Load (kW) across those Spaces.",
                "Space parameters (Mechanical group)",
            ],
            [
                "4",
                "Select FCU model from catalogues/fcu_chw.json using summed values.",
                "select_equipment.py",
            ],
            [
                "5",
                "Write totals + catalogue data to the matching schedule row.",
                "SCHEDULE OF CHILLED WATER FAN COIL UNITS",
            ],
            [
                "6",
                "Repeat steps 1–5 for every FCU row in the schedule.",
                "All UNIT NO. entries in FCU schedule",
            ],
        ],
        [1.0 * cm, 8.5 * cm, 6.0 * cm],
    )

    h2(story, s, "Equipment comparison — AHU vs FCU vs FAHU")
    tbl(
        story,
        s,
        ["", "AHU", "FCU", "FAHU"],
        [
            ["Grouping key", "M-AHU NO. / Zone", "M-FCU NO.", "M-FAHU NO."],
            ["Data source", "Space IES params", "Space IES params", "Ventilation calc schedule"],
            ["Sizing inputs", "Σ IES_AirFlowRate, Σ IES_Cooling_Load", "Σ IES_AirFlowRate, Σ IES_Cooling_Load", "Σ Calculated Exhaust Air, Σ Calculated EA"],
            ["Source schedule/view", "Spaces + System Browser Zones", "Spaces", "M-VENTILATION CALCULATIONS -FAHU NO."],
            ["Target schedule", "CHILLED WATER RECIRCULATING AHU SCHEDULE", "SCHEDULE OF CHILLED WATER FAN COIL UNITS", "CHILLED WATER FRESH AIR HANDLING UNIT SCHEDULE"],
            ["Catalogue file", "ahu_recirc.json", "fcu_chw.json", "fahu_chw.json"],
        ],
        [2.8 * cm, 3.8 * cm, 3.8 * cm, 4.1 * cm],
    )

    tbl(
        story,
        s,
        ["", "Chiller (plant level)"],
        [
            ["Runs after", "All AHU, FCU, and FAHU units selected"],
            ["Plant total (kW)", "Σ cooling kW of every selected AHU + FCU + FAHU"],
            ["Chiller type", "User choice — e.g. air_cooled from catalogues/air_cooled_chiller.json"],
            ["Max unit size", "Largest cooling_capacity_kw in chosen catalogue"],
            ["Number of chillers", "ceil(total kW ÷ max kW) — e.g. 1500÷400 = 3.75 → 4"],
            ["Target schedule", "SCHEDULE OF AIR COOLED WATER CHILLER"],
        ],
        [4.5 * cm, 12 * cm],
        bold_first_col=True,
    )

    tbl(
        story,
        s,
        ["", "CHW pump (after chillers)"],
        [
            ["Runs after", "Chiller selection complete"],
            ["Sizing flow (l/s)", "Σ flow_ls of all selected chillers"],
            ["User input required", "CHW system type + suggested pump head(s) — see Section 9"],
            ["Catalogue", "catalogues/chw_pump.json"],
            ["Target schedule", "SCHEDULE OF CHILLED WATER PUMPS"],
        ],
        [4.5 * cm, 12 * cm],
        bold_first_col=True,
    )

    body(
        story,
        s,
        "AHU and FCU share one code path (IES sums on Spaces). FAHU reads the ventilation schedule. "
        "Chiller selection is a <b>downstream plant step</b> — it only runs after terminal equipment is selected.",
    )

    story.append(
        Preformatted(
            '  // catalogues/fcu_chw.json (abbreviated)\n'
            '  {\n'
            '    "category": "chw_fcu",\n'
            '    "schedule_name": "SCHEDULE OF CHILLED WATER FAN COIL UNITS",\n'
            '    "models": [{\n'
            '      "model_id": "FCU-400-7",\n'
            '      "airflow_ls": 400,\n'
            '      "cooling_kw": 7.0,\n'
            '      "schedule_map": {\n'
            '        "AIR FLOW (L/S)": "airflow_ls",\n'
            '        "COOLING CAPACITY (kW)": "cooling_kw"\n'
            '      }\n'
            '    }]\n'
            '  }',
            s["code"],
        )
    )

    # 7. FAHU selection from ventilation schedule
    h1(story, s, "7. FAHU Selection from Ventilation Schedule")
    body(
        story,
        s,
        "FAHU sizing is driven by the existing Revit schedule "
        "<b>M-VENTILATION CALCULATIONS -FAHU NO.</b> (Single Zone Ventilation Calculations, "
        "ASHRAE 62.1-2013). Each row is a Space linked to an AHU zone and a FAHU tag via "
        "<b>M-AHU NO.</b> and <b>M-FAHU NO.</b> (e.g. AHU-03 / FAHU-03, 36 spaces on Ground Floor).",
    )

    story.append(
        Preformatted(
            "  Schedule: M-VENTILATION CALCULATIONS -FAHU NO.\n"
            "  Filter / group by M-FAHU NO. = FAHU-03\n"
            "    |-- GF-009  KG CLASSROOM     Calculated Exhaust Air = ...\n"
            "    |-- GF-055  KG CLASSROOM     Calculated Exhaust Air = ...\n"
            "    |-- ...     (36 spaces total)\n"
            "         |\n"
            "         v  SUM (schedule footer totals)\n"
            "    Calculated Exhaust Air (Col R) = 5,110\n"
            "    Calculated EA          (Col S) = 5,824\n"
            "         |\n"
            "         v  SELECT from catalogue\n"
            "    FAHU schedule row UNIT NO. = FAHU-03  -->  update fresh air flow, etc.\n",
            s["code"],
        )
    )

    h2(story, s, "Step-by-step for every FAHU row")
    tbl(
        story,
        s,
        ["Step", "Action", "Revit source"],
        [
            [
                "1",
                "Open schedule M-VENTILATION CALCULATIONS -FAHU NO.",
                "Project Browser &rarr; Schedules/Quantities",
            ],
            [
                "2",
                "Group all rows by M-FAHU NO. (e.g. FAHU-03) — matches linked AHU zone.",
                "Column M-FAHU NO. / Column Zone",
            ],
            [
                "3",
                "Sum <b>Calculated Exhaust Air</b> (Col R) for all rows in the group.",
                "Ventilation schedule field per Space",
            ],
            [
                "4",
                "Sum <b>Calculated EA</b> (Col S) for all rows in the group.",
                "Ventilation schedule field per Space",
            ],
            [
                "5",
                "Select FAHU model from catalogues/fahu_chw.json — "
                "outdoor air capacity &ge; governing total (both columns).",
                "select_equipment.py",
            ],
            [
                "6",
                "Write totals + catalogue data to CHILLED WATER FRESH AIR HANDLING UNIT SCHEDULE.",
                "UNIT NO. = FAHU-03 … FAHU-20",
            ],
        ],
        [1.0 * cm, 8.5 * cm, 6.0 * cm],
    )

    h2(story, s, "FAHU sizing inputs (FAHU-03 example)")
    tbl(
        story,
        s,
        ["Ventilation schedule field", "Column", "FAHU-03 total"],
        [
            ["M-FAHU NO.", "C", "FAHU-03"],
            ["M-AHU NO. / Zone", "B / D", "AHU-03"],
            ["Space count", "—", "36"],
            ["Calculated Exhaust Air", "R", "5,110"],
            ["Calculated EA", "S", "5,824"],
            ["Governing airflow for selection", "—", "5,824 l/s (max of R and S, or both constraints)"],
        ],
        [5.5 * cm, 2.5 * cm, 6.5 * cm],
    )

    body(
        story,
        s,
        "Confirm with your principal whether selection uses the <b>maximum</b> of the two column totals "
        "or must satisfy <b>both</b> independently — encode the rule once in select_equipment.py.",
    )

    story.append(
        Preformatted(
            '  // catalogues/fahu_chw.json (abbreviated)\n'
            '  {\n'
            '    "category": "chw_fahu",\n'
            '    "schedule_name": "CHILLED WATER FRESH AIR HANDLING UNIT SCHEDULE",\n'
            '    "models": [{\n'
            '      "model_id": "FAHU-6000",\n'
            '      "outdoor_air_ls": 6000,\n'
            '      "exhaust_air_ls": 5500,\n'
            '      "schedule_map": {\n'
            '        "OUTDOOR AIR (L/S)": "outdoor_air_ls",\n'
            '        "EXHAUST AIR (L/S)": "exhaust_air_ls"\n'
            '      }\n'
            '    }]\n'
            '  }',
            s["code"],
        )
    )

    # 8. Chiller selection — plant total
    h1(story, s, "8. Chiller Selection — Plant Cooling Total")
    body(
        story,
        s,
        "Chiller sizing is <b>not</b> taken from individual Spaces. It uses the combined cooling duty "
        "of all selected air-side equipment. Run this step <i>after</i> AHU, FCU, and FAHU selection "
        "is complete in the same automation pass.",
    )

    story.append(
        Preformatted(
            "  Selected AHUs:  AHU-01 (180 kW) + AHU-03 (174.3 kW) + ... = 980 kW\n"
            "  Selected FCUs:  FCU-GF-012 (7 kW) + FCU-GF-045 (6.7 kW) + ... = 320 kW\n"
            "  Selected FAHUs: FAHU-03 (120 kW) + FAHU-05 (100 kW) + ... = 200 kW\n"
            "         |\n"
            "         v  PLANT TOTAL\n"
            "  Total cooling load = 980 + 320 + 200 = 1,500 kW  (KCS school example)\n"
            "         |\n"
            "         v  USER CHOOSES chiller type: air_cooled\n"
            "  Max model in catalogue = 400 kW\n"
            "  Chiller count = ceil(1500 / 400) = ceil(3.75) = 4\n"
            "         |\n"
            "         v\n"
            "  SCHEDULE OF AIR COOLED WATER CHILLER: CH-01..CH-04 @ 400 kW each\n",
            s["code"],
        )
    )

    h2(story, s, "Chiller count formula")
    story.append(
        Preformatted(
            "  total_cooling_kw = sum(selected_ahu.cooling_kw)\n"
            "                   + sum(selected_fcu.cooling_kw)\n"
            "                   + sum(selected_fahu.cooling_kw)\n"
            "\n"
            "  max_chiller_kw = max(m.cooling_capacity_kw for m in catalogue.models)\n"
            "\n"
            "  chiller_count = math.ceil(total_cooling_kw / max_chiller_kw)\n"
            "\n"
            "  # KCS example:\n"
            "  # total=1500, max=400 -> ceil(3.75)=4 chillers",
            s["code"],
        )
    )

    h2(story, s, "Step-by-step")
    tbl(
        story,
        s,
        ["Step", "Action"],
        [
            ["1", "Complete AHU, FCU, and FAHU selection — record cooling_kw per selected unit."],
            ["2", "Sum all selected cooling_kw values → <b>total plant cooling load</b>."],
            ["3", "User / project config selects chiller type (e.g. <b>air_cooled</b>)."],
            ["4", "Load catalogues/air_cooled_chiller.json — find <b>maximum</b> cooling_capacity_kw."],
            ["5", "Calculate chiller_count = ceil(total ÷ max). Example: 1500÷400 → 4."],
            ["6", "Assign chiller_count rows (CH-01 … CH-n) using the max-capacity catalogue model."],
            ["7", "Write QTY., COOLING CAPACITY KW, FLOW, electrical data to chiller schedule."],
        ],
        [1.0 * cm, 15.5 * cm],
    )

    h2(story, s, "KCS school example (from your rule)")
    tbl(
        story,
        s,
        ["Input", "Value"],
        [
            ["Total plant cooling (AHU + FCU + FAHU)", "1,500 kW"],
            ["Chiller type chosen", "Air-cooled"],
            ["Max model in air-cooled catalogue", "400 kW"],
            ["Calculation", "1,500 ÷ 400 = 3.75"],
            ["Chillers selected (round up)", "4"],
            ["Installed capacity", "4 × 400 = 1,600 kW"],
            ["Schedule rows updated", "CH-01, CH-02, CH-03, CH-04"],
        ],
        [7.5 * cm, 8 * cm],
    )

    body(
        story,
        s,
        "Store the user's chiller type choice in <b>07_AI_System/project_config.json</b> "
        "(e.g. <b>\"chiller_type\": \"air_cooled\"</b>). The same logic applies to water-cooled "
        "catalogues when the user selects that type instead.",
    )

    story.append(
        Preformatted(
            '  // catalogues/air_cooled_chiller.json (abbreviated)\n'
            '  {\n'
            '    "category": "air_cooled_chiller",\n'
            '    "schedule_name": "SCHEDULE OF AIR COOLED WATER CHILLER",\n'
            '    "models": [\n'
            '      {"model_id": "YVAA-300", "cooling_capacity_kw": 300, "flow_ls": 13.0},\n'
            '      {"model_id": "YVAA-400", "cooling_capacity_kw": 400, "flow_ls": 17.0}\n'
            '    ],\n'
            '    "selection_rule": "use_max_model_for_count"\n'
            '  }',
            s["code"],
        )
    )

    # 9. CHW pump selection
    h1(story, s, "9. CHW Pump Selection — Flow from Chillers + User System Choice")
    body(
        story,
        s,
        "CHW pump sizing runs <b>after</b> chiller selection. The required flow is the sum of chilled-water "
        "flow from every selected chiller. Pump model selection uses that flow plus a <b>pump head</b> "
        "value that the user provides — the AI agent must confirm the system arrangement and head "
        "before selecting pumps from the catalogue.",
    )

    h2(story, s, "Questions the AI agent asks the user")
    tbl(
        story,
        s,
        ["#", "Question", "Valid answers"],
        [
            [
                "1",
                "Which chilled water system arrangement will be used on this project?",
                "<b>primary_secondary</b> — separate primary (chiller) and secondary (building) pumps<br/>"
                "<b>variable_primary</b> — variable primary flow, no secondary pump set",
            ],
            [
                "2a",
                "Suggested pump head — <i>primary–secondary arrangement</i>:",
                "Primary pump head (m) — e.g. 25 m<br/>Secondary pump head (m) — e.g. 35 m",
            ],
            [
                "2b",
                "Suggested pump head — <i>variable primary arrangement</i>:",
                "Primary / plant pump head (m) — e.g. 40 m (single value)",
            ],
        ],
        [0.8 * cm, 7.2 * cm, 8.5 * cm],
    )

    body(
        story,
        s,
        "If <b>project_config.json</b> does not yet contain these answers, the agent stops after chiller "
        "selection, lists the required questions in the output summary, and waits for the engineer to "
        "update the config and re-trigger. In Cursor chat (project setup), the agent asks these questions "
        "interactively and writes the answers to config before the first full automation run.",
    )

    story.append(
        Preformatted(
            "  // 07_AI_System/project_config.json\n"
            "  {\n"
            "    \"chiller_type\": \"air_cooled\",\n"
            "    \"chw_system\": {\n"
            "      \"type\": \"primary_secondary\",\n"
            "      \"pump_head_primary_m\": 25,\n"
            "      \"pump_head_secondary_m\": 35\n"
            "    }\n"
            "  }\n"
            "\n"
            "  // OR — variable primary:\n"
            "  {\n"
            "    \"chw_system\": {\n"
            "      \"type\": \"variable_primary\",\n"
            "      \"pump_head_m\": 40\n"
            "    }\n"
            "  }",
            s["code"],
        )
    )

    h2(story, s, "Pump sizing from chiller flow (KCS example)")
    story.append(
        Preformatted(
            "  4 chillers selected @ 400 kW, flow_ls = 17.0 each (from catalogue)\n"
            "         |\n"
            "         v\n"
            "  total_chw_flow_ls = 4 x 17.0 = 68.0 l/s\n"
            "         |\n"
            "         v  USER: primary_secondary, primary head=25 m, secondary head=35 m\n"
            "  Primary pumps:   select from chw_pump.json where flow>=68 l/s, head>=25 m\n"
            "  Secondary pumps: select from chw_pump.json where flow>=68 l/s, head>=35 m\n"
            "         |\n"
            "         v\n"
            "  SCHEDULE OF CHILLED WATER PUMPS — primary + secondary rows\n",
            s["code"],
        )
    )

    h2(story, s, "Arrangement comparison")
    tbl(
        story,
        s,
        ["", "Primary–secondary", "Variable primary"],
        [
            ["Pump sets", "Primary pumps (chiller loop) + secondary pumps (building loop)", "Primary / plant pumps only"],
            ["Flow basis", "Total chiller flow (l/s) for both sets", "Total chiller flow (l/s)"],
            ["Head input", "pump_head_primary_m + pump_head_secondary_m", "pump_head_m"],
            ["Typical use", "Large central plant, decoupled loops", "Modern variable-flow plant"],
            ["Schedule rows", "PP-01… (primary) + SP-01… (secondary)", "CHWP-01… (primary)"],
        ],
        [3.5 * cm, 5.5 * cm, 5.5 * cm],
    )

    h2(story, s, "Step-by-step")
    tbl(
        story,
        s,
        ["Step", "Action"],
        [
            ["1", "Complete chiller selection — record flow_ls per chiller and total_chw_flow_ls."],
            ["2", "Read project_config chw_system — if missing, ask user Q1 + Q2 and stop."],
            ["3", "Primary–secondary: size primary pumps (flow + primary head) and secondary pumps (flow + secondary head)."],
            ["4", "Variable primary: size primary pumps only (flow + pump_head_m)."],
            ["5", "Pick smallest catalogue pump where flow &ge; total_chw_flow_ls and head &ge; user value."],
            ["6", "Write pump rows to SCHEDULE OF CHILLED WATER PUMPS with duty point and motor data."],
        ],
        [1.0 * cm, 15.5 * cm],
    )

    story.append(
        Preformatted(
            '  // catalogues/chw_pump.json (abbreviated)\n'
            '  {\n'
            '    "category": "chw_pump",\n'
            '    "schedule_name": "SCHEDULE OF CHILLED WATER PUMPS",\n'
            '    "models": [{\n'
            '      "model_id": "CHWP-80-40",\n'
            '      "flow_ls": 80,\n'
            '      "head_m": 40,\n'
            '      "motor_kw": 15,\n'
            '      "schedule_map": {\n'
            '        "FLOW (L/S)": "flow_ls",\n'
            '        "HEAD (M)": "head_m",\n'
            '        "MOTOR (kW)": "motor_kw"\n'
            '      }\n'
            '    }]\n'
            '  }',
            s["code"],
        )
    )

    # 10. Smoke extraction & make-up fans
    h1(story, s, "10. Smoke Extraction & Make-Up Fan Selection")
    body(
        story,
        s,
        "Smoke fan sizing uses the Revit schedule <b>M-SMOKE EXTRACTION CALCULATIONS</b> "
        "(Single Zone Smoke Extraction Calculations). Each row is a Space in a smoke zone. "
        "Group rows by smoke zone (Col I, e.g. <b>GF-01</b>), sum the airflow columns, then "
        "select fans from the GENERIC equipment catalogues after the user confirms fan quantity "
        "and static pressure.",
    )

    story.append(
        Preformatted(
            "  Schedule: M-SMOKE EXTRACTION CALCULATIONS\n"
            "  Smoke zone GF-01\n"
            "    |-- CORRIDOR      Smoke Extraction=355   Make-up Air=284\n"
            "    |-- CORRIDOR-1    Smoke Extraction=795   Make-up Air=636\n"
            "    |-- ...           (all spaces in zone)\n"
            "         |\n"
            "         v  SUM (schedule grand totals)\n"
            "    Smoke Extraction (Col G) = 3,793 l/s\n"
            "    Make-up Air      (Col H) = 3,034 l/s\n"
            "         |\n"
            "         v  USER: 2 SMEF @ 500 Pa, 2 SMAF @ 400 Pa\n"
            "    SMEF duty each = 3793 / 2 = 1,896 l/s @ 500 Pa\n"
            "    SMAF duty each = 3034 / 2 = 1,517 l/s @ 400 Pa\n"
            "         |\n"
            "         v  SELECT from GENERIC catalogues\n"
            "    SMEF NO. + SMAF NO. -> smoke fan schedules\n",
            s["code"],
        )
    )

    h2(story, s, "Questions the AI agent asks the user (per smoke zone)")
    tbl(
        story,
        s,
        ["#", "Question", "Example answer (GF-01)"],
        [
            ["1", "How many <b>smoke extraction fans (SMEF)</b> serve this zone?", "2"],
            ["2", "Suggested <b>static pressure (Pa)</b> for each smoke extraction fan?", "500 Pa"],
            ["3", "How many <b>smoke make-up air fans (SMAF)</b> serve this zone?", "2"],
            ["4", "Suggested <b>static pressure (Pa)</b> for each make-up air fan?", "400 Pa"],
        ],
        [0.8 * cm, 9.2 * cm, 6.5 * cm],
    )

    body(
        story,
        s,
        "The agent repeats Q1–Q4 for every smoke zone in the schedule (GF-01, GF-02 …). "
        "If answers are not in <b>project_config.json</b>, the agent lists pending questions "
        "and stops until the engineer updates config and re-triggers.",
    )

    h2(story, s, "Catalogue location (GENERIC folder)")
    body(
        story,
        s,
        "Smoke fan JSON catalogues are stored in the project GENERIC equipment folder:",
    )
    story.append(
        Preformatted(
            "  D:\\Recovered Data\\18-Claude Results\\01-Claude Cowork\\\n"
            "    01_MEP AI Automation System\\07_EQUIPMENT_CATALOGUES\\GENERIC\\\n"
            "      smoke_extraction_fan.json    -> SMEF selection\n"
            "      smoke_makeup_fan.json        -> SMAF selection\n"
            "      ventilation_fan.json         -> EXF selection",
            s["code"],
        )
    )

    h2(story, s, "Selection formula")
    story.append(
        Preformatted(
            "  # Per smoke zone (e.g. GF-01):\n"
            "  total_smoke_ls = sum(Col G 'Smoke Extraction')   # 3793\n"
            "  total_makeup_ls = sum(Col H 'Make-up Air')       # 3034\n"
            "\n"
            "  smef_flow_each = total_smoke_ls / smef_count\n"
            "  smaf_flow_each = total_makeup_ls / smaf_count\n"
            "\n"
            "  # Pick from GENERIC catalogue:\n"
            "  SMEF: airflow_ls >= smef_flow_each AND static_pa >= user_smef_pa\n"
            "  SMAF: airflow_ls >= smaf_flow_each AND static_pa >= user_smaf_pa",
            s["code"],
        )
    )

    h2(story, s, "Schedule mapping (GF-01 example)")
    tbl(
        story,
        s,
        ["Calc schedule field", "Col", "GF-01 total", "Target schedule"],
        [
            ["Smoke zone", "I", "GF-01", "—"],
            ["Smoke Extraction", "G", "3,793 l/s", "SCHEDULE OF SMOKE EXTRACTION FANS"],
            ["Make-up Air", "H", "3,034 l/s", "SCHEDULE OF SMOKE MAKE UP FANS"],
            ["SMEF NO.", "J", "(assigned after selection)", "Col J in calc schedule + SMEF schedule"],
            ["SMAF NO.", "K", "(assigned after selection)", "Col K in calc schedule + SMAF schedule"],
        ],
        [4.0 * cm, 1.5 * cm, 3.5 * cm, 6.5 * cm],
    )

    story.append(
        Preformatted(
            "  // project_config.json — smoke fans (per zone)\n"
            "  {\n"
            "    \"catalogue_root\": \"D:\\\\...\\\\07_EQUIPMENT_CATALOGUES\\\\GENERIC\",\n"
            "    \"smoke_fans\": {\n"
            "      \"GF-01\": {\n"
            "        \"smef_count\": 2, \"smef_static_pa\": 500,\n"
            "        \"smaf_count\": 2, \"smaf_static_pa\": 400\n"
            "      }\n"
            "    }\n"
            "  }",
            s["code"],
        )
    )

    h2(story, s, "Step-by-step for every smoke zone")
    tbl(
        story,
        s,
        ["Step", "Action"],
        [
            ["1", "Read M-SMOKE EXTRACTION CALCULATIONS schedule via pyRevit / Schedule API."],
            ["2", "Group rows by smoke zone (Col I). Sum Col G and Col H per zone."],
            ["3", "Ask user: SMEF count + static pressure; SMAF count + static pressure (per zone)."],
            ["4", "Calculate per-fan duty: total ÷ fan count for SMEF and SMAF separately."],
            ["5", "Select models from GENERIC/smoke_extraction_fan.json and smoke_makeup_fan.json."],
            ["6", "Write SMEF NO. / SMAF NO. to calc schedule Col J/K and equipment schedules."],
            ["7", "Repeat for all smoke zones in the model."],
        ],
        [1.0 * cm, 15.5 * cm],
    )

    # 11. Ventilation fans (EXF)
    h1(story, s, "11. Ventilation Fan Selection (EXF)")
    body(
        story,
        s,
        "General ventilation fans are sized from the Revit schedule "
        "<b>M-VENTILATION CALCULATIONS</b> (Single Zone Ventilation Calculation, ASHRAE 62.1-2013). "
        "Each fan tag in Col A (e.g. <b>EXF-04</b>) links to one or more Spaces. The required "
        "airflow is taken from <b>Extract air from the zone</b> (Col K). Before catalogue selection, "
        "the agent asks the user for the <b>E.S.P (External Static Pressure, Pa)</b>.",
    )

    story.append(
        Preformatted(
            "  Schedule: M-VENTILATION CALCULATIONS\n"
            "  Fan tag EXF-04\n"
            "    |-- GF-010  CLINICAL WASTE AND STORE\n"
            "    |       Calculated Exhaust Air (Col I) = 80 l/s\n"
            "    |       Extract air from the zone (Col K) = 80 l/s  <- sizing value\n"
            "         |\n"
            "         v  USER: E.S.P = 150 Pa\n"
            "  Select from GENERIC catalogue: capacity >= 80 l/s, esp >= 150 Pa\n"
            "         |\n"
            "         v\n"
            "  SCHEDULE OF VENTILATION FANS: EXF-04, CAPACITY=82 l/s, E.S.P=150 Pa\n",
            s["code"],
        )
    )

    h2(story, s, "Question the AI agent asks the user")
    tbl(
        story,
        s,
        ["#", "Question", "Example (EXF-04)"],
        [
            [
                "1",
                "Suggested <b>E.S.P (Pa)</b> for this ventilation fan?",
                "150 Pa",
            ],
        ],
        [0.8 * cm, 10.2 * cm, 5.5 * cm],
    )

    body(
        story,
        s,
        "The agent asks Q1 for each fan tag (EXF-01, EXF-04 …) or accepts a project-wide default "
        "in <b>project_config.json</b>. If E.S.P is missing, the agent stops and flags "
        "<b>pending_user_input</b> before catalogue lookup.",
    )

    h2(story, s, "Calc schedule to equipment schedule mapping (EXF-04)")
    tbl(
        story,
        s,
        ["M-VENTILATION CALCULATIONS", "Col", "Value", "SCHEDULE OF VENTILATION FANS"],
        [
            ["M-VENTILATION/FAN NO.", "A", "EXF-04", "UNIT NO."],
            ["Room Name", "D", "CLINICAL WASTE AND STORE", "AREA SERVED"],
            ["Extract air from the zone", "K", "80 l/s", "CAPACITY (L/S)"],
            ["(user input)", "—", "150 Pa", "E.S.P (Pa)"],
            ["Catalogue model", "—", "selected", "DRIVE, RPM, kW, V, PH, HZ"],
        ],
        [4.5 * cm, 1.2 * cm, 3.3 * cm, 5.5 * cm],
    )

    body(
        story,
        s,
        "If multiple Spaces share one EXF tag, <b>sum Col K</b> across those rows before selection. "
        "Pick the smallest GENERIC catalogue model where "
        "<b>capacity_ls &ge; required flow</b> and <b>esp_pa &ge; user E.S.P</b>.",
    )

    story.append(
        Preformatted(
            "  # Per fan tag:\n"
            "  required_ls = sum(Col K 'Extract air from the zone')  # 80\n"
            "  esp_pa = user_input_or_config                        # 150\n"
            "\n"
            "  # GENERIC/ventilation_fan.json\n"
            "  pick model where capacity_ls >= required_ls AND esp_pa >= esp_pa\n"
            "\n"
            "  // project_config.json\n"
            "  {\n"
            "    \"ventilation_fans\": {\n"
            "      \"default_esp_pa\": 150,\n"
            "      \"EXF-04\": {\"esp_pa\": 150}\n"
            "    }\n"
            "  }",
            s["code"],
        )
    )

    h2(story, s, "Step-by-step for every EXF row")
    tbl(
        story,
        s,
        ["Step", "Action"],
        [
            ["1", "Read M-VENTILATION CALCULATIONS schedule via pyRevit / Schedule API."],
            ["2", "Group rows by M-VENTILATION/FAN NO. (Col A). Sum Col K per fan tag."],
            ["3", "Ask user for E.S.P (Pa) — per fan or project default in config."],
            ["4", "Select model from GENERIC/ventilation_fan.json (flow + E.S.P)."],
            ["5", "Write to SCHEDULE OF VENTILATION FANS — match UNIT NO. to fan tag."],
            ["6", "Repeat for all EXF / RT-EXF rows in the ventilation fan schedule."],
        ],
        [1.0 * cm, 15.5 * cm],
    )

    # 12. PI-VAV boxes
    h1(story, s, "12. PI-VAV Box Schedule Fill (Highlighted Cells Only)")
    body(
        story,
        s,
        "The Revit schedule "
        "<b>SCHEDULE OF PRESSURE INDEPENDENT VARIABLE AIR VOLUME (VAV) BOXES</b> "
        "already lists size tags (VAV-04 … VAV-18) with quantities. "
        "The automation job is to <b>fill only columns C–J</b> — not UNIT NO. (A), QTY. (B), or REMARKS (K).",
    )

    story.append(
        Preformatted(
            "  Schedule: SCHEDULE OF PRESSURE INDEPENDENT VARIABLE AIR VOLUME (VAV) BOXES\n"
            "  Existing rows (from Revit export):\n"
            "    VAV-04  QTY=24   -> fill C–J from vav_size_table.json\n"
            "    VAV-06  QTY=7    -> fill C–J\n"
            "    ... VAV-18 QTY=14\n"
            "         |\n"
            "         v\n"
            "  write_fields per row:\n"
            "    FLOW RATE (L/S) - MAX / MIN, INLET DIA. (MM), PRESSURE DROP (Pa),\n"
            "    MAX DBA, V, PH, HZ\n",
            s["code"],
        )
    )

    h2(story, s, "Columns written vs preserved")
    tbl(
        story,
        s,
        ["Column", "Field", "Action"],
        [
            ["A", "UNIT NO.", "Read from Revit — do not overwrite"],
            ["B", "QTY.", "Read from Revit — do not overwrite"],
            ["C", "FLOW RATE (L/S) - MAX", "Write from size table"],
            ["D", "FLOW RATE (L/S) - MIN", "Write from size table"],
            ["E", "INLET DIA. (MM)", "Write from size table"],
            ["F", "PRESSURE DROP (Pa)", "Write from size table"],
            ["G", "MAX DBA", "Write from size table"],
            ["H", "V", "Write from size table"],
            ["I", "PH", "Write from size table"],
            ["J", "HZ", "Write from size table"],
            ["K", "REMARKS", "Do not overwrite"],
        ],
        [1.5 * cm, 5.5 * cm, 9.5 * cm],
    )

    h2(story, s, "KCS example — eight size rows")
    tbl(
        story,
        s,
        ["UNIT NO.", "QTY.", "MAX (l/s)", "MIN (l/s)", "INLET (mm)"],
        [
            ["VAV-04", "24", "118", "30", "100"],
            ["VAV-06", "7", "185", "35", "125"],
            ["VAV-08", "3", "250", "35", "150"],
            ["VAV-10", "33", "472", "50", "200"],
            ["VAV-12", "110", "755", "78", "250"],
            ["VAV-14", "102", "1090", "113", "300"],
            ["VAV-16", "33", "1463", "158", "350"],
            ["VAV-18", "14", "1930", "208", "400"],
        ],
        [2.5 * cm, 1.5 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm],
    )

    body(
        story,
        s,
        "All eight rows share <b>100 Pa</b> pressure drop, <b>24 dBA</b> max, and "
        "<b>230 V / 1 PH / 60 Hz</b> electrical data (TROX TVE series). "
        "Catalogue reference: <b>07_AI_System/vav_size_table.json</b> and "
        "<b>GENERIC/VAV_vendor_catalogue.json</b>.",
    )

    h2(story, s, "Step-by-step for every VAV row")
    tbl(
        story,
        s,
        ["Step", "Action"],
        [
            ["1", "Read VAV schedule via pyRevit / Schedule API — export UNIT NO. + QTY. per row."],
            ["2", "Pass rows as vav_schedule_rows in equipment_input.json."],
            ["3", "select_equipment.py calls fill_vav_schedule() — lookup size by UNIT NO."],
            ["4", "Write write_fields (cols C–J) to equipment_selections.json vav_boxes[]."],
            ["5", "Apply script updates only highlighted cells — match row by UNIT NO."],
        ],
        [1.0 * cm, 15.5 * cm],
    )

    story.append(
        Preformatted(
            "  // equipment_input.json (from Revit export)\n"
            "  \"vav_schedule_rows\": [\n"
            "    {\"unit_no\": \"VAV-04\", \"qty\": 24},\n"
            "    {\"unit_no\": \"VAV-06\", \"qty\": 7},\n"
            "    ...\n"
            "  ]\n"
            "\n"
            "  // equipment_selections.json (output)\n"
            "  \"vav_boxes\": [{\n"
            "    \"schedule\": \"SCHEDULE OF PRESSURE INDEPENDENT VARIABLE AIR VOLUME (VAV) BOXES\",\n"
            "    \"unit_no\": \"VAV-04\",\n"
            "    \"qty\": 24,\n"
            "    \"write_fields\": {\n"
            "      \"FLOW RATE (L/S) - MAX\": 118,\n"
            "      \"FLOW RATE (L/S) - MIN\": 30,\n"
            "      ...\n"
            "    },\n"
            "    \"do_not_write\": [\"UNIT NO.\", \"QTY.\", \"REMARKS\"]\n"
            "  }]",
            s["code"],
        )
    )

    # 13. Other equipment
    h1(story, s, "13. Other Equipment Categories (Later Phases)")
    bul(story, s, "<b>Pressurisation pumps</b> — define grouping key, sum parameters, select from catalogue, update schedule row.")
    bul(story, s, "<b>Match</b> total kW or l/s to catalogue: pick smallest model where capacity &ge; required &times; safety factor (e.g. 1.05).")
    bul(story, s, "<b>Assign</b> unit tags already in the schedule; do not create new family instances in v1.")
    bul(story, s, "<b>Flag</b> zones with zero spaces or unmatched loads for engineer review.")

    # 14. Cursor Automation setup
    h1(story, s, "14. How to Set Up the Cursor Automation")
    tbl(
        story,
        s,
        ["Setting", "Recommended value"],
        [
            ["Name", "MEP — HVAC Equipment Selection after IES Import"],
            ["Trigger", "Incoming webhook (URL copied after save)"],
            ["Repo", "This project git repo with catalogues/ and scripts/"],
            ["Tools", "Git checkout only (no Revit MCP in cloud automation)"],
            ["Instructions (prompt)", "See box below"],
        ],
        [4.5 * cm, 12 * cm],
    )

    h2(story, s, "Automation prompt (paste into Instructions)")
    story.append(
        Preformatted(
            "When triggered:\n"
            "1. Read equipment_input.json (spaces + ventilation schedule data).\n"
            "2. AHU: group by M-AHU NO.; sum IES_AirFlowRate + IES_Cooling_Load; ahu_recirc.json.\n"
            "3. FCU: group by M-FCU NO.; sum IES params (1 or N spaces); fcu_chw.json.\n"
            "4. FAHU: group ventilation schedule by M-FAHU NO.; sum Col R + Col S; fahu_chw.json.\n"
            "5. Chiller: sum cooling_kw; chiller_count = ceil(total / max kW).\n"
            "6. CHW pumps: total_flow_ls = sum(selected chiller flow_ls).\n"
            "   Read project_config chw_system. If missing, ASK USER:\n"
            "     Q1: primary_secondary or variable_primary?\n"
            "     Q2: suggested pump head(s) in metres for that arrangement.\n"
            "   Stop and flag pending_user_input if config incomplete.\n"
            "   Else select pumps from chw_pump.json (flow + head).\n"
            "7. Smoke fans: read M-SMOKE EXTRACTION CALCULATIONS; group by smoke zone.\n"
            "   Sum Col G (Smoke Extraction) + Col H (Make-up Air) per zone.\n"
            "   If project_config smoke_fans missing, ASK USER per zone:\n"
            "     Q1-Q2: SMEF count + static pressure (Pa)\n"
            "     Q3-Q4: SMAF count + static pressure (Pa)\n"
            "   duty_each = zone_total / fan_count\n"
            "   Select from 07_EQUIPMENT_CATALOGUES/GENERIC/ folder.\n"
            "8. Ventilation fans: read M-VENTILATION CALCULATIONS; group by Col A fan tag.\n"
            "   required_ls = sum(Col K 'Extract air from the zone') per tag.\n"
            "   If E.S.P not in project_config, ASK USER: suggested E.S.P (Pa)?\n"
            "   Select from GENERIC/ventilation_fan.json (capacity + E.S.P).\n"
            "9. VAV boxes: read SCHEDULE OF PRESSURE INDEPENDENT VARIABLE AIR VOLUME (VAV) BOXES.\n"
            "   Export UNIT NO. + QTY. per row as vav_schedule_rows.\n"
            "   Fill cols C–J only from vav_size_table.json — do NOT overwrite A, B, or K.\n"
            "10. Write equipment_selections.json — all equipment rows.\n"
            "11. Summarise plant kW, chillers, pumps, smoke zones, EXF fans, VAV rows, flags.\n"
            "12. Do not modify Revit directly — output JSON only.",
            s["code"],
        )
    )

    body(
        story,
        s,
        "Open <b>Cursor &rarr; Automations &rarr; New</b>, choose <b>Webhook</b> trigger, connect your repo, "
        "paste the prompt, save, then copy the webhook URL into the pyRevit IES import hook.",
    )

    # 15. pyRevit hook
    h1(story, s, "15. pyRevit Hook (End of IES Load Import)")
    body(
        story,
        s,
        "After IES Load Import, export Space IES data, FAHU ventilation schedule, "
        "smoke calculations, general ventilation calculations, and VAV schedule rows before calling the webhook:",
    )
    story.append(
        Preformatted(
            "# --- export loads + ventilation schedule + trigger ---\n"
            "import json, urllib.request\n"
            "spaces = [...]   # M-AHU NO., M-FCU NO., IES_AirFlowRate, IES_Cooling_Load\n"
            "\n"
            "# Read M-VENTILATION CALCULATIONS -FAHU NO. via Schedule API\n"
            "fahu_groups = []\n"
            "for fahu_no in unique_fahu_tags:\n"
            "    rows = filter_schedule_rows(sched, M-FAHU NO.=fahu_no)\n"
            "    fahu_groups.append({\n"
            "        \"fahu\": fahu_no,                        # e.g. FAHU-03\n"
            "        \"ahu\": rows[0][\"M-AHU NO.\"],           # e.g. AHU-03\n"
            "        \"calculated_exhaust_air\": sum(r[\"Calculated Exhaust Air\"] for r in rows),\n"
            "        \"calculated_ea\": sum(r[\"Calculated EA\"] for r in rows),\n"
            "        \"space_count\": len(rows),\n"
            "    })\n"
            "\n"
            "# Read M-SMOKE EXTRACTION CALCULATIONS via Schedule API\n"
            "smoke_zones = []\n"
            "for zone_id in unique_smoke_zones:\n"
            "    rows = filter_schedule_rows(smoke_sched, zone=zone_id)\n"
            "    smoke_zones.append({\n"
            "        \"zone\": zone_id,              # e.g. GF-01\n"
            "        \"smoke_extraction_ls\": sum(r[\"Smoke Extraction\"] for r in rows),\n"
            "        \"makeup_air_ls\": sum(r[\"Make-up Air\"] for r in rows),\n"
            "        \"space_count\": len(rows),\n"
            "    })\n"
            "\n"
            "# Read M-VENTILATION CALCULATIONS (general EXF fans)\n"
            "vent_fans = []\n"
            "for fan_no in unique_exf_tags:\n"
            "    rows = filter_schedule_rows(vent_sched, fan_no=fan_no)\n"
            "    vent_fans.append({\n"
            "        \"fan_no\": fan_no,                    # e.g. EXF-04\n"
            "        \"extract_air_ls\": sum(r[\"Extract air from the zone\"] for r in rows),\n"
            "        \"calculated_exhaust_ls\": sum(r[\"Calculated Exhaust Air\"] for r in rows),\n"
            "        \"space_count\": len(rows),\n"
            "    })\n"
            "\n"
            "# Read VAV schedule — UNIT NO. + QTY. only (cols A–B)\n"
            "vav_rows = []\n"
            "for row in read_schedule(\"SCHEDULE OF PRESSURE INDEPENDENT VARIABLE AIR VOLUME (VAV) BOXES\"):\n"
            "    vav_rows.append({\n"
            "        \"unit_no\": row[\"UNIT NO.\"],     # e.g. VAV-04\n"
            "        \"qty\": row[\"QTY.\"],             # e.g. 24\n"
            "    })\n"
            "\n"
            "payload = {\n"
            "    \"project\": doc.Title,\n"
            "    \"spaces\": spaces,\n"
            "    \"fahu_ventilation\": fahu_groups,\n"
            "    \"smoke_zones\": smoke_zones,\n"
            "    \"ventilation_fans\": vent_fans,\n"
            "    \"vav_schedule_rows\": vav_rows,\n"
            "    \"smoke_schedule\": \"M-SMOKE EXTRACTION CALCULATIONS\",\n"
            "    \"ventilation_calc_schedule\": \"M-VENTILATION CALCULATIONS\",\n"
            "    \"catalogue_root\": r\"D:\\...\\07_EQUIPMENT_CATALOGUES\\GENERIC\",\n"
            "    \"chiller_type\": \"air_cooled\",       # from project_config.json\n"
            "    \"chw_system\": {                       # agent asks if missing\n"
            "        \"type\": \"primary_secondary\",\n"
            "        \"pump_head_primary_m\": 25,\n"
            "        \"pump_head_secondary_m\": 35\n"
            "    },\n"
            "    \"ventilation_schedule\": \"M-VENTILATION CALCULATIONS -FAHU NO.\",\n"
            "}\n"
            "json.dump(payload, open(out_path, \"w\"), indent=2)\n"
            "urllib.request.urlopen(WEBHOOK_URL, data=open(out_path,\"rb\"), timeout=30)",
            s["code"],
        )
    )
    body(
        story,
        s,
        "Store <b>WEBHOOK_URL</b> in a project config JSON under <b>07_AI_System/</b> — same pattern as your P253 folder structure.",
    )

    # 16. Apply to schedules
    h1(story, s, "16. Updating All Equipment Schedules")
    body(
        story,
        s,
        "The apply script reads equipment_selections.json and updates all schedule types:",
    )
    bul(story, s, "<b>AHU / FCU / FAHU / Chiller / CHW pumps:</b> as defined in Sections 5–9.")
    bul(story, s, "<b>SMEF:</b> SCHEDULE OF SMOKE EXTRACTION FANS — flow = zone total ÷ fan count; static pressure from user input.")
    bul(story, s, "<b>SMAF:</b> SCHEDULE OF SMOKE MAKE UP FANS — same logic for make-up air total.")
    bul(story, s, "Write SMEF NO. / SMAF NO. back to M-SMOKE EXTRACTION CALCULATIONS Col J/K.")
    bul(story, s, "<b>EXF:</b> SCHEDULE OF VENTILATION FANS — CAPACITY (L/S) from Col K; E.S.P (Pa) from user input.")
    bul(story, s, "<b>VAV:</b> SCHEDULE OF PRESSURE INDEPENDENT VARIABLE AIR VOLUME (VAV) BOXES — cols C–J only; match UNIT NO.; preserve QTY. and REMARKS.")
    bul(story, s, "Log every row to Desktop\\Equipment_Selection_Log.txt for QA.")

    body(
        story,
        s,
        "For interactive debugging in Cursor chat (not automation), use <b>Revit MCP</b> to read Space parameters "
        "and verify schedule values — but keep production runs on the webhook + pyRevit path.",
    )

    # 17. Human in the loop
    h1(story, s, "17. Human-in-the-Loop (Recommended)")
    tbl(
        story,
        s,
        ["Gate", "Who approves"],
        [
            ["Ventilation fan E.S.P (Pa)", "Engineer confirms E.S.P per EXF tag or project default"],
            ["Smoke fan count + static pressure", "Engineer confirms SMEF/SMAF qty and Pa per zone"],
            ["CHW system + pump head", "Engineer confirms arrangement and head before pump step runs"],
            ["Catalogue JSON changes", "Principal / spec owner"],
            ["Chiller type + catalogue", "Principal confirms air-cooled vs water-cooled"],
            ["First run on a new project", "Engineer reviews equipment_selections.json"],
            ["Issued schedules (IFC/DD)", "Principal stamp before sheet issue"],
        ],
        [8 * cm, 8.5 * cm],
    )

    # 18. Implementation order
    h1(story, s, "18. Minimal Build Order (4 Weeks)")
    tbl(
        story,
        s,
        ["Step", "Deliverable", "Time"],
        [
            ["1", "Catalogues: HVAC equipment + GENERIC smoke fan JSON files", "Day 1–3"],
            ["2", "select_equipment.py — AHU, FCU, FAHU, chiller, CHW pump paths", "Day 3–8"],
            ["3", "select_equipment.py — smoke zones + ventilation EXF (E.S.P gate)", "Day 8–11"],
            ["4", "select_equipment.py — VAV schedule fill (cols C–J only)", "Day 11–12"],
            ["5", "project_config schema + agent Q&A for CHW, smoke + EXF E.S.P", "Day 12–13"],
            ["6", "pyRevit hook — export all calc schedules + VAV rows + inputs", "Day 13–15"],
            ["7", "Cursor Automation + apply script (all schedules)", "Day 15–19"],
            ["8", "Extend to pressurisation pumps", "Week 4"],
        ],
        [1.2 * cm, 11.3 * cm, 4 * cm],
    )

    # 19. Related work
    h1(story, s, "19. Builds on Your Existing Tools")
    bul(story, s, "<b>IES Load Import</b> — populates IES_Cooling_Load and IES_AirFlowRate on each Space.")
    bul(story, s, "<b>M-AHU NO.</b> on Spaces — links each room to its AHU zone (must match System Browser zone name).")
    bul(story, s, "<b>M-FCU NO.</b> on Spaces — links each room to its FCU; multiple Spaces may share one tag.")
    bul(story, s, "<b>M-FAHU NO.</b> + ventilation schedule — ASHRAE 62.1 calc drives FAHU sizing (not IES cooling/airflow).")
    bul(story, s, "<b>M-VENTILATION CALCULATIONS -FAHU NO.</b> — existing schedule with Calculated Exhaust Air and Calculated EA per Space.")
    bul(story, s, "<b>M-SMOKE EXTRACTION CALCULATIONS</b> — existing schedule; Col G/H totals drive SMEF/SMAF selection.")
    bul(story, s, "<b>M-VENTILATION CALCULATIONS</b> — Col K (Extract air from the zone) drives EXF fan capacity.")
    bul(story, s, "<b>SCHEDULE OF PRESSURE INDEPENDENT VARIABLE AIR VOLUME (VAV) BOXES</b> — UNIT NO. + QTY. from model; cols C–J from vav_size_table.json.")
    bul(story, s, "<b>07_AI_System/vav_size_table.json</b> — master PI-VAV size data for schedule fill.")
    bul(story, s, "<b>07_EQUIPMENT_CATALOGUES/GENERIC</b> — ventilation_fan.json alongside smoke fan catalogues.")
    bul(story, s, "<b>project_state.json</b> — extend with equipment[] array for orchestrator compatibility.")
    bul(story, s, "<b>MEP AI Orchestrator</b> — add this chain as Phase 2 mechanical vertical slice.")

    story.append(Spacer(1, 0.8 * cm))
    story.append(
        Paragraph(
            "Envero Engineering Consultancy &nbsp;|&nbsp; MEP AI Automation System &nbsp;|&nbsp; "
            "Confidential working draft",
            s["foot"],
        )
    )

    doc.build(story)
    print(f"Written: {OUTPUT}")


if __name__ == "__main__":
    build_pdf()
