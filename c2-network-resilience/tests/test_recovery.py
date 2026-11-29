"""C-2：Level 3（選択）ノードの復旧 restore_nodes のテスト

実行（c2-network-resilience ディレクトリで）:  python -m unittest tests.test_recovery -v
取り組まない場合は、すべて「未実装」としてスキップされる。
"""

import copy
import unittest

import netdata
from tests.notebook_tasks import student
from tests.test_search import BRIDGE, SQUARE, expected_graph

FAILED = {"A": ["B"], "B": ["A"], "F": ["G"], "G": ["F", "H"], "H": ["G"]}      # BRIDGE から C・D・E を除いた状態


class TestRestoreNodes(unittest.TestCase):

    def test_no_failure(self):
        self.assertEqual(student.restore_nodes(BRIDGE, copy.deepcopy(BRIDGE), []), BRIDGE)

    def test_partial(self):
        self.assertEqual(student.restore_nodes(BRIDGE, FAILED, ["D"]),
                         {"A": ["B"], "B": ["A"], "D": [], "F": ["G"], "G": ["F", "H"], "H": ["G"]})
        after = student.restore_nodes(BRIDGE, FAILED, ["C", "D"])
        self.assertEqual(after["C"], ["A", "B", "D"])
        self.assertEqual(after["D"], ["C"])                     # E はまだないので D—E は戻さない
        self.assertEqual(list(after), ["A", "B", "C", "D", "F", "G", "H"])

    def test_full_and_stepwise(self):
        self.assertEqual(student.restore_nodes(BRIDGE, FAILED, ["E", "C", "D"]), BRIDGE)
        step = FAILED
        for node in ["E", "D", "C"]:
            step = student.restore_nodes(BRIDGE, step, [node])
        self.assertEqual(step, BRIDGE)

    def test_removed_edges_stay_removed(self):
        current = {"A": ["C"], "B": [], "C": ["A"]}             # SQUARE から D を除き、A—B も切った状態
        self.assertEqual(student.restore_nodes(SQUARE, current, ["D"]),
                         {"A": ["C"], "B": ["D"], "C": ["A", "D"], "D": ["B", "C"]})

    def test_larger_graph_matches_removal(self):
        graph = expected_graph("tiny/ba_30")
        removed = [0, 1, 2, 3, 4, 5]
        damaged = student.remove_nodes(graph, removed)
        self.assertEqual(student.restore_nodes(graph, damaged, removed), graph)
        half = student.restore_nodes(graph, damaged, [0, 2, 4])
        for u, adj in half.items():
            for v in adj:
                self.assertIn(v, half)                          # 未復旧のノードへのエッジがない
                self.assertIn(u, half[v])

    def test_inputs_unchanged_and_invalid(self):
        original, current = copy.deepcopy(BRIDGE), copy.deepcopy(FAILED)
        student.restore_nodes(original, current, ["C"])
        self.assertEqual((original, current), (BRIDGE, FAILED))
        for nodes in (["A"], ["Z"], ["C", "C"]):
            with self.subTest(nodes=nodes), self.assertRaises(ValueError):
                student.restore_nodes(BRIDGE, FAILED, nodes)


if __name__ == "__main__":
    unittest.main()
