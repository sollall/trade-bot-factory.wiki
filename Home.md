# trade-bot-factory の調査 wiki

[trade-bot-factory](https://github.com/sollall/trade-bot-factory) のために調べたことを、ここに集めます。
調べ終わったことは、チャットやメモに残さずこの wiki に書きます。

## 入口

| 知りたいこと | ページ | 中身 |
|---|---|---|
| 儲かる余地はどこにあるか | [[エッジ調査]] | チェーン・DEX・通貨・国の違いからエッジを探した記録と、いまの結論 |
| ある通貨の性質 | [[通貨]] | 通貨ごとのページの一覧 (流動性、値動きの癖、funding) |
| ある取引所・DEX の仕様 | [[取引所とDEX]] | 取引所ごとのページの一覧 (手数料、刻み、レート制限、清算、事故) |
| 次に何を調べるか | [[次に調べること]] | 調べる順番と、もう追わないもの |
| ページの足し方 | [[このwikiの書き方]] | 分類、ページ名、ひな形、守ること |

## いまの結論 (2026-12-10)

- **すぐ bot にできる、はっきりしたエッジは見つかっていません。** 実測すると、よく言われる話の多くは手数料以下か、続きませんでした。
- 2026-12-10 に残っていた候補を実測しました。bitFlyer CFD の資金調達・Morpho の清算・Convex 型フォークは「無い」、凍結のときの割引買いは「浅く短い」で評価が下がりました。
- 新しく残ったのは 2 つ (どれも未検証): **Lighter と Hyperliquid の株・商品 perp の資金調達率の差** (別の目の検証で CBRS の 1 組だけに絞られた)、**Upbit 上場の取引開始後の下げ** (分単位で測り直したら、前の「上げ」は見かけだった)。
- 名前の付かない「一点もの」(報酬付きの呼び出しなど) は、大手の定番もフォークも小さいか取られています。設定ミスや仕様の穴を突くものは対象外です。→ [[プロトコル固有の取りこぼし]]
- 一覧と理由は [[エッジ調査]]、数字は [[実測結果]]。

## ページの地図

- **[[エッジ調査]]** — [[実測結果]] / [[チェーンの違い]] / [[DEXの違い]] / [[通貨の違い]] / [[国の違い]] / [[プロトコル固有の取りこぼし]] / [[bot試作ログ]] / [[次に調べること]]
- **[[通貨]]** — [[BTC]] / [[ETH]] / [[LINK]] / [[SOL]] / [[AVAX]] / [[USDT]] / [[USDC]] / [[HYPE]] / [[PAXG]] / [[XRP]] / [[DOGE]]
- **[[取引所とDEX]]** — [[Binance]] / [[GMOコイン]] / [[Coinbase]] / [[Hyperliquid]] / [[bitbank]] / [[Uniswap V3]] / [[OKX]] / [[Bybit]] / [[Lighter]] / [[bitFlyer]]
- **比べるページ** (手数料・funding・レート制限などを横に並べる) — [[手数料の比較]] / [[fundingの比較]] (取引所とDEX)

## ここに無いもの

使い方と運用の文書は、コードと一緒にリポジトリ側にあります。

- [README](https://github.com/sollall/trade-bot-factory/blob/main/README.md) — 構成と使い方
- [docs/market-data.md](https://github.com/sollall/trade-bot-factory/blob/main/docs/market-data.md) — 価格の取得元を決めた経緯と実測
- [docs/ops.md](https://github.com/sollall/trade-bot-factory/blob/main/docs/ops.md) — デプロイと運用
- [docs/arb.md](https://github.com/sollall/trade-bot-factory/blob/main/docs/arb.md) — チェーン間アビトラ (シャドーモード)

## 読むときの注意

- 数字は変わります。各ページの出典と確認日を見て、使う前に確かめ直してください。
- 採否の判断材料であって、売買の推奨ではありません。
