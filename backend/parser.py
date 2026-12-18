"""Reads Python source and pulls out functions, routes and imports."""
import ast

ROUTE_METHODS = {"get", "post", "put", "delete", "patch"}


def parse_python(source: str):
    """Return (functions, imports). Each function is a dict."""
    tree = ast.parse(source)
    lines = source.splitlines()
    functions, imports = [], []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports += [a.name.split(".")[0] for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append(node.module.split(".")[0])
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            route = None
            for d in node.decorator_list:
                if (isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute)
                        and d.func.attr in ROUTE_METHODS and d.args
                        and isinstance(d.args[0], ast.Constant)):
                    route = (d.func.attr.upper(), d.args[0].value)
            functions.append({
                "name": node.name,
                "node": node,
                "code": "\n".join(lines[node.lineno - 1: node.end_lineno]),
                "has_doc": ast.get_docstring(node) is not None,
                "route": route,
            })
    return functions, sorted(set(imports))


def insert_docstrings(source: str, docs: dict) -> str:
    """docs maps function name -> docstring text. Skips documented functions."""
    functions, _ = parse_python(source)
    lines = source.splitlines()
    targets = [f for f in functions if f["name"] in docs and not f["has_doc"]]
    # go bottom-up so earlier line numbers stay valid
    for f in sorted(targets, key=lambda f: f["node"].lineno, reverse=True):
        first = f["node"].body[0]
        if first.lineno == f["node"].lineno:  # one-line function, skip
            continue
        indent = " " * first.col_offset
        text = docs[f["name"]].strip().replace('"""', "'''")
        lines.insert(first.lineno - 1, f'{indent}"""{text}"""')
    return "\n".join(lines) + "\n"
