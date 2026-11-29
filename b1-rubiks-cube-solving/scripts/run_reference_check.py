"""【教員用】参照実装と誤りの例で、学生用の教材（テスト・Notebook）を検証する

配布物と同じファイル（scripts/build_student_package.py の許可リスト）を一時フォルダにコピーして、次を確かめる。
  1. 未実装のまま : unittest が成功する（学生課題はスキップ）。Notebook を最後まで実行でき、[NG]・[エラー] が出ない。
  2. 参照実装     : search.py を solutions/search.py に置き換え、Notebook の練習の None を参照解答にする。
                    unittest がスキップなしで成功し、Notebook の動作確認がすべて [OK] になる。
  3. 誤りの例     : solutions/student_mistakes.py の各誤りを入れると、tests.test_search が失敗する
                    （--notebook を付けると、Notebook の動作確認で [NG]・[エラー] が出るかも確かめる）。
誤りの例は、メモリの上限（2 GB）と時間の上限（120 秒）を付けた別のプロセスで実行する。

使い方（b1-rubiks-cube-solving ディレクトリで。nbclient・ipykernel がある Python で実行する）:
    <python> scripts/run_reference_check.py [--work-dir <dir>] [--notebook]
"""

import argparse
import importlib.util
import json
import re
import resource
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
SOLUTIONS = PROJECT_DIR / "solutions"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


package = load(PROJECT_DIR / "scripts" / "build_student_package.py", "build_student_package")
mistakes = load(SOLUTIONS / "student_mistakes.py", "student_mistakes")


def limit_resources():
    resource.setrlimit(resource.RLIMIT_AS, (2 * 1024 ** 3, 2 * 1024 ** 3))


def run(cmd, cwd, timeout=120):
    start = time.perf_counter()
    try:
        proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                              preexec_fn=limit_resources)
        return proc.returncode, proc.stdout + proc.stderr, time.perf_counter() - start
    except subprocess.TimeoutExpired:
        return "timeout", "", time.perf_counter() - start


def make_copy(base, name, files, search_source=None, practice=False):
    target = base / name
    package.write_package(files, target)
    if search_source is not None:
        (target / "search.py").write_text(search_source, encoding="utf-8")
    if practice:
        nb_path = target / package.NOTEBOOK_NAME
        nb = json.loads(nb_path.read_text(encoding="utf-8"))
        replaced = 0
        for cell in nb["cells"]:
            src = "".join(cell["source"])
            for old, new in mistakes.PRACTICE.items():
                if old in src:
                    src = src.replace(old, new)
                    replaced += 1
            cell["source"] = src
        if replaced != len(mistakes.PRACTICE):
            raise SystemExit(f"練習のセルの置き換えが {replaced} 個でした（{len(mistakes.PRACTICE)} 個のはず）")
        nb_path.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    return target


def execute_notebook(folder, timeout=600, allow_errors=False):
    """Notebook を実行して、出力に出た [OK]・[NG]・[未実装]・[エラー] の数と、実行時間を返す"""
    script = (
        "import json, nbformat, sys\n"
        "from nbclient import NotebookClient\n"
        f"nb = nbformat.read({package.NOTEBOOK_NAME!r}, as_version=4)\n"
        f"NotebookClient(nb, timeout=300, kernel_name='python3', allow_errors={allow_errors}, resources={{'metadata': {{'path': '.'}}}}).execute()\n"
        "text = ''.join(o.get('text', '') for c in nb.cells if c.cell_type == 'code' for o in c.outputs)\n"
        "lines = text.splitlines()\n"
        "errors = [o for c in nb.cells if c.cell_type == 'code' for o in c.outputs if o.output_type == 'error']\n"
        "print(json.dumps({k: sum(l.startswith('[' + k + ']') for l in lines) for k in ['OK', 'NG', '未実装', 'エラー', 'スキップ']}"
        " | {'cell_errors': len(errors)}))\n"
        "nbformat.write(nb, 'executed.ipynb')\n"
    )
    code, out, seconds = run([sys.executable, "-c", script], folder, timeout=timeout)
    if code != 0:
        raise SystemExit(f"Notebook の実行に失敗しました（{folder}）:\n{out[-3000:]}")
    lines = [line for line in out.splitlines() if line.startswith('{"OK"')]
    return json.loads(lines[-1]), seconds


