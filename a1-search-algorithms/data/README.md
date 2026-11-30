# data/：A-1 の Tiny データ

`data/tiny/` の JSON は、すべて `searchdata.py` で作った**合成データ**（整数のリスト）です。実在の人・顧客・学生の情報は含みません。
読み込みは `searchdata.load_tiny("名前")`、一覧は `searchdata.list_tiny()`。各ファイルの内容は [data_dictionary.md](data_dictionary.md)。

大きなデータ（N = 1,000 以上）はファイルにせず、実験のたびに `searchdata.sorted_unique(n)` などで作ります（seed を固定すれば同じデータになります）。
