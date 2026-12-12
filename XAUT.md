# XAUT (Tether Gold)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 01:30〜01:40 UTC ごろに取得。日本時間では 2026-12-12 10:30〜10:40)

## ひとことで

- 金 (ゴールド) を裏付けにしたトークン。1 枚が金 1 トロイオンスに当たる。発行者は Tether の系列の会社。[[PAXG]] と対になる銘柄で、値動きはほぼ同じ (日々の騰落率の相関 0.998〜0.999)。
- BTC との連動は弱い (日足の相関は直近 90 日で 0.28)。ボラティリティは年率 25〜33% で、暗号資産よりずっと小さい。金の本市場が閉まる週末は、出来高が平日の 4 割ほどに落ちる。
- 発行量は PAXG の約 1.9 倍。perp は Binance と Bybit にあり、Hyperliquid には無い (現物の XAUT0 だけ)。金に引き換えられるのは 430 枚単位 (約 160 万ドル) からで、ふつうの利用者には市場で売る以外の出口が無い。

## 何のための通貨か

以下は発行者のサイトの利用規約と料金表による ([gold.tether.to](https://gold.tether.to/)。利用規約は 2025-09-09、料金表は 2025-01-27 更新)。サイトは画面で組み立てる作りなので、配信されている本文を直接読んで確かめた。

- **発行者。** TG Commodities, S.A. de C.V.。もとは英領バージン諸島の TG Commodities Limited で、2025-01-27 にエルサルバドルに移った。同国のデジタル資産の当局からステーブルコインの発行者としての認可を受けている、と規約にある。
- **裏付け。** 1 枚が、保管業者が預かる金の延べ棒 (LBMA の London Good Delivery 規格。番号・重さ・純度で 1 本ずつ特定できる) の 1 トロイオンス分の持ち分。保管場所は本文からは確かめられなかった (未確認。受け渡しはスイス国内)。
- **買う (発行者から直接)。** 本人確認を済ませた利用者だけ。**最小 50 枚**、手数料 0.25%。口座の確認に 150 USDT (返金なし)。
- **引き換える。** **430 枚単位** (延べ棒 1 本分。実際の重さに合わせて枚数は小数 3 桁まで調整)。手数料は 0.25% と実費。受け取り方は 2 つ: スイス国内での現物の受け渡し (配送の費用は別)、または発行者が仲介業者に売って代金を送金 (仲介の手数料や上乗せがかかることがある)。
- **送金。** 発行者の手数料は無し (チェーンのガス代だけ)。保管料の項目は料金表に無い。
- **凍結の権限。** 規約上、発行者は法令の求めや自社の判断で、トークンを凍結し、アドレスを締め出すことができる。
- **出回っている量。** Ethereum に 827,417.63 枚、BNB Chain に 14,948.324 枚 (Tether の公開値、2026-12-07 23:30 UTC 時点。合計の資産は 827,417.63 オンスと表示されており、BNB Chain の分が内数かどうかは未確認)。時価総額は約 30.0 億ドル (CoinGecko、2026-12-12。二次情報)。

### 出ているチェーン (XAUt0)

- 規約は「複数のチェーンで出すことがあり、別のチェーンのトークンどうしはすぐには交換できないことがある」と書いている。
- **XAUt0** は、Ethereum の XAUt を預けて、ほかのチェーンに同じ量を出す仕組み (LayerZero の OFT という規格)。運営は Everdawn Labs という別の会社で、Tether 自身が出したり引き換えたりするものではない、と報じられている ([The Block](https://www.theblock.co/post/356727/xaut0-tether-gold-omnichain-ton)、CoinDesk。検索結果の要約で確認、二次情報)。
- 対応チェーンは、DefiLlama の一覧で 13 (Arbitrum、Avalanche、BSC、Hyperliquid、Solana、Polygon、Plasma、Monad、Celo、Ink など。検索結果の要約で確認、二次情報)。公式の一覧は見つけられなかった (未確認)。
- Hyperliquid の現物に XAUT0/USDC がある (下の表)。XAUt0 を金に引き換えるには、まず Ethereum の XAUt に戻す必要があるはず (推測)。

### PAXG との違い

| | XAUT | PAXG |
|---|---|---|
| 発行者 | TG Commodities, S.A. de C.V. (Tether の系列、エルサルバドル) | Paxos Trust Company, N.A. (米国。通貨監督庁 OCC の監督下と自社で説明) |
| 1 枚 | 金 1 トロイオンス (London Good Delivery の延べ棒) | 同じ |
| 出回っている量 | 約 81〜83 万枚 (約 30.0 億ドル) | 約 43.7 万枚 (約 16.2 億ドル) |
| 金への引き換え | 430 枚単位、手数料 0.25% + 実費。受け渡しはスイス国内 | 430 枚以上 + 手数料。受け渡しは英国の保管庫のみ。手数料は 2026-09-01 から直近 30 日の引き換え量に応じた段階制 (Paxos のサポート記事。検索結果の要約で確認、本文は取得できず。料率は未確認) |
| 発行者から買う最小 | 50 枚 | 未確認 |
| 保管料 | 料金表に項目なし | なし (Paxos のページに明記) |
| 凍結 | 規約に凍結・締め出しの権限 | 未確認 |
| ほかのチェーン | XAUt0 (別会社の運営) で 13 チェーン (二次情報) | 未確認 |
| Binance 先物の 24h | 約 3,040 万 USDT | 約 6,780 万 USDT |
| Binance 現物の 24h | 約 1,230 万 USDT | 約 545 万 USDT |
| Hyperliquid | perp なし。現物 XAUT0/USDC (24h 約 47 万ドル) | perp あり ([[PAXG]]) |
| Coinbase | なし | 現物 PAXG-USD |
| 値動き (直近 90 日) | 年率ボラ 約 25%、BTC との相関 0.28 | 年率ボラ 約 25%、BTC との相関 0.28 |

- 出来高は 2026-12-12 01:30〜01:40 UTC の同じ時刻に取った値。発行量は CoinGecko (二次情報) と Tether の公開値。
- **2 つの値段はほとんど離れない。** Binance 現物の日足終値で XAUT ÷ PAXG - 1 を見ると、直近 90 日は平均 -0.08%、幅は -0.50%〜+0.22%。直近 30 日は -0.13%〜+0.10%。終値どうしの比較なので、日中の一時的なずれは見ていない。
- **金のスポット価格とのずれ** は [[トークン化商品の比較]] を参照。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 XAUTUSDT | 約 8,250 XAUT (約 3,040 万 USDT) | 0.01 USDT (約 0.03bp) | 価格 0.01 / 数量 0.001 / 最小約定代金 5 USDT |
| Bybit 先物 XAUTUSDT | 約 7,510 XAUT (約 2,770 万 USDT) | 0.01 USDT | 価格 0.01 / 数量 0.001 / 最小約定代金 5 USDT |
| Binance 現物 XAUTUSDT | 約 3,340 XAUT (約 1,230 万 USDT) | 0.01 USDT | 価格 0.01 / 数量 0.0001 / 最小約定代金 5 USDT |
| OKX 現物 XAUT-USDT | 約 1,930 XAUT (約 709 万 USDT) | 0.1 USDT | 未取得 |
| Bybit 現物 XAUTUSDT | 約 1,100 XAUT (約 407 万 USDT) | 0.01 USDT | 価格 0.01 / 数量 0.00001 / 最小約定代金 5 USDT |
| Hyperliquid 現物 XAUT0/USDC | 約 47 万 USD | 2.4 USD (約 6.5bp、1 回の取得) | 数量 0.01 XAUT0 |

- 取得時の価格は約 3,707 ドル。
- **perp があるのは Binance と Bybit。** Hyperliquid の perp の一覧に XAUT は無く (公開 API `metaAndAssetCtxs`)、OKX にも XAUT の無期限先物は無かった (`XAUT-USDT-SWAP` は「存在しない」と返る)。Coinbase Exchange にも XAUT-USD は無い。
- Hyperliquid で金を perp で持つなら PAXG ([[PAXG]]) か、HIP-3 の金 ([[実測結果]] の 5) になる。別の商品なので、値段も funding も別。
- Bybit 先物の建玉は約 31,800 XAUT (約 1.18 億ドル)。
- Binance の XAUT は新しい。現物 XAUTUSDT の日足は 2026-03-26 からで、先物の funding の設定も同じ日付。Bybit の先物は 2025-04-03 からある (`instruments-info` の `launchTime`)。
- Binance 現物 XAUTUSDT の直近 30 日の平均は 1 日あたり約 2,290 万 USDT。直近 90 日では平日が平均 2,990 万、土日が 1,140 万 USDT で、**週末は約 6 割薄い**。
- 国内では、bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の公開 API に XAUT の円建ての組は無かった (2026-12-12 に確認)。販売所だけの扱いは見ていない。DEX (Uniswap V3 型) の XAUt/USDT プールの様子は [[実測結果]] の 9 にある。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/XAUT-USD` (404)、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`spotMetaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

**Bybit 先物 XAUTUSDT** の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11) から計算。Binance の日足は 2026-03-26 からしか無く 1 年に足りないので、Bybit で代えた。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 33% | 0 日 | 0.24 | 0.09 |
| 直近 90 日 | 約 25% | 0 日 | 0.28 | 0.12 |
| 直近 365 日 | 約 30% | 4 日 | 0.38 | 0.23 |

- Binance 現物 XAUTUSDT で同じ計算をすると、30 日は約 33%・相関 0.24、90 日は約 25%・相関 0.28 で、Bybit とほぼ同じ。Bybit 現物でも 365 日は約 30%・相関 0.38。
- 直近 365 日の高値は 5,607.9 USDT (2026-01-28)、安値は 3,423.55 USDT (2026-11-25)。期間の始めから終わりで -13.3%。
- 大きく動いた日: 2026-01-28 に +6.7%、01-30 に -10.1% (BTC はどちらもほぼ横ばい)。2026-02-05 に -6.8% (BTC -14.0%)、02-06 に +5.2% (BTC +12.2%)。日付も幅も [[PAXG]] とそろっている。
- 365 日の相関 0.38 は、2026-02-05〜06 のように BTC と一緒に大きく動いた数日に引っぱられている (推測。日を除いた計算はしていない)。
- 直近 30 日は 2026-12 初めの BTC の急落 (12-03 に -10.3%、12-04 に -13.9%) を含むが、XAUT はその 2 日に +2.2%、+1.0% と上げた (PAXG も同じ)。一方 12-10 は BTC -7.0% の日に XAUT も -3.9%。
- **週末:** 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は平日 1.16%、土日 0.41% (Binance 現物)。週末はほとんど動かない。週末の離れの扱いは [[PAXG]] と [[bot試作ログ]] を参照 (XAUT では試していない)。

## 先物の資金調達率 (funding)

Hyperliquid に XAUT の perp は無いので、Binance と Bybit で測った。どちらも 4 時間ごと。

実測 (2026-09-13 04:00〜2026-12-12 00:00 UTC。どちらも 540 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Binance 先物 (4 時間ごと) | 直近 90 日 | 0.00287% | 約 6.3% | 14% |
| | 直近 30 日 | 0.00238% | 約 5.2% | 23% |
| | 直近 7 日 | 0.00248% | 約 5.4% | 29% |
| Bybit 先物 (4 時間ごと) | 直近 90 日 | 0.00253% | 約 5.5% | 22% |
| | 直近 30 日 | 0.00207% | 約 4.5% | 27% |
| | 直近 7 日 | 0.00227% | 約 5.0% | 26% |

- どちらの場も、90 日の最大は 0.005%/回 (= 8 時間 0.01% の金利分を 4 時間に直した値。年率約 11%)。それより上には振れていない。最小は Binance が -0.0050%/回、Bybit が -0.0110%/回。
- 上下限は Binance が 1 回あたり ±2% (`fundingInfo`)、Bybit が ±0.58% (`instruments-info`)。
- 水準は PAXG の perp とほぼ同じ ([[PAXG]] の Binance 先物は年率 4〜7%)。
- **金を買い持ちする費用として見ると高い。** 平常時は年率 5〜6% を払う。現物の XAUT には保管料の項目が無いので、長く持つなら perp より現物の方が安い (推測。現物側の売買手数料と滑りは比べていない)。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **引き換えで値段を合わせられるのは大口だけ。** 金に替えられるのは 430 枚 (約 160 万ドル) 単位で、本人確認も要る。ふつうは市場で売るしかないので、売り手が偏ったときにトークンの値段が金から離れる余地がある (推測。実際のずれは [[トークン化商品の比較]])。
- **PAXG とは別の発行者・別の国。** 値動きはほぼ同じでも、発行者に何かあったときの影響は別々に来る。片方を買ってもう片方を売る形は、ふだんは値動きが消えるが、発行者の事故では消えない (推測)。
- **凍結されうる。** 規約に、発行者がトークンを凍結しアドレスを締め出す権限がある。
- **チェーンを取り違えない。** Ethereum の XAUt と、ほかのチェーンの XAUt0 は別のトークン。Hyperliquid の現物は XAUT0 で、24h は約 47 万ドルと薄く、最良気配の幅も約 6.5bp あった。
- **週末は薄くて静か。** 週末の出来高は平日の約 4 割。金の本市場が閉まっている間に動いた分が月曜にどうなるかは、PAXG では「戻るより続く側」だった ([[bot試作ログ]])。
- **金の材料で動く。** BTC との相関が低いので、BTC と逆に持って値動きを消すことはできない。
- **Binance の履歴は短い。** 現物・先物とも 2026-03-26 から。長い期間を見るときは Bybit の足を使う。
- **場ごとに perp の有無が違う。** Binance と Bybit にはあり、Hyperliquid と OKX には無い。
- **最小注文。** Binance と Bybit は 5 USDT 以上。1 枚が約 3,700 ドルなので、先物の数量の刻み 0.001 は約 3.7 ドル分。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://gold.tether.to/ (利用規約「Gold Token Terms of Sale and Service」と料金表「Gold Token Fee Schedule」。サイトが配信している本文を読んだ。2026-12-12 に別の担当も同じ本文で照合)
- https://app.tether.to/transparency.json (Tether の公開値。XAUt のチェーンごとの発行量)
- https://www.paxos.com/pax-gold (PAXG の発行者・監督・保管料)

二次情報 (2026-12-12 に確認):

- https://www.theblock.co/post/356727/xaut0-tether-gold-omnichain-ton (XAUt0 の運営。検索結果の要約で確認)
- https://defillama.com/rwa/asset/xaut0 (XAUt0 の対応チェーン。ページは直接取得できず、検索結果の要約で確認)
- https://support.paxos.com/articles/2899561282-pax-gold-fees (PAXG の引き換えの条件。ページは直接取得できず、検索結果の要約で確認)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量と時価総額)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages4.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (XAUTUSDT・PAXGUSDT・BTCUSDT の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`
- Bybit: `https://api.bybit.com/v5/market/kline` (先物と現物の XAUTUSDT・BTCUSDT の日足 366 本)、`/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`spotMetaAndAssetCtxs`、`l2Book`)

## 検証

2026-12-12 (別の担当が数字・日付・記述を出典と公開 API で照合)

- 計算: `scripts/pages4.py` の計算 (Bybit の日足への差し替えを含む) が決まりどおりなのを確かめ、Bybit 先物と Binance 現物の XAUTUSDT・BTCUSDT の日足、Binance の funding を自分で取り直した。表の値 (ボラ・相関・ベータ・週末の代金と値動き・funding) はすべて合った。
- 記述: 利用規約と料金表の本文で、発行者 (2025-01-27 にエルサルバドルへ移転)、同国の当局の認可、最小 50 枚・手数料 0.25%・確認料 150 USDT、430 枚単位の引き換え、スイス国内での受け渡し、凍結と締め出しの権限、London Good Delivery の延べ棒を照合して一致。Tether の公開値 (Ethereum 827,417.63 枚・BNB Chain 14,948.324 枚、2026-12-07 23:30 UTC) も一致。
- 直したもの: 利用規約の更新日を足した。国内の扱いを「未確認」から「5 社に円の組なし」に。BNB Chain の分が内数かどうか、保管場所は未確認のまま。
