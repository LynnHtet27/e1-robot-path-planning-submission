"""【教員用】学生配布用のフォルダと ZIP を作る（F-1 の build_student_package.py を B-1 向けに書き直したもの）

- **許可リスト方式**：下の ALLOWLIST に書いたファイルだけをコピーする。それ以外（solutions/（参照実装・誤りの例）、
  scripts/（教員用）、docs/（教員用文書）、CLAUDE.md、教科書のコード textbook/、仮想環境、キャッシュ、results/、dist/ など）は含まれない。
- シンボリックリンクや、プロジェクトの外を指すパスはコピーしない（エラーにする）。
- Notebook は配布用のコピーで、実行結果・実行カウント・教員用のメタデータを消す（教員用の Notebook は変更しない）。
- 学生用の .gitignore は、このスクリプトの中の STUDENT_GITIGNORE から作る（教員用の .gitignore はコピーしない）。
- 作成後に、学生実装課題が未実装のままであること、参照実装（solutions/、あれば）と教科書のコードが混ざっていないことを確かめる。
- ZIP は、中のファイルの日時を固定して作る（同じ内容なら同じ SHA-256 になる）。
- 既存の配布物は上書きしない（--force を付けたときだけ作り直す）。

出力（既定。dist/ は Git 管理外）:
    dist/b1-rubiks-cube-starter/              学生配布用フォルダ（ZIP の中身）
    dist/b1-rubiks-cube-starter.zip           LMS 配布用 ZIP（中に b1-rubiks-cube-starter/ フォルダが 1 つ）
    dist/b1-rubiks-cube-starter.sha256        ZIP の SHA-256
    dist/b1-rubiks-cube-starter_manifest.txt  ファイル一覧（容量と SHA-256）

使い方（b1-rubiks-cube-solving ディレクトリで。標準ライブラリだけで動く）:
    python3 scripts/build_student_package.py
    python3 scripts/build_student_package.py --force               # 既存の配布物を作り直す
    python3 scripts/build_student_package.py --output-dir <dir>    # 別の場所に作る（テスト用）
"""

import argparse
import ast
import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
PACKAGE_NAME = "b1-rubiks-cube-starter"
NOTEBOOK_NAME = "B1_rubiks_cube_starter.ipynb"
STUB = 'raise NotImplementedError("学生実装課題")'
STUDENT_FUNCTIONS = ["is_solved", "state_key", "successors", "reconstruct_path", "bfs",
                     "depth_limited_dfs", "bidirectional_bfs", "count_states_by_depth"]

ALLOWLIST = [
    "README.md",
    "TASKS.md",
    "requirements.txt",
    NOTEBOOK_NAME,
    # 教員提供コード
    "cube.py",
    "visualization.py",
    "search_common.py",
    "benchmark.py",
    "checker.py",
    "state_space.py",
    "starter.py",
    # 学生実装用のひな形
    "search.py",
    "advanced_search.py",
    # テスト用スクランブルとテスト
    "data/README.md",
    "data/scramble_cases.json",
    "tests/test_cube.py",
    "tests/test_search.py",
    "tests/test_benchmark.py",
]

STUDENT_GITIGNORE = """\
# Python
__pycache__/
*.py[cod]
# 仮想環境（GitHub に上げない）
.venv/
venv/
# Jupyter・エディタ・OS
.ipynb_checkpoints/
.vscode/
.idea/
.DS_Store
Thumbs.db
# 実験結果（大きな結果を commit しない。発表に使う小さな表は別の場所に保存する）
results/
"""

FORBIDDEN_WORDS = ("/home/", "/mnt/", "C:\\Users", "solutions/", "reference_", "student_mistakes",
                   "build_notebook", "run_reference_check", "b1_generator", "FixedQueue", "fixed_queue")
ZIP_DATE = (2026, 1, 1, 0, 0, 0)


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def checked_source(rel_path):
    """許可リストのパスを確かめて、コピー元の Path を返す（リンクやプロジェクト外は拒否）"""
    path = PROJECT_DIR / rel_path
    if path.is_symlink():
        raise SystemExit(f"シンボリックリンクはコピーしません: {rel_path}")
    if not path.is_file():
        raise SystemExit(f"許可リストのファイルがありません: {rel_path}")
    if PROJECT_DIR.resolve() not in path.resolve().parents:
        raise SystemExit(f"プロジェクトの外を指しています: {rel_path}")
    return path


def clean_notebook(data):
    """配布用 Notebook：実行結果・実行カウント・教員用メタデータを消す"""
    nb = json.loads(data.decode("utf-8"))
    for cell in nb["cells"]:
        cell["metadata"] = {}
        if cell["cell_type"] == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
    nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                      "language_info": {"name": "python"}}
    return (json.dumps(nb, ensure_ascii=False, indent=1) + "\n").encode("utf-8")


def function_bodies(source):
    """Python のソースから、関数名 → 本体（docstring を除いた文の並び）の dict を作る"""
    tree = ast.parse(source)
    bodies = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant):
                body = body[1:]
            bodies[node.name] = [ast.unparse(stmt) for stmt in body]
    return bodies


