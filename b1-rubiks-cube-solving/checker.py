"""B-1：Notebook の動作確認（【教員提供コード】このファイルは編集しなくてよい）

  check(label, func, expected)       : func() の結果を expected と比べて、次のどれかを表示する
      [OK]      期待どおり
      [NG]      結果が違う（実際の値と期待値を表示する）
      [未実装]  NotImplementedError が出た（まだ TODO のまま）
      [エラー]  それ以外の例外が出た（プログラムの誤り。隠さずに種類とメッセージを表示する）
  raises(error_type, func)          : func() が error_type の例外を出せば True（未実装の判定はそのまま伝える）
  todo(value)                       : 練習のセルの値が None（まだ書いていない）なら、未実装として扱う
  run_if_implemented(label, func)   : 未実装なら「[スキップ]」と表示して None を返す（実験用）
  summary()                         : これまでの check の集計を表示する
"""

import traceback

_counts = {"OK": 0, "NG": 0, "未実装": 0, "エラー": 0}


def _short(value, limit=200):
    text = repr(value)
    return text if len(text) <= limit else text[:limit] + " ..."


def check(label, func, expected=None, predicate=None, show_error_detail=False):
    """func()（引数なしの関数。lambda を使う）を実行して結果を確かめる

    expected  : 期待値（== で比べる）
    predicate : 期待値の代わりに、結果を受け取って True/False を返す関数（「解を適用すると完成するか」など）
    戻り値     : "OK" / "NG" / "未実装" / "エラー"
    """
    try:
        actual = func()
    except NotImplementedError:
        status, message = "未実装", "まだ実装されていません"
    except Exception as e:     # noqa: BLE001  学生のプログラムの誤りを表示するため、すべての例外を受ける
        status, message = "エラー", f"{type(e).__name__}: {e}"
        if show_error_detail:
            traceback.print_exc()
    else:
        try:
            ok = predicate(actual) if predicate is not None else actual == expected
        except Exception as e:  # noqa: BLE001
            ok, actual = False, f"（確認中に {type(e).__name__}: {e}）"
        if ok:
            status, message = "OK", ""
        else:
            status = "NG"
            message = f"結果: {_short(actual)}" + ("" if predicate is not None else f" / 期待値: {_short(expected)}")
    _counts[status] += 1
    print(f"[{status}] {label}" + (f" … {message}" if message else ""))
    return status


def raises(error_type, func):
    """func() を実行して、error_type の例外が出れば True、出なければ False を返す。
    NotImplementedError（未実装）は、そのまま外に伝える（check が [未実装] と表示する）。
    """
    try:
        func()
    except NotImplementedError:
        raise
    except error_type:
        return True
    return False


def todo(value):
    """練習のセルで使う。value が None なら NotImplementedError（[未実装]）、そうでなければ value を返す"""
    if value is None:
        raise NotImplementedError("練習の None がまだ書きかえられていません")
    return value


def run_if_implemented(label, func):
    """func() を実行する。未実装なら「[スキップ]」と表示して None を返す（他の例外は隠さない）"""
    try:
        return func()
    except NotImplementedError:
        print(f"[スキップ] {label}：使う関数がまだ未実装です（実装した後にもう一度実行してください）")
        return None


def summary():
    """これまでの check の結果を集計して表示する"""
    print("集計: " + " / ".join(f"[{k}] {v}" for k, v in _counts.items()))


def reset():
    for k in _counts:
        _counts[k] = 0
