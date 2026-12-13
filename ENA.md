# ENA (Ethena)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 01:30〜01:40 UTC ごろに取得。日本時間では 2026-12-12 10:30〜10:40)

## ひとことで

- Ethena (ドル連動のトークン USDe を出している仕組み) のガバナンス用の通貨。USDe の利回りの元は先物の資金調達率 (funding) などで、ENA の値段は「USDe がどれだけ出回っているか」と「funding が稼げる相場か」に引っぱられる (推測)。
- ここで扱う 5 銘柄の中でいちばん荒い。直近 365 日の年率ボラティリティは約 110%、1 日に 5% 超動いた日が 112 日 (約 3 日に 1 日)。BTC との相関は 0.43〜0.54 と弱め。
- 収益で ENA を買い戻す仕組み (fee switch) は 2026-09 に投票で通ったが、USDe の流通が 75 億ドルに届くまで始まらない。いまは約 47 億ドル。

## 何のための通貨か

- **ガバナンス用。** USDe の裏付けの中身、新しい運用の追加、収益の配り方、リスク委員会の顔ぶれを ENA の保有者が投票で決める。預けると sENA になり、引き出すには待ち時間がある。[Ethena Docs: ENA](https://docs.ethena.fi/overview/ena)
- **USDe の仕組み。** 値動きのある資産 (現物の暗号資産など) を持ち、同じ大きさの先物の売りで値動きを消す。残りはステーブルコインや短期の国債などで持つ。[Ethena Docs: How USDe works](https://docs.ethena.fi/overview/how-usde-works)
- **収益の元。** 公式文書が挙げるのは 4 つ: (1) 売り持ちが受け取る funding と先物の上乗せ分、(2) 貸し出しの利息、(3) 短期国債などの利回り、(4) ステーブルコインの報酬。funding がマイナスの時期は (1) が費用になり、全体がマイナスなら Reserve Fund (準備の積み立て) が負担する設計。[Ethena Docs: Protocol Revenue](https://docs.ethena.fi/backing-assets/protocol-revenue)、[Reserve Fund](https://docs.ethena.fi/protocol-overview/reserve-fund)
- sUSDe (USDe を預けたもの) の利回りはこの収益から出る。つまり **「買い持ちが funding を払う相場」で稼ぎ、「売り持ちが払う相場」で細る**。USDe の流通は 2025-10 の約 150 億ドルから、いまは約 46.7 億ドル (DefiLlama、2026-12-12 取得。150 億は下の投票の提案文にある数字)。

### 手数料の還元 (fee switch) の状況

- **2026-08-27 に財団が提案、2026-09-02 13:59 UTC に投票が終了。** 賛成 約 1,779 万 ENA、反対 0、投票 88 件 (必要数は 500 万 ENA)。[Snapshot の提案](https://snapshot.box/#/s:ethenagovernance.eth/proposal/0xcb6b9ed95bf0c64b6101ff7d3a770af86e07701d8419b541cf91a6894022f2a3) (数字は Snapshot の公開 API で取得)
- **中身。** USDe の流通が決められた節目に届いたら、財団に入る純収益の 95% で ENA を市場から買う。提案文に「可決されたら、節目に届いたときに買い戻しを始める」とある (同じ提案の本文)。
- **節目。** 提案に貼られた表 (画像。Snapshot の本文にある IPFS の画像を開いて読んだ) では、USDe の流通 75 億ドルで純収益の 5%、100 億で 10%、150 億で 15%、200 億で 20%、250 億以上で 25% を買い戻しに回す。表の注記は「数字は例示」。[Unchained](https://unchainedcrypto.com/ethena-buys-out-seed-investors-who-sold-ena-but-buybacks-need-usde-to-nearly-double/) の「250 億超で 25%」は表と合う。[KuCoin の記事](https://www.kucoin.com/blog/ethena-ena-tokenomics-buyback-vc-unlocks) は 25% の段を載せていない。
- **流通の測り方。** 「14 日平均で見る」は、リスク委員会の Blockworks Advisory が掲示板で勧めたもの (2026-08-27 の書き込み) で、提案の本文には無い。採用されたかは未確認。
- **まだ始まっていない (推測)。** 最初の節目 75 億ドルに対して、いまの流通は約 46.7 億ドル (DefiLlama、2026-12-12)。あと約 6 割増える必要がある。条件に届いていないので始まっていないはずで、買い戻しが実行された記録も見つからなかった (公式のダッシュボードは画面で組み立てる作りで中身を読めなかった。未確認)。
- 2024 年の案は「収益を sENA の保有者に配る」だった。今回は「市場で ENA を買う」に変わった (Unchained、二次情報)。買った ENA をどうするか (焼くか、持つか) は提案に書かれておらず、掲示板では「別の提案で決める設定」という書き込みがある (2026-10-12)。決まったかは未確認。

### 供給とアンロック

- 発行の上限は 150 億枚、出回っているのは約 135.9 億枚 (約 91%)。時価総額は約 13.3 億ドル (CoinGecko、2026-12-12。二次情報)。
- 配分は、開発チームと助言者 30%、エコシステムの育成とエアドロップ 30%。投資家と財団の割合は公式文書の本文に数字が無い (図のみ。未確認)。[Ethena Docs: Tokenomics](https://docs.ethena.fi/overview/ena/tokenomics)
- **もとの決まり。** チームと投資家は、1 年たった時点で 25% が解除、その後 3 年かけて毎月均等に解除。公式文書は開始を「2024-03-05 の TGE」と書いている (Binance 現物の日足があるのは 2024-04-02 から。このずれの理由は未確認)。この決まりだと解除が終わるのは 2028 年の春ごろ (計算)。
- **2026-08-27 の変更 (二次情報)。** 財団が、ENA を売っていた初期の投資家からロック中の分を相対で買い取った。残りの投資家の分は月ごとの解除をやめ、2026-10-05 にまとめて解除する。チームの分は元の決まりのまま (KuCoin の記事、Unchained)。10-05 に実際に解除された枚数は未確認。
- 別に、StablecoinX という会社が全体の約 20% をロックつきで持っている (Unchained が同社の開示を引用。二次情報)。

### 2025-10-10 の USDe のずれ

- 2025-10-10 の急落で、USDe は Binance の板の上だけ約 0.65 ドルまで下げた。Curve や Uniswap ではずれは 0.3% 未満だったとされる (創業者の発言。実測ではない。[[通貨の違い]] の 2、[[USDe]])。Binance 側の経緯と補償は [[Binance]] の「既知の障害・事故」。
- 2026-09-22 にも、Binance の板の上だけ USDe が 0.920 まで下げ、4 分で戻った (実測、[[ステーブルコインの比較]])。
- **ENA はこの日、Binance 現物の終値で -20.3%、日中の安値は前日の終値から -76.0%** (BTC は終値 -7.3%、安値 -16.2%)。翌 10-11 も -15.2% (BTC -1.9%)。
- USDe の流通は 2025-10 の約 150 億ドルを頂点に減り、2026-08 には約 40 億ドルだった (Unchained、二次情報)。投資家の一部が 10-10 の高値のあとに ENA を売った、と 2026-08 の記事にある (Unchained、二次情報)。「USDe の信用の揺れ → 流通の減少 → ENA の下げ」という並びだが、因果までは確かめていない (推測)。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 ENAUSDT | 約 10.3 億 ENA (約 9,790 万 USDT) | 0.00001 USDT (約 1.0bp) | 価格 0.00001 / 数量 1 / 最小約定代金 5 USDT |
| Bybit 先物 ENAUSDT | 約 4.33 億 ENA (約 4,110 万 USDT) | 0.00001 USDT | 価格 0.00001 / 数量 1 / 最小約定代金 5 USDT |
| Binance 現物 ENAUSDT | 約 1.32 億 ENA (約 1,260 万 USDT) | 0.0001 USDT (約 10bp) | 価格 0.0001 / 数量 0.01 / 最小約定代金 5 USDT |
| Hyperliquid ENA perp | 約 1.06 億 ENA (約 998 万 USD) | 0.000007 USD (約 0.7bp) | 価格は有効数字 5 桁・小数 6 桁まで (今の値段では 0.000001) / 数量 1 ENA / 最大レバレッジ 10 倍 |
| OKX 現物 ENA-USDT | 約 3,380 万 ENA (約 320 万 USDT) | 0.00001 USDT | 未取得 |
| Coinbase 現物 ENA-USD | 約 2,340 万 ENA (約 230 万 USD) | 0.0001 USD (約 10bp) | 価格 0.00001 / 数量 0.1 |

- 取得時の価格は約 0.098 ドル。
- **Binance 現物は刻みが粗すぎる。** 0.098 ドルに対して 0.0001 刻みで、1 刻みが約 10bp。最良気配の幅は 10bp より狭くならない。先物 (約 1bp) や Hyperliquid (約 0.7bp) の方がずっと細かい。
- Hyperliquid の ENA perp の建玉は約 3.07 億 ENA (約 3,010 万ドル)。板の上位 20 段の合計は買い約 2.4 万ドル、売り約 2.3 万ドル (1 回の取得)。薄い。
- Hyperliquid の現物にも UENA/USDC (Unit 経由の ENA) があるが、24h は約 8.5 万ドル。
- 出来高は先物が中心。Binance では先物の代金が現物の約 8 倍。
- Binance 現物 ENAUSDT の直近 30 日の平均は 1 日あたり約 2,790 万 USDT。直近 90 日では平日が平均 4,210 万、土日が 3,290 万 USDT で、週末は約 22% 薄い。
- 国内では、調べた 5 社 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade) の公開 API に円建ての組が無かった (2026-12-12。[[銘柄の特徴の比較]] の表 2)。販売所だけの扱いは見ていない。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/ENA-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`spotMetaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 ENAUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 135% | 10 日 | 0.43 | 0.71 |
| 直近 90 日 | 約 130% | 34 日 | 0.43 | 0.98 |
| 直近 365 日 | 約 110% | 112 日 | 0.54 | 1.24 |

- 直近 30 日は 2026-12 初めの急落 (BTC が 12-03 に -10.3%、12-04 に -13.9%) を含む。
- 直近 365 日の高値は 0.2946 USDT (2026-09-27)、安値は 0.0699 USDT (2026-06-10)。期間の始めから終わりで -63.6%。安値から高値まで 3 か月半で約 4 倍になり、そこから 2 か月半で 3 分の 1 に戻っている。
- 大きく下げた日: 2026-12-04 に -16.5% (BTC -13.9%)、2026-10-29 に -16.3% (BTC -4.1%。Binance の不正出金の日、[[Binance]])、2026-06-04 に -15.6% (BTC -0.4%)。
- 大きく上げた日: 2026-08-20 に +25.0% (BTC +5.3%)、2026-12-08 に +24.3% (BTC -0.2%)、2026-08-21 に +21.9% (BTC +7.3%)。fee switch の提案が出た 2026-08-27 は +15.3% (BTC +1.6%)。12-08 の理由は未確認。
- BTC がほとんど動かない日に 15〜25% 動くことが、上にも下にもある。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 5.30%、土日 4.36%。**平均で 1 日 5% 動く。**

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 02:00〜2026-12-12 01:00 UTC の 2,160 回、Binance は 2026-09-13 04:00〜2026-12-12 00:00 UTC の 540 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00117% | 約 10.2% | 9% |
| | 直近 30 日 | 0.00064% | 約 5.6% | 20% |
| | 直近 7 日 | 0.00059% | 約 5.1% | 16% |
| Binance 先物 (4 時間ごと) | 直近 90 日 | 0.00291% | 約 6.4% | 19% |
| | 直近 30 日 | 0.00124% | 約 2.7% | 36% |
| | 直近 7 日 | 0.00056% | 約 1.2% | 38% |

- Hyperliquid は全体の 76% の時間が、ちょうど 0.00125%/時 (金利分だけ。年率約 11%)。90 日の最大は +0.0168%/時、最小は -0.0060%/時。直近 30 日は最大でも 0.00125%/時。
- Binance の ENAUSDT は 4 時間ごとの受け払い (`fundingInfo` の `fundingIntervalHours` が 4)。上下限は 1 回あたり ±2%。90 日の最大は 0.005%/回 (= 8 時間 0.01% の金利分を 4 時間に直した値) で、それより上には振れていない。最小は -0.0107%/回。
- Bybit 先物も 4 時間ごと。直近 90 日の平均は 0.00193%/回 (年率約 4.2%)、マイナスの回が 25%。
- 90 日で見ると買い持ちが払う側。ただし直近 30 日は細っていて、Binance ではマイナスの回が 4 割近い。
- **ENA 自身の funding と、Ethena の収益になる funding は別の話。** Ethena が受け取るのは、裏付けの売り持ち (BTC や ETH など) の funding。相場全体の funding が細ると Ethena の収益が細る、という関係 (上の公式文書)。全体の funding の水準は [[fundingの比較]]。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **いちばん荒い。** 平均で 1 日 5% 動き、1 年で 5% 超の日が 112 日。急落時は板が抜ける (2025-10-10 の Binance 現物の安値は -76%)。BTC 用の損切り幅や建玉の大きさをそのまま使わない。
- **BTC で隠せない。** 相関 0.43〜0.54。BTC と逆に持っても、値動きの半分以上が残る。
- **USDe の材料で動く。** USDe のずれ、流通の増減、fee switch やアンロックの知らせで、BTC と無関係に 15〜25% 動く。予定 (節目、解除日) は公開情報。
- **買い戻しは条件つき。** 「投票が通った」と「買い戻しが始まった」は別。始まる条件は USDe の流通 75 億ドル (二次情報) で、いまは届いていない。
- **Binance 現物の刻み。** 1 刻みが約 10bp。指値で幅を取る・詰めるつもりなら、現物は 1 刻みの重みが大きい。先物と Hyperliquid は約 1bp 以下。
- **場ごとに funding の間隔が違う。** Hyperliquid は 1 時間、Binance と Bybit は 4 時間。比べるときは 1 時間あたりか年率にそろえる。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 6) 桁まで。0.1 ドル未満では 0.000001 ドル刻み、0.1 ドル以上 1 ドル未満では 0.00001 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最大レバレッジは 10 倍** (Hyperliquid、公開 API `meta` の値)。数量は 1 ENA 刻み。
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance と Bybit は 5 USDT 以上。
- **USDe そのものを持つ話は別。** USDe・sUSDe を担保や置き場に使うときの注意は [[通貨の違い]] の 2 と 4。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://docs.ethena.fi/overview/ena
- https://docs.ethena.fi/overview/ena/tokenomics
- https://docs.ethena.fi/overview/how-usde-works
- https://docs.ethena.fi/backing-assets/protocol-revenue
- https://docs.ethena.fi/protocol-overview/reserve-fund
- https://snapshot.box/#/s:ethenagovernance.eth/proposal/0xcb6b9ed95bf0c64b6101ff7d3a770af86e07701d8419b541cf91a6894022f2a3 (提案の本文と投票結果。`https://hub.snapshot.org/graphql` で取得)
- https://gov.ethenafoundation.com/t/ena-fee-switch-activation/830 (提案の掲示、2026-09-08 の「可決」の書き込み、リスク委員会の意見。`/t/ena-fee-switch-activation/830.json` で取得)
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-12 に確認):

- https://unchainedcrypto.com/ethena-buys-out-seed-investors-who-sold-ena-but-buybacks-need-usde-to-nearly-double/ (2026-08-27。買い取り、解除の変更、節目)
- https://www.kucoin.com/blog/ethena-ena-tokenomics-buyback-vc-unlocks (2026-08-31。節目の表、2026-10-05 の解除)
- DefiLlama `https://stablecoins.llama.fi/stablecoins` (USDe の流通)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量と時価総額)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages4.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (ENAUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`spotMetaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/ENA-USD`、`/stats`、`/ticker`

## 検証

2026-12-12 (別の担当が数字・日付・記述を出典と公開 API で照合)

- 計算: `scripts/pages4.py` の計算が決まりどおりなのを確かめ、ENAUSDT と BTCUSDT の日足、Hyperliquid と Binance の funding を自分で取り直した。表の値はすべて合った。
- 記述: Snapshot の投票 (賛成 約 1,779 万 ENA・反対 0・88 件、2026-09-02 13:59 UTC 終了)、掲示板の「可決」の書き込み (2026-09-08)、公式文書の配分と解除の決まり (2024-03-05 開始) を照合して一致。
- 直したもの: 買い戻しの節目を二次情報から提案の表 (一次情報) に差し替え、250 億以上で 25% の段を足した。「14 日平均」は提案ではなくリスク委員会の勧めだと書き分けた。USDe の流通は取り直しても約 46.9 億ドルでほぼ同じ。国内の扱いを「未確認」から「5 社に円の組なし」に。買い戻しが始まったかは、条件 (75 億ドル) に届いていないので始まっていないはず、としたが実行の記録は未確認のまま。
