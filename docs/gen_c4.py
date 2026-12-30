"""
Generates the C4 level 3 (Component) diagram of the project as SVG, top to bottom.
Every component is a real .py module; every relation is a real import or call.

    python gen_c4.py            # writes c4-components.svg
"""
from pathlib import Path
from html import escape

W, H = 1600, 1520

# paleta C4 (Simon Brown)
PERSON   = ("#08427b", "#052e56", "#ffffff")
EXTSYS   = ("#999999", "#6b6b6b", "#ffffff")
COMP     = ("#85bbf0", "#5d99c6", "#0b2e4f")
COMP_HI  = ("#438dd5", "#2e6295", "#ffffff")   # caminho quente
STORE    = ("#b3b3b3", "#8a8a8a", "#20242a")

svg = []
def add(s): svg.append(s)

def wrap(text, width):
    out, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if len(t) > width and line:
            out.append(line); line = w
        else:
            line = t
    if line: out.append(line)
    return out

def box(x, y, w, h, name, meta, desc, kind=COMP, rx=4):
    fill, stroke, ink = kind
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
    cx = x + w / 2
    ty = y + 30
    add(f'<text x="{cx}" y="{ty}" text-anchor="middle" font-family="Ubuntu Sans Mono, monospace" '
        f'font-size="19" font-weight="700" fill="{ink}">{escape(name)}</text>')
    ty += 22
    add(f'<text x="{cx}" y="{ty}" text-anchor="middle" font-family="Ubuntu Sans, sans-serif" '
        f'font-size="13.5" fill="{ink}" opacity=".8">{escape(meta)}</text>')
    ty += 21
    for ln in wrap(desc, int(w / 6.6)):
        add(f'<text x="{cx}" y="{ty}" text-anchor="middle" font-family="Ubuntu Sans, sans-serif" '
            f'font-size="13.5" fill="{ink}" opacity=".92">{escape(ln)}</text>')
        ty += 17

def person(x, y, w, h, name, meta, desc):
    fill, stroke, ink = PERSON
    add(f'<circle cx="{x+w/2}" cy="{y-20}" r="21" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
    box(x, y, w, h, name, meta, desc, PERSON, rx=4)

def boundary(x, y, w, h, label, sub):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" '
        f'stroke="#5d7186" stroke-width="1.6" stroke-dasharray="9 7"/>')
    add(f'<text x="{x+w-16}" y="{y+26}" text-anchor="end" font-family="Ubuntu Sans, sans-serif" '
        f'font-size="17" font-weight="700" fill="#41556a">{escape(label)}</text>')
    add(f'<text x="{x+w-16}" y="{y+46}" text-anchor="end" font-family="Ubuntu Sans, sans-serif" '
        f'font-size="13.5" fill="#5d7186">{escape(sub)}</text>')

def path(pts, label="", dashed=False, lx=None, ly=None, anchor="middle"):
    d = "M " + " L ".join(f"{px} {py}" for px, py in pts)
    da = ' stroke-dasharray="7 6"' if dashed else ""
    add(f'<path d="{d}" fill="none" stroke="#67788c" stroke-width="1.8"{da} marker-end="url(#ah)"/>')
    if label:
        if lx is None:
            i = len(pts) // 2
            lx, ly = (pts[i-1][0] + pts[i][0]) / 2, (pts[i-1][1] + pts[i][1]) / 2 - 8
        for i, ln in enumerate(label.split("|")):
            yy = ly + i * 16
            add(f'<text x="{lx}" y="{yy}" text-anchor="{anchor}" font-family="Ubuntu Sans, sans-serif" '
                f'font-size="13" fill="#41556a" paint-order="stroke" stroke="#f7f9fb" stroke-width="5" '
                f'stroke-linejoin="round">{escape(ln)}</text>')

# ───────────────────────── canvas ─────────────────────────
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
add('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
    'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#67788c"/></marker></defs>')
add(f'<rect width="{W}" height="{H}" fill="#f7f9fb"/>')

