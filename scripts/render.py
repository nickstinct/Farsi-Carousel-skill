#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Python Wrapper & CLI for Tabaghe Carousel Renderer
-------------------------------------------------
Finds suitable Node.js runtime and Playwright modules across multiple environments
(standard PATH, Codex runtimes, custom directories) and triggers slide rendering.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path


def find_node_executable():
    # 1. Standard PATH
    node_in_path = shutil.which("node")
    if node_in_path:
        return node_in_path

    # 2. Check known Codex or local locations
    candidates = [
        "/home/nick/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node",
        "/home/nick/.local/share/vicinae/node/v22.23.1/node",
        "/usr/lib/chatgpt/resources/cua_node/bin/node",
        "/usr/local/bin/node",
        "/usr/bin/node"
    ]
    for c in candidates:
        if os.path.exists(c) and os.access(c, os.X_OK):
            return c
    return None


def get_node_env():
    env = os.environ.copy()
    candidate_node_paths = [
        "/home/nick/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules",
        "/usr/lib/chatgpt/resources/cua_node/lib/node_modules",
        os.path.join(os.getcwd(), "node_modules")
    ]
    existing = env.get("NODE_PATH", "")
    paths = [p for p in candidate_node_paths if os.path.exists(p)]
    if existing:
        paths.append(existing)
    env["NODE_PATH"] = ":".join(paths)
    return env


def run_render(html_path: str, output_dir: str, scale: int = 2):
    node_bin = find_node_executable()
    if not node_bin:
        print("[خطا] محیط Node.js یافت نشد. لطفاً Node.js را نصب کنید یا مسیر آن را مشخص نمایید.", file=sys.stderr)
        sys.exit(1)

    script_path = Path(__file__).parent / "render.js"
    cmd = [node_bin, str(script_path), html_path, output_dir, f"--scale={scale}"]

    env = get_node_env()
    print(f"اجرای رندر با Node ({node_bin})...")
    result = subprocess.run(cmd, env=env)
    return result.returncode


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("استفاده: python3 render.py <ورودی.html> <پوشه_خروجی> [--scale=1|2]")
        sys.exit(1)

    html_file = sys.argv[1]
    out_dir = sys.argv[2]
    scale_factor = 2
    for arg in sys.argv[3:]:
        if arg.startswith("--scale="):
            scale_factor = int(arg.split("=")[1])

    code = run_render(html_file, out_dir, scale=scale_factor)
    sys.exit(code)
