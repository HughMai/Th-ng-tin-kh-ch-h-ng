"""Graphify full-build assembly: merge fragments -> cluster -> report + viz.

Run with the host python interpreter (the one registered in .graphify_python)
so that to_json/to_html/report file writes persist on the host filesystem.
"""
import sys, json, subprocess
from pathlib import Path

ROOT = Path(r"C:\Users\mth97\Enki")
OUT = ROOT / "graphify-out"

# ---- 1. Load all fragments ----
fragments = []
for f in sorted(OUT.glob(".graphify_chunk_*.json")):
    fragments.append(json.loads(f.read_text(encoding="utf-8")))
ast = json.loads((OUT / ".graphify_ast.json").read_text(encoding="utf-8"))
fragments.append(ast)
print(f"[assemble] loaded {len(fragments)} fragments "
      f"({sum(len(x.get('nodes',[])) for x in fragments)} nodes pre-merge)")

detection = json.loads((OUT / ".graphify_detect.json").read_text(encoding="utf-8"))

# ---- 2. Build merged graph (dedup on) ----
from graphify.build import build as _build
G = _build(fragments, directed=False, dedup=True, root=str(ROOT))
print(f"[assemble] merged graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

# ---- 3. Cluster ----
from graphify.cluster import cluster, score_all, label_communities_by_hub
communities = cluster(G)
cohesion = score_all(G, communities)
print(f"[assemble] communities: {len(communities)} "
      f"(sizes: top5={sorted((len(v) for v in communities.values()), reverse=True)[:5]})")

# labels: none saved -> deterministic hub labels for all
labels = {}
missing = {cid: members for cid, members in communities.items() if cid not in labels}
if missing:
    labels.update(label_communities_by_hub(G, missing))

# ---- 4. Analyze ----
from graphify.analyze import god_nodes, surprising_connections, suggest_questions
gods = god_nodes(G)
surprises = surprising_connections(G, communities)
questions = suggest_questions(G, communities, labels)
print(f"[assemble] gods={len(gods)} surprises={len(surprises)} questions={len(questions)}")

# ---- 5. Report ----
try:
    commit = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], cwd=str(ROOT),
        capture_output=True, text=True, timeout=10,
    ).stdout.strip()
except Exception:
    commit = None

from graphify.report import load_learning_for_report, generate
learning = load_learning_for_report(str(OUT / "graph.json"))
report_md = generate(
    G, communities, cohesion, labels, gods, surprises, detection,
    {"input": 0, "output": 0}, str(ROOT),
    suggested_questions=questions,
    built_at_commit=commit,
    learning=learning,
)
(OUT / "GRAPH_REPORT.md").write_text(report_md, encoding="utf-8")
# persist labels so re-runs stay stable
labels_json = json.dumps(
    {str(k): v for k, v in sorted(labels.items())}, ensure_ascii=False, indent=2
) + "\n"
(OUT / ".graphify_labels.json").write_text(labels_json, encoding="utf-8")
print(f"[assemble] wrote GRAPH_REPORT.md ({len(report_md)} chars)")

# ---- 6. graph.json + graph.html ----
from graphify.export import to_json, to_html
json_written = to_json(G, communities, str(OUT / "graph.json"), force=True, built_at_commit=commit)
print(f"[assemble] graph.json written={json_written}")
try:
    to_html(G, communities, str(OUT / "graph.html"), community_labels=labels or None)
    print("[assemble] wrote graph.html")
except ValueError as e:
    print(f"[assemble] graph.html skipped: {e}")

print("[assemble] DONE")
