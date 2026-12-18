import io
import os
import zipfile

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import ai
from parser import insert_docstrings, parse_python

app = FastAPI(title="AI Documentation Generator")
FRONTEND = os.path.join(os.path.dirname(__file__), "..", "frontend")
MAX_FUNCS_PER_FILE = 25  # keeps free API tiers happy
MAX_UPLOAD_MB = 5


async def collect_py_files(uploads):
    """Accept .py files and/or .zip archives. Returns {filename: source}."""
    found = {}
    for up in uploads:
        data = await up.read()
        if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
           continue
        if up.filename.endswith(".zip"):
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                for n in z.namelist():
                    if n.endswith(".py") and "__pycache__" not in n and "venv" not in n:
                        found[n] = z.read(n).decode("utf-8", "ignore")
        elif up.filename.endswith(".py"):
            found[up.filename] = data.decode("utf-8", "ignore")
    return found


@app.post("/api/generate")
async def generate(files: list[UploadFile] = File(...)):
    sources = await collect_py_files(files)
    if not sources:
        return {"error": "No Python files found. Upload .py files or a .zip."}

    modules = {os.path.splitext(os.path.basename(n))[0] for n in sources}
    results, summary, routes, edges = [], [], [], []

    for name, src in sources.items():
        try:
            funcs, imports = parse_python(src)
        except SyntaxError as e:
            results.append({"file": name, "error": f"Syntax error: {e}"})
            continue

        docs = {}
        for f in [f for f in funcs if not f["has_doc"]][:MAX_FUNCS_PER_FILE]:
            docs[f["name"]] = ai.describe_function(f["code"])

        stem = os.path.splitext(os.path.basename(name))[0]
        edges += [(stem, m) for m in imports if m in modules and m != stem]
        routes += [f"{f['route'][0]} {f['route'][1]}  ({name}: {f['name']})"
                   for f in funcs if f["route"]]
        summary.append(f"File {name}: " + ", ".join(
            f"{f['name']} - {docs.get(f['name'], 'documented')}" for f in funcs))
        results.append({
            "file": name,
            "functions": [{"name": f["name"], "doc": docs.get(f["name"], "(already documented)")}
                          for f in funcs],
            "documented_source": insert_docstrings(src, docs),
        })

    mermaid = "graph LR\n" + "\n".join(
        f"  {a} --> {b}" for a, b in sorted(set(edges))) if edges else \
        "graph LR\n  " + "\n  ".join(sorted(modules))

    return {
        "files": results,
        "readme": ai.write_readme("\n".join(summary)),
        "api_docs": ai.write_api_docs("\n".join(routes)),
        "mermaid": mermaid,
    }


@app.get("/")
def home():
    return FileResponse(os.path.join(FRONTEND, "index.html"))


app.mount("/static", StaticFiles(directory=FRONTEND), name="static")