def unittest_summary(output):
    ran = re.search(r"Ran (\d+) test", output)
    skipped = re.search(r"skipped=(\d+)", output)
    failures = re.search(r"failures=(\d+)", output)
    errors = re.search(r"errors=(\d+)", output)
    return {"ran": int(ran.group(1)) if ran else None, "skipped": int(skipped.group(1)) if skipped else 0,
            "failures": int(failures.group(1)) if failures else 0, "errors": int(errors.group(1)) if errors else 0}


def main():
    parser = argparse.ArgumentParser(description="参照実装と誤りの例による検証（教員用）")
    parser.add_argument("--work-dir", help="一時フォルダを作る場所（既定：システムの一時フォルダ）")
    parser.add_argument("--notebook", action="store_true", help="誤りの例でも Notebook を実行する（時間がかかる）")
    args = parser.parse_args()

    files = package.collect_files()
    package.verify(files)
    reference = (SOLUTIONS / "search.py").read_text(encoding="utf-8")
    unittest_cmd = [sys.executable, "-m", "unittest", "discover", "-s", "tests"]
    ok = True
    with tempfile.TemporaryDirectory(dir=args.work_dir) as tmp:
        base = Path(tmp)

        print("== 1. 未実装のまま ==")
        folder = make_copy(base, "stub", files)
        code, out, sec = run(unittest_cmd, folder)
        summary = unittest_summary(out)
        print(f"unittest: 終了コード {code}、{summary}、{sec:.1f} 秒")
        ok &= code == 0
        counts, sec = execute_notebook(folder)
        print(f"Notebook: {counts}、{sec:.1f} 秒")
        ok &= counts["NG"] == 0 and counts["エラー"] == 0 and counts["cell_errors"] == 0 and counts["OK"] == 0

        print("\n== 2. 参照実装 ==")
        folder = make_copy(base, "reference", files, reference, practice=True)
        code, out, sec = run(unittest_cmd, folder)
        summary = unittest_summary(out)
        print(f"unittest: 終了コード {code}、{summary}、{sec:.1f} 秒")
        ok &= code == 0 and summary["skipped"] == 0
        counts, sec = execute_notebook(folder)
        print(f"Notebook: {counts}、{sec:.1f} 秒")
        ok &= (counts["NG"] == 0 and counts["エラー"] == 0 and counts["未実装"] == 0 and counts["スキップ"] == 0
               and counts["cell_errors"] == 0)

        print("\n== 3. 誤りの例 ==")
        for name, (description, override) in mistakes.MISTAKES.items():
            folder = make_copy(base, f"mistake_{name}", files, reference + "\n\n# ---- 誤りの例 ----\n" + override)
            code, out, sec = run([sys.executable, "-m", "unittest", "tests.test_search"], folder)
            summary = unittest_summary(out) if code != "timeout" else {"timeout": True}
            detected = code != 0
            line = f"{'検出' if detected else '見逃し'}  {name:<22} {description}  unittest={summary}"
            if args.notebook:
                counts, _ = execute_notebook(folder, allow_errors=True)
                nb_detected = counts["NG"] + counts["エラー"] + counts["cell_errors"] > 0
                line += (f"  Notebook={'検出' if nb_detected else '見逃し'}"
                         f"（NG {counts['NG']}・エラー {counts['エラー']}・セルの例外 {counts['cell_errors']}）")
                detected &= nb_detected
            print(line)
            ok &= detected
            shutil.rmtree(folder)
    print("\n結果:", "すべて期待どおり" if ok else "期待と違う結果があります")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
