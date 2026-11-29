"""C-2：Notebook の動作確認（【教員提供コード】このファイルは編集しなくてよい）

  check(label, func, args, expected)  : func(*args) の結果を expected と比べて、次のどれかを表示する
      [OK]      期待どおり
      [NG]      結果が違う、または引数（元のグラフなど）が関数の中で書き換えられた
      [未実装]  NotImplementedError が出た（まだ TODO のまま）
      [エラー]  それ以外の例外が出た（実装の誤り。隠さずに種類・メッセージ・場所を表示する）
  check_raises(label, func, args, error_type) : func(*args) が error_type の例外を出せば [OK]
  run_if_implemented(func, *args)    : 未実装なら「[スキップ]」と表示して None を返す（実験用）
  todo(value)                        : 練習のセルの None を [未実装] として扱う
  summary() / reset()                : check の集計
"""

import copy
import traceback

_counts = {"OK": 0, "NG": 0, "未実装": 0, "エラー": 0}


def _short(value, limit=160):
    text = repr(value)
    return text if len(text) <= limit else text[:limit] + " ..."


def _same(expected, actual):
    if isinstance(expected, float) and isinstance(actual, (int, float)):
        return abs(expected - actual) <= 1e-9 * max(1.0, abs(expected))
    if isinstance(expected, dict) and isinstance(actual, dict):
        return expected.keys() == actual.keys() and all(_same(expected[k], actual[k]) for k in expected)
    if isinstance(expected, (list, tuple)) and isinstance(actual, (list, tuple)):
        return (type(expected) is type(actual) and len(expected) == len(actual)
                and all(_same(e, a) for e, a in zip(expected, actual)))
    return expected == actual


def _record(status, label, lines=()):
    _counts[status] += 1
    print(f"[{status}] {label}")
    for line in lines:
        print("     " + line)
    return status


def _error_lines(error):
    frame = traceback.extract_tb(error.__traceback__)[-1]
    return [f"{type(error).__name__}: {error}", f"場所: {frame.name}() の中の「{frame.line}」"]


def check(label, func, args, expected=None, predicate=None):
    """func(*args) を実行して確かめる。expected の代わりに predicate（結果 → True/False）も使える。
    args（タプル）は実行前にコピーしておき、関数の中で書き換えられたら [NG] にする。
    """
    snapshot = copy.deepcopy(args)
    try:
        actual = func(*args)
    except NotImplementedError:
        return _record("未実装", label, ["まだ実装されていません"])
    except Exception as error:        # noqa: BLE001  学生のプログラムの誤りを表示するため
        return _record("エラー", label, ["実行中にエラーが起きました（未実装ではなく、実装の中に問題があります）"]
                       + _error_lines(error))
    if args != snapshot:
        return _record("NG", label, ["関数の中で引数（元のデータ）が書き換えられています"])
    try:
        ok = predicate(actual) if predicate is not None else _same(expected, actual)
    except Exception as error:        # noqa: BLE001
        return _record("NG", label, ["結果の確認中にエラー（結果の形が違います）"] + _error_lines(error))
    if ok:
        return _record("OK", label)
    lines = [f"実際の結果    : {_short(actual)}"]
    if predicate is None:
        lines.insert(0, f"期待される結果: {_short(expected)}")
    return _record("NG", label, lines)


def check_raises(label, func, args, error_type=ValueError):
    """func(*args) が error_type の例外を出せば [OK]（不正な入力の扱いを確かめる）"""
    try:
        func(*args)
    except NotImplementedError:
        return _record("未実装", label, ["まだ実装されていません"])
    except error_type:
        return _record("OK", label)
    except Exception as error:        # noqa: BLE001
        return _record("NG", label, [f"{error_type.__name__} ではない例外が出ました"] + _error_lines(error))
    return _record("NG", label, [f"{error_type.__name__} が出ませんでした"])


def run_if_implemented(func, *args, **kwargs):
    """func を実行して結果を返す。未実装なら [スキップ] と表示して None を返す（ほかの例外は隠さない）"""
    try:
        return func(*args, **kwargs)
    except NotImplementedError:
        name = getattr(func, "__name__", "関数")
        print(f"[スキップ] {name}()（またはその中で使う関数）がまだ未実装です。実装した後にもう一度実行してください。")
        return None


def todo(value):
    """練習のセルで使う。value が None なら NotImplementedError（[未実装]）"""
    if value is None:
        raise NotImplementedError("練習の None がまだ書きかえられていません")
    return value


def summary():
    print("集計: " + " / ".join(f"[{k}] {v}" for k, v in _counts.items()))


def reset():
    for k in _counts:
        _counts[k] = 0
