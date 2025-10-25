#!/usr/bin/env python3
import json
import os
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / 'src'
DIST = ROOT / 'dist'

LAYOUT_PATH = SRC / 'templates' / 'layout.html'
PAGE_HOME = SRC / 'pages' / 'home.html'
ROUTES_PATH = ROOT / 'routes.json'


def render_layout(layout_str: str, title: str, content: str) -> str:
    return (
        layout_str
        .replace('{{ title }}', title)
        .replace('{{ content }}', content)
    )


def resolve_output_path(route: str) -> Path:
    # Map "/" to index.html; other routes to route/index.html for folder-style URLs
    if route == '/' or route == '':
        return DIST / 'index.html'
    # Trim leading slash
    clean = route[1:] if route.startswith('/') else route
    # If it looks like a file (has an extension), output directly; else as folder/index.html
    if '.' in os.path.basename(clean):
        return DIST / clean
    return DIST / clean / 'index.html'


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def main() -> None:
    DIST.mkdir(parents=True, exist_ok=True)

    with open(LAYOUT_PATH, 'r', encoding='utf-8') as f:
        layout_html = f.read()

    with open(PAGE_HOME, 'r', encoding='utf-8') as f:
        home_html = f.read()

    with open(ROUTES_PATH, 'r', encoding='utf-8') as f:
        routes = json.load(f)

    # Simple route mapping: currently support only home; can extend later
    generated = 0
    for route, meta in routes.items():
        title = meta.get('title', 'Untitled')
        if route == '/':
            content = home_html
        else:
            # Placeholder content for unknown routes
            content = f"<section><h1 style='margin:0 0 16px 0;'>미구현 페이지</h1><p>경로: {route}</p></section>"

        final_html = render_layout(layout_html, title, content)
        out_path = resolve_output_path(route)
        ensure_parent(out_path)
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(final_html)
        generated += 1

    # Copy public assets if any
    public_dir = ROOT / 'public'
    if public_dir.exists():
        for root, dirs, files in os.walk(public_dir):
            for file in files:
                src_path = Path(root) / file
                rel = src_path.relative_to(public_dir)
                dst_path = DIST / rel
                ensure_parent(dst_path)
                with open(src_path, 'rb') as rf, open(dst_path, 'wb') as wf:
                    wf.write(rf.read())

    print(f"Generated {generated} page(s) into {DIST}")


if __name__ == '__main__':
    main()