add('<text x="40" y="58" font-family="Ubuntu Sans, sans-serif" font-size="15" font-weight="700" '
    'letter-spacing="2.5" fill="#7a8ca0">C4 · LEVEL 3 — COMPONENT</text>')
add('<text x="40" y="98" font-family="Ubuntu Sans, sans-serif" font-size="34" font-weight="700" '
    'fill="#16222f">RAG over markdown notes — components and real relations</text>')
add('<text x="40" y="126" font-family="Ubuntu Sans, sans-serif" font-size="16" fill="#5d7186">'
    'Every component is a Python module in the repository; every arrow is an import or call that exists in the code.</text>')

# ── pessoas / sistemas externos ──
person(55, 200, 235, 108, "User", "[Person]", "Asks questions about the notes and runs ingestion.")
box(345, 200, 300, 108, "Claude Code / Desktop", "[External system: MCP client]",
    "Already an LLM: calls the tool and synthesizes the answer.", EXTSYS)

# ── boundary do container ──
boundary(30, 352, 1285, 730, "rag-pgvector-mcp", "[Container: Python 3.12 · single process]")

R1 = 400; HB = 132
box(55,   R1, 220, HB, "ingest.py", "[Component]",
    "find_notes() · chunk() — sliding window; rebuilds the table with TRUNCATE + INSERT.")
box(300,  R1, 220, HB, "mcp_server.py", "[Component: MCP stdio]",
    "search_vault() · ask_vault() · _trace() — exposes the RAG as a tool.", COMP_HI)
box(545,  R1, 220, HB, "api.py", "[Component: FastAPI]",
    "POST /ask → {answer, sources}.", COMP_HI)
box(830,  R1, 220, HB, "eval.py", "[Component]",
    "eval_retrieval() recall@k and MRR · eval_judge() groundedness.")
box(1070, R1, 220, HB, "metrics.py", "[Component]",
    "pctl() — p50/p95, tokens and cost from the traces.")

R2 = 590
box(405, R2, 250, HB, "generate.py", "[Component]",
    "ask() · build_context() · _gen_claude() — grounds the answer in the chunks.", COMP_HI)

R3 = 760
box(405, R3, 250, HB, "search.py", "[Component]",
    "search(query, k) — ORDER BY embedding <=> q LIMIT k.", COMP_HI)

R4 = 930
box(290, R4, 220, HB, "embed.py", "[Component: fastembed/ONNX]",
    "embed_passage() · embed_query() — multilingual MiniLM, 384 dims.")
box(590, R4, 220, HB, "db.py", "[Component: psycopg]",
    "connect() · ensure_schema() — register_vector, DDL and HNSW index.")

# ── armazenamentos e sistema externo pago ──
RX = 1160
box(55,   RX, 220, 108, "Notes folder", "[External system: .md files]", "Any folder of markdown notes.", EXTSYS)
box(590,  RX, 220, 108, "PostgreSQL", "[Container: Docker + pgvector]", "chunks table · vector(384) · HNSW.", STORE)
box(830,  RX, 220, 108, "golden.jsonl", "[Storage: file]", "Labeled questions.", STORE)
box(1070, RX, 220, 108, "logs/traces.jsonl", "[Storage: append-only]", "One JSON line per call.", STORE)
box(1350, R2, 220, HB, "API Anthropic", "[External system: paid]",
    "claude-haiku-4-5 — the only step with a per-token cost.", EXTSYS)

add('<text x="400" y="1200" font-family="Ubuntu Sans, sans-serif" font-size="14" fill="#5d7186" '
    'text-anchor="middle" font-style="italic">embed.py has no external dependency:</text>')
add('<text x="400" y="1219" font-family="Ubuntu Sans, sans-serif" font-size="14" fill="#5d7186" '
    'text-anchor="middle" font-style="italic">the model runs inside the process.</text>')

# ───────────────────────── relações ─────────────────────────
# corredores livres: y=561 (r1/r2) · y=741 (r2/r3) · y=911 (r3/r4) · x<280 e 665<x<825

