# データの出典と利用条件

| データ | 出典 | 利用条件 |
| --- | --- | --- |
| Mini（`netdata.MINI_GRAPHS`） | 教員が作成した小さなグラフ | この教材の一部として自由に使えます |
| Tiny（`data/tiny/`） | 教員が `netdata.py` の生成関数と固定の seed で作成した合成データ | 同上 |
| Small（`data/small/`） | 同上 | 同上 |

- 実在する通信網・交通網・電力網・組織のネットワークの観測データは含みません。個人情報や、機密性の高いネットワーク情報もありません。
- 生成モデルの考え方は、次の文献にもとづきます（コードは標準ライブラリで独自に実装したもので、ほかのソフトウェアのコードは使っていません）。
  - Erdős–Rényi 型：P. Erdős, A. Rényi, "On Random Graphs I", 1959／E. N. Gilbert, "Random Graphs", 1959
  - Watts–Strogatz 型：D. J. Watts, S. H. Strogatz, *Nature* 393, 1998
  - Barabási–Albert 型：A.-L. Barabási, R. Albert, *Science* 286, 1999
- 公開ネットワークデータ（SNAP、Network Repository、KONECT など）は、今回の教材では使っていません。チーム独自開発で使う場合は、
  データセットごとに利用条件（再配布・教育利用）と出典を確認し、再配布の条件が不明なデータはリポジトリに入れないでください。
