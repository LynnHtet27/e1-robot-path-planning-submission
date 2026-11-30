# data/：教材用のデータ

この教材のデータは、すべて**教材用に作った合成データ**です。実在するブロックチェーン・暗号資産・個人の取引のデータではありません。
外部サイトからのダウンロードや API の登録は不要です。

| 段階 | 場所 | 大きさ | 目的 |
| --- | --- | --- | --- |
| Mini | Notebook の中 | 1〜4 件 | ハッシュ関数・シリアライズ・ブロックの形を手で確かめる |
| Tiny | `tiny/*.json` | 取引 12 件・ブロック 2〜5 個 | 動作確認、改ざん実験、PoW の検証（正常・異常のチェーン 14 種類と期待される結果） |
| Small | Notebook の中で作る（保存しない） | 取引 100〜10,000 件、ブロック 50〜400 個 | Benchmark（`bcdata.generate_transactions(n, seed)` で毎回同じデータを作る） |

読み込み：`bcdata.load_json("chain_valid")`。一覧：`bcdata.list_datasets()`。
項目と期待される結果は [data_dictionary.md](data_dictionary.md)、出典と利用条件は [dataset_sources.md](dataset_sources.md)。