# pessoas / cliente
path([(290,254),(345,254)], "asks", lx=317, ly=246)
path([(172,308),(172,400)], "runs ingestion|[CLI]", lx=182, ly=338, anchor="start")
path([(258,308),(258,336),(655,336),(655,400)], "POST /ask [HTTP]", lx=690, ly=330, anchor="start")
path([(495,308),(495,400)], "calls the tool|[stdio · JSON-RPC]", lx=506, ly=372, anchor="start")

# interfaces → núcleo
path([(460,532),(460,590)], "full RAG", lx=470, ly=566, anchor="start")
path([(600,532),(600,590)], "delegates", lx=610, ly=566, anchor="start")
path([(350,532),(350,741),(430,741),(430,760)], "pure retrieval · no LLM cost|(never reaches the LLM)", lx=340, ly=690, anchor="end")

# núcleo
path([(530,722),(530,760)], "top-k", lx=540, ly=746, anchor="start")
path([(470,892),(470,915),(400,915),(400,930)], "embed_query()", lx=392, ly=926, anchor="end")
path([(590,892),(590,920),(700,920),(700,930)], "1 query, no join", lx=712, ly=916, anchor="start")
path([(655,640),(1350,640)], "prompt + chunks [HTTPS]", lx=1000, ly=632)

# ingestão (offline)
path([(165,532),(165,990),(290,990)], "embed_passage()", lx=176, ly=982, anchor="start")
path([(215,532),(215,900),(640,900),(640,930)], "INSERT", lx=632, ly=893, anchor="end")
path([(110,532),(110,1160)], "reads utf-8", lx=121, ly=1120, anchor="start")

# persistência
path([(700,1062),(700,1160)], "<=> cosine|[SQL/TCP]", lx=712, ly=1105, anchor="start")

# avaliação
path([(830,466),(770,466),(770,672),(655,672)], "--judge", lx=760, ly=600, anchor="end")
path([(880,532),(880,826),(655,826)], "recall@k · MRR", lx=892, ly=760, anchor="start")
path([(950,532),(950,1160)], "reads the golden set", lx=962, ly=1016, anchor="start")

# observabilidade
path([(1180,532),(1180,1160)], "reads the traces", lx=1192, ly=1120, anchor="start")
path([(310,532),(310,566),(1120,566),(1120,1160)], "writes 1 line per call [append]",
     lx=1132, ly=884, anchor="end", dashed=True)

# ───────────────────────── legenda ─────────────────────────
LY = 1300
add(f'<line x1="40" y1="{LY-26}" x2="{W-40}" y2="{LY-26}" stroke="#d5dde5" stroke-width="1.5"/>')
leg = [("Person", PERSON), ("Component (.py module)", COMP), ("Hot query path", COMP_HI),
       ("External system", EXTSYS), ("Storage", STORE)]
lx = 44
for nome, k in leg:
    add(f'<rect x="{lx}" y="{LY}" width="26" height="18" rx="3" fill="{k[0]}" stroke="{k[1]}" stroke-width="1.4"/>')
    add(f'<text x="{lx+34}" y="{LY+14}" font-family="Ubuntu Sans, sans-serif" font-size="14.5" '
        f'fill="#41556a">{escape(nome)}</text>')
    lx += 38 + len(nome) * 8.3
add(f'<line x1="{lx+6}" y1="{LY+9}" x2="{lx+40}" y2="{LY+9}" stroke="#67788c" stroke-width="1.8" '
    f'stroke-dasharray="7 6"/>')
add(f'<text x="{lx+48}" y="{LY+14}" font-family="Ubuntu Sans, sans-serif" font-size="14.5" '
    f'fill="#41556a">Instrumentation (outside the answer path)</text>')
add(f'<text x="{W-40}" y="{LY+54}" text-anchor="end" font-family="Ubuntu Sans Mono, monospace" '
    f'font-size="13" fill="#7a8ca0">rag-pgvector-mcp</text>')
add('</svg>')

Path("c4-components.svg").write_text("\n".join(svg), encoding="utf-8")
print("svg written:", len("\n".join(svg)), "bytes")
