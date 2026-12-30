"""Build the profile panels with pixel-profile's own font, Mono palette, card and mascot.

Run from the profile repo root:
    python tools/build_panels.py --generator ../pixel-profile
Does not change banner.svg, status.svg, divider.svg or footer.svg.
status_live.svg is an animated-background copy of status.svg.
"""
import argparse, os, random, re, sys, zlib

ap = argparse.ArgumentParser()
ap.add_argument("--generator", default="../pixel-profile")
ap.add_argument("--out", default="assets")
args = ap.parse_args()
sys.path.insert(0, os.path.abspath(args.generator))
import pixel_profile as pp

pp.apply_theme("mono")
pp.CHARACTER = "robot"
pp.OUT = args.out
W = 1200


def text(s, x, y, px=3, color=None, right=1136):
    s = s.upper()
    missing = set(s) - set(pp.FONT)
    assert not missing, f"no glyph for {missing} in {s!r}"
    assert x + pp.text_width(s, px) <= right, f"too wide: {s!r}"
    return f'<path d="{pp.text_path(s, x, y, px)}" fill="{color or pp.CREAM}"/>'


def backdrop(w, h, seed):
    """The banner's sky, animated: twinkling stars, drifting clouds, falling petals."""
    rng = random.Random(seed)
    clip, bands = pp.sky(w, h, 24)
    n = max(8, w * h // 14000)
    clouds = "".join(pp.cloud(-200, y, 7, 70 + 15 * i, 20 + 28 * i, w + 400)
                     for i, y in enumerate(range(100, h - 40, 230)))
    return (f'<defs>{clip}</defs><g clip-path="url(#frame)">{bands}'
            f'{clouds}<g opacity="0.45">{pp.stars(rng, n, w, h)}'
            f'{pp.petals(rng, max(3, h // 60), w, h, drift=(-h // 2, h + 80))}</g></g>'
            f'<rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="23" fill="none" '
            f'stroke="{pp.CARD_LINE}" stroke-width="3"/>')


def title_bar(title):
    return ("".join(f'<rect x="{48 + 22 * i}" y="38" width="14" height="14" rx="4" fill="{c}"/>'
                    for i, c in enumerate((pp.PINK, pp.YELLOW, pp.MINT)))
            + text(title, (W - pp.text_width(title, 2)) // 2, 38, 2, pp.MUTED)
            + f'<rect x="0" y="72" width="1200" height="2" fill="{pp.CARD_LINE}"/>')


def card(name, title, height, body, label):
    pp.write(name, pp.svg(W, height, backdrop(W, height, zlib.crc32(name.encode())) + title_bar(title) + body, label))


def live_status():
    """Copy of status.svg with its flat card swapped for the animated sky."""
    with open(os.path.join(args.out, "status.svg"), encoding="utf-8") as f:
        src = f.read()
    src, n = re.subn(r'<rect x="24" y="16" width="1152"[^>]*filter="url\(#sh\)"/>',
                     lambda m: backdrop(W, 500, 5), src)
    assert n == 1, "status.svg card not found"
    src = src.replace('<rect x="24" y="72" width="1152" height="2"', '<rect x="0" y="72" width="1200" height="2"')
    pp.write("status_live.svg", src)


def box(x, y, w, h):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{pp.PANEL}" '
            f'stroke="{pp.CARD_LINE}" stroke-width="2"/>')


def flow(y, label, steps):
    """A labelled row of pipeline boxes joined by pixel arrows."""
    out = [text(label, 64, y + 17, 2, pp.MUTED)]
    x = 190
    for i, s in enumerate(steps):
        if i:
            out.append(text(">", x + 8, y + 17, 2, pp.MUTED))
            x += 26
        w = pp.text_width(s, 2) + 28
        assert x + w <= 1152, f"flow too wide: {steps}"
        out.append(box(x, y, w, 48) + text(s, x + 14, y + 17, 2, right=1152))
        x += w
    return "".join(out)


def chips(y, labels, x=64):
    out = []
    for i, lab in enumerate(labels):
        c, w = pp.chip(x, y, lab, pp.CHIP_COLORS[i % len(pp.CHIP_COLORS)])
        assert x + w <= 1136, f"chips too wide: {labels}"
        out.append(c)
        x += w + 10
    return "".join(out)


def blink(x, y):
    return (f'<rect x="{x}" y="{y}" width="12" height="12" fill="{pp.MINT}"><animate attributeName="opacity" '
            'values="1;0.2" dur="1.2s" calcMode="discrete" repeatCount="indefinite"/></rect>')


def project(name, title, heading, subtitle, badge, about, flows, points, tags):
    b = text(heading, 64, 104, 7)
    bw = pp.text_width(badge, 2) + 28
    b += pp.chip(1136 - bw, 110, badge, pp.PINK)[0]
    b += text(subtitle, 64, 172, 3, pp.CYAN)
    y = 218
    for line in about:
        b += text(line, 64, y, 3, pp.LAVENDER)
        y += 34
    y += 14
    for label, steps in flows:
        b += flow(y, label, steps)
        y += 62
    y += 18
    for p in points:
        b += text(">", 64, y, 3, pp.MUTED) + text(p, 94, y)
        y += 36
    y += 14
    b += chips(y, tags)
    y += 58
    b += f'<rect x="0" y="{y}" width="1200" height="2" fill="{pp.CARD_LINE}"/>'
    b += blink(64, y + 25) + text("OPEN REPOSITORY >", 90, y + 21, 3, pp.MINT)
    card(name, title, y + 92, b, f"{heading}: {subtitle}. {' '.join(about)} Open repository.")


# ------------------------------------------------------------------ engineer
about = ["I TURN DATA INTO PREDICTIVE MODELS AND BUILD",
         "SYSTEMS AROUND THEM: FROM EXPLORATION AND",
         "EVALUATION TO RETRIEVAL, KNOWLEDGE GRAPHS",
         "AND BACKEND APIS."]
b = text("AI ENGINEER", 64, 104, 7)
b += text("DATA SCIENCE / MACHINE LEARNING / GENAI", 64, 172, 3, pp.CYAN)
b += "".join(text(l, 64, 220 + 34 * i, 3, pp.LAVENDER) for i, l in enumerate(about))
b += box(904, 104, 232, 232) + pp.mascot(940, 140, 10, bob=5, blink_dur="3.4s")
b += flow(378, "SCOPE", ["DATA", "MODELS", "RETRIEVAL", "SYSTEMS"])
card("engineer.svg", "01 // THE_ENGINEER", 470, b, "AI Engineer. " + " ".join(about))

# ------------------------------------------------------------------ projects
project("kronos.svg", "02 // PROJECT_DB :: 01", "KRONOS",
        "MULTI-AGENT DOCUMENT INTELLIGENCE SYSTEM", "FLAGSHIP",
        ["TURNS PDF DOCUMENTS INTO A KNOWLEDGE GRAPH AND A",
         "VECTOR INDEX, THEN ANSWERS QUESTIONS WITH CITATIONS."],
        [("INGEST", ["PDF", "EXTRACT", "RECONCILE", "CODEX", "NEO4J + QDRANT"]),
         ("ASK", ["QUESTION", "HYBRID RETRIEVAL", "CITED ANSWER"])],
        ["PAGE-COUNT TIERS WITH PER-PAGE OCR FALLBACK",
         "CONTRADICTION CHECKS ON CLAIMS BETWEEN SOURCES",
         "FASTAPI CHAT ENDPOINT WITH MULTI-TURN SESSIONS"],
        ["PYTHON", "LLM APIS", "NEO4J", "QDRANT", "FASTAPI", "DOCKER"])

project("pararag.svg", "02 // PROJECT_DB :: 02", "PARARAG",
        "PARALLEL AND DISTRIBUTED RETRIEVAL", "SYSTEMS",
        ["PDF RETRIEVAL BUILT WITHOUT A RAG FRAMEWORK:",
         "PARALLEL INGESTION, SHARDED SEARCH OVER TCP."],
        [("INGEST", ["PDFS", "PROCESS POOL", "CHUNKS", "TCP SHARDS"]),
         ("ASK", ["QUERY", "FAN-OUT", "MERGE TOP-K", "LLM (OPTIONAL)"])],
        ["TF-IDF RANKING ACROSS INDEPENDENT SHARD PROCESSES",
         "LENGTH-PREFIXED JSON PROTOCOL AND FAULT RECOVERY",
         "SCOPE: LOCALHOST ONLY, NO REPLICATION OR STORAGE"],
        ["PYTHON", "MULTIPROCESSING", "TCP", "TF-IDF", "GROQ"])

project("prospecting.svg", "02 // PROJECT_DB :: 03", "LEAD SCORING",
        "AI-POWERED PROSPECTING OPTIMIZATION", "ACADEMIC",
        ["GRADUATION PROJECT, ISAMM 2024-2025. A PROTOTYPE",
         "PAIRING LEAD SCORING WITH A KNOWLEDGE ASSISTANT."],
        [("SCORE", ["LEADS", "FEATURES", "XGBOOST", "CALIBRATE", "HOT / WARM / COLD"]),
         ("ASSIST", ["QUESTION", "EMBED", "VECTOR SEARCH", "LLM ANSWER"])],
        ["CALIBRATED PROBABILITIES AND THRESHOLD TUNING",
         "MINILM EMBEDDINGS OVER A Q&A KNOWLEDGE BASE",
         "STREAMLIT INTERFACE FOR SCORING AND QUESTIONS"],
        ["PYTHON", "PANDAS", "SCIKIT-LEARN", "XGBOOST", "STREAMLIT"])

# ------------------------------------------------------------------ skill tree
domains = [
    ("DATA SCIENCE", ["DATA ANALYSIS", "DATA PREPROCESSING", "FEATURE ENGINEERING", "STATISTICAL MODELING"]),
    ("MACHINE LEARNING", ["CLASSIFICATION", "REGRESSION", "MODEL EVALUATION", "PROBABILITY CALIBRATION"]),
    ("GENERATIVE AI", ["LLM APPLICATIONS", "RAG AND EMBEDDINGS", "INFORMATION RETRIEVAL", "KNOWLEDGE GRAPHS"]),
    ("AI ENGINEERING", ["MULTI-AGENT SYSTEMS", "DATA PIPELINES", "BACKEND APIS", "PARALLEL PROCESSING"]),
]
b = ""
for i, (head, items) in enumerate(domains):
    x, y = 64 + (i % 2) * 544, 100 + (i // 2) * 236
    b += box(x, y, 528, 216) + text(head, x + 24, y + 22, 3, pp.CYAN)
    b += f'<rect x="{x + 24}" y="{y + 56}" width="480" height="2" fill="{pp.CARD_LINE}"/>'
    for j, item in enumerate(items):
        b += text(">", x + 24, y + 76 + 34 * j, 3, pp.MUTED) + text(item, x + 54, y + 76 + 34 * j, right=x + 512)
b += text("TOOLBOX", 64, 582, 2, pp.MUTED)
b += chips(606, ["PYTHON", "SQL", "PANDAS", "NUMPY", "SCIKIT-LEARN", "XGBOOST", "LIGHTGBM"])
b += chips(648, ["FASTAPI", "STREAMLIT", "SQLALCHEMY", "NEO4J", "QDRANT", "DOCKER", "GIT"])
card("domains.svg", "03 // SKILL_TREE", 736, b,
     "Technical domains. " + " ".join(f"{h}: {', '.join(i)}." for h, i in domains))

# ------------------------------------------------------------------ mission
b = text("CURRENT MISSION", 64, 104, 5)
b += text("BUILDING AN AI ENGINEERING PORTFOLIO", 64, 164, 3, pp.LAVENDER)
b += text("OPEN TO", 64, 216, 2, pp.MUTED)
for i, s in enumerate(["AI / ML INTERNSHIPS: TUNISIA AND INTERNATIONAL", "PAID REMOTE AI OPPORTUNITIES"]):
    b += blink(64, 246 + 36 * i + 4) + text(s, 92, 246 + 36 * i, 3, pp.MINT)
card("mission.svg", "04 // MISSION.LOG", 362, b,
     "Current mission: building an AI engineering portfolio. Open to AI and ML internships in Tunisia "
     "and internationally, and paid remote AI opportunities.")

# ------------------------------------------------------------------ contact buttons
for label in ("GITHUB", "LINKEDIN", "EMAIL"):
    w = pp.text_width(label, 5)
    body = (backdrop(400, 112, len(label))
            + text(label, (400 - w) // 2, 38, 5, right=400) + text(">", 350, 45, 3, pp.MUTED, right=400))
    pp.write(f"contact_{label.lower()}.svg", pp.svg(400, 112, body, label))

live_status()