def collect_files():
    """配布するファイルを {パス: 内容（bytes）} で集める"""
    files = {}
    for rel_path in ALLOWLIST:
        if rel_path.startswith(("solutions/", "scripts/", "docs/", "textbook/", "dist/")):
            raise SystemExit(f"配布しないフォルダのファイルが許可リストにあります: {rel_path}")
        data = checked_source(rel_path).read_bytes()
        files[rel_path] = clean_notebook(data) if rel_path == NOTEBOOK_NAME else data
    files[".gitignore"] = STUDENT_GITIGNORE.encode("utf-8")
    return files


def verify(files):
    """配布物の内容を確かめる。問題があればエラーにする。確かめた参照実装の関数の数を返す。"""
    nb = json.loads(files[NOTEBOOK_NAME].decode("utf-8"))
    for cell in nb["cells"]:
        if cell["cell_type"] == "code" and (cell["outputs"] or cell["execution_count"] is not None):
            raise SystemExit("Notebook に実行結果が残っています")
    search_src = files["search.py"].decode("utf-8")
    bodies = function_bodies(search_src)
    for name in STUDENT_FUNCTIONS:
        body = bodies.get(name)
        if body is None or len(body) != 1 or body[0] != ast.unparse(ast.parse(STUB).body[0]):
            raise SystemExit(f"search.py の {name} が未実装の状態（TODO と {STUB} だけ）になっていません")
    for name, body in function_bodies(files["advanced_search.py"].decode("utf-8")).items():
        if len(body) != 1 or not body[0].startswith("raise NotImplementedError"):
            raise SystemExit(f"advanced_search.py の {name} が未実装の状態になっていません")
    all_text = "\n".join(b.decode("utf-8") for b in files.values())
    for word in FORBIDDEN_WORDS:
        if word in all_text:
            raise SystemExit(f"配布物に教員環境の情報、または配布しないものの名前が含まれています: {word}")
    reference = PROJECT_DIR / "solutions" / "search.py"
    if not reference.exists():
        return 0
    ref_bodies = function_bodies(reference.read_text(encoding="utf-8"))
    py_bodies = {}
    for path, data in files.items():
        if path.endswith(".py"):
            for name, body in function_bodies(data.decode("utf-8")).items():
                py_bodies[(path, name)] = body
    nb_code = "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")
    for name in STUDENT_FUNCTIONS:
        ref = ref_bodies[name]
        for (path, other), body in py_bodies.items():
            if body == ref:
                raise SystemExit(f"参照実装（{name}）と同じ関数が配布物にあります: {path} の {other}")
        # 参照実装の 3 行以上の連続した部分が、Notebook や .py の中にそのままあれば止める
        for i in range(len(ref) - 2):
            chunk = "\n".join(ref[i:i + 3])
            if len(chunk) > 60 and (chunk in nb_code or chunk in all_text):
                raise SystemExit(f"参照実装（{name}）の一部が配布物に含まれています")
    return len(STUDENT_FUNCTIONS)


def write_package(files, package_dir):
    if package_dir.exists():
        shutil.rmtree(package_dir)
    for rel_path, data in files.items():
        dest = package_dir / rel_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description="学生配布用のフォルダと ZIP を作る（教員用）")
    parser.add_argument("--output-dir", default=str(PROJECT_DIR / "dist"), help="出力先（既定：dist/）")
    parser.add_argument("--force", action="store_true", help="既存の配布物を作り直す")
    args = parser.parse_args()

    out_dir = Path(args.output_dir)
    package_dir = out_dir / PACKAGE_NAME
    zip_path = out_dir / f"{PACKAGE_NAME}.zip"
    sha_path = out_dir / f"{PACKAGE_NAME}.sha256"
    manifest_path = out_dir / f"{PACKAGE_NAME}_manifest.txt"
    existing = [p for p in (package_dir, zip_path, sha_path, manifest_path) if p.exists()]
    if existing and not args.force:
        raise SystemExit("配布物がすでにあります（上書きしません）: " + ", ".join(str(p) for p in existing)
                         + "\n作り直す場合は --force を付けてください。")

    files = collect_files()
    n_checked = verify(files)
    write_package(files, package_dir)

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel_path in sorted(files):
            info = zipfile.ZipInfo(f"{PACKAGE_NAME}/{rel_path}", date_time=ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, files[rel_path])
    zip_sha = sha256_bytes(zip_path.read_bytes())
    sha_path.write_text(f"{zip_sha}  {zip_path.name}\n", encoding="utf-8")

    lines = [f"{PACKAGE_NAME}：{len(files)} ファイル、合計 {sum(len(d) for d in files.values()):,} バイト",
             f"ZIP：{zip_path.name}、{zip_path.stat().st_size:,} バイト、SHA-256 {zip_sha}", ""]
    for rel_path in sorted(files):
        lines.append(f"{len(files[rel_path]):>9,}  {sha256_bytes(files[rel_path])}  {rel_path}")
    manifest_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("\n".join(lines[:2]))
    print(f"作成: {package_dir}")
    print(f"作成: {zip_path}")
    print("確認: Notebook の実行結果なし、学生実装課題は未実装のまま、"
          + (f"参照実装 {n_checked} 関数の混入なし" if n_checked else "参照実装がないため混入チェックは省略"))


if __name__ == "__main__":
    sys.exit(main())
