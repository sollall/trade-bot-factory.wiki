# LINK (チェーンリンク)

確認日: 2026-12-06 (実測値はすべて 2026-12-06 11:30 UTC ごろに取得)

## ひとことで

- Chainlink というオラクル網 (ブロックチェーンの外の価格などをチェーンに届ける仕組み) の通貨。このリポジトリでは Hyperliquid の無期限先物 (perp) の銘柄として出てくる。
- BTC より荒く、Hyperliquid では板がかなり薄い。Hyperliquid の 24h 出来高は約 980 万 USD で、BTC の約 500 分の 1。上位 20 段の買い板は合計で 1〜2 万 USD しかなかった (実測)。
- 値動きは BTC・ETH とほぼ一緒に動く (直近 365 日の日次の相関は BTC と 0.81、ETH と 0.86)。ただし LINK だけが 10% 動く日もある。
- Hyperliquid の funding は、平常時は BTC と同じく「買い持ちが 1 時間に 0.00125% 払う」に張り付く。直近 30 日は下げ相場でマイナスの時間が増えた。

## 何のための通貨か

- Chainlink は、価格・準備金の証明・金利などのデータを多くの情報源から集め、複数のノードの網 (分散型オラクル網) でまとめてチェーンに載せる仕組み。貸し借りの市場やステーブルコインが担保の値付けに使う。[Chainlink Docs: Data Feeds](https://docs.chain.link/data-feeds)
- LINK は、そのサービスを動かすノード運営者などへの支払いに使う標準の通貨。[Chainlink Docs: LINK Token Contracts](https://docs.chain.link/resources/link-token-contracts)
- 利用者は LINK 以外 (ほかの暗号資産や法定通貨) でも料金を払える。この仕組みを Payment Abstraction と呼び、受け取った料金は LINK に替えられる。[Chainlink Docs: LINK Token Contracts](https://docs.chain.link/resources/link-token-contracts)、[chain.link/economics](https://chain.link/economics)
- 規格は ERC-677 (ERC-20 を引き継ぎ、送金にデータを添えられる)。小数は 18 桁。Ethereum 上のアドレスは `0x514910771AF9Ca656af840dff83E8264EcF986CA`。[Chainlink Docs: LINK Token Contracts](https://docs.chain.link/resources/link-token-contracts)
- **チェーンごとに LINK は別物のことがある。** 公式文書は、BNB Chain のブリッジ経由の LINK は ERC-677 ではなく、Chainlink のサービスにはそのまま使えないと書いている。先物の売買には関係しないが、現物を動かすときは注意。
- **供給**: 上限は 10 億 LINK。流通は「767 M+」(7.67 億超) と公式サイトにある。残りがいつ・どう出てくるかの予定は未確認。[chain.link/economics](https://chain.link/economics)
- **ステーキング** (v0.2): 枠は合計 4,500 万 LINK で、うち 4,087.5 万 LINK が一般の参加者向け、残りがノード運営者向け。報酬は基本で年 4.5% (LINK 建て)。引き出すには 28 日待ち、そのあと 7 日のあいだに受け取る。一般の参加者は 1 アドレス 15,000 LINK まで。ノード運営者は条件を満たせなかったとき預けた LINK を削られる (スラッシング) が、一般の参加者は v0.2 では対象外。公式サイトの表示では「42 M+」が預けられている。[chain.link/economics/staking](https://chain.link/economics/staking)
- **Chainlink Reserve**: 2025-08-07 に発表された、LINK をためておくオンチェーンの置き場 (Ethereum 上のコントラクト)。企業からの売上 (オフチェーン) とオンチェーンの利用料を、Payment Abstraction で LINK に替えて積む。公式は「数年は引き出しを見込んでいない」と書いている。公式サイトの表示では残高は「5 M+」(500 万 LINK 超)。[Chainlink Blog: Chainlink Reserve](https://chain.link/blog/chainlink-reserve-strategic-link-reserve)、[chain.link/economics](https://chain.link/economics)
- Reserve とステーキングを合わせても 4,700 万 LINK ほどで、流通 7.67 億の約 6%。売買に出てこない分としては小さい (公式サイトの表示値からの単純な計算)。
- 確かめ方の注: docs.chain.link の 2 ページは本文を直接取得して該当の文を読んだ。chain.link の 3 ページ (economics、staking、Reserve のブログ) は要約ツール経由で読んでおり、数字を原文と 1 字ずつは照合できていない。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 LINKUSDT (USDT 建て perp) | 約 2,093 万 LINK (約 1.51 億 USDT) | 0.001 USDT (約 1.3bp) | 未確認 (先物の刻みは読んでいない) |
| Binance 現物 LINKUSDT | 約 406 万 LINK (約 2,930 万 USDT) | 0.001 USDT (約 1.3bp) | 価格 0.001 / 数量 0.01 LINK / 最小約定代金 5 USDT |
| Coinbase 現物 LINK-USD | 約 189 万 LINK (約 1,400 万 USD。枚数 × 取得時の価格で概算) | 0.003 USD (約 4bp、1 回の取得) | 未確認 |
| Hyperliquid LINK perp | 約 137 万 LINK (約 980 万 USD) | 0.0004〜0.0008 USD (約 0.5〜1.1bp、3 回の取得) | 価格 0.0001 USD (取得時の水準で) / 数量 0.1 LINK / 最小の注文代金 10 USD / 最大レバレッジ 10 倍 |

- 取得時の価格は約 7.42 ドル。前日 (2026-12-05) に直近 365 日の安値 6.858 USDT を付けた直後で、荒れた直後の数字。出来高は普段より多い可能性がある。
- いちばん売買が多いのは Binance の先物で、Binance 現物の約 5 倍、Hyperliquid の約 15 倍。価格が決まる場は Binance の先物だと見てよい (ほかの取引所は測っていないので、全体での順位は未確認)。
- Binance 現物 LINKUSDT の 1 日あたりの平均は、直近 30 日で約 1,990 万 USDT、直近 365 日で約 2,660 万 USDT。直近 90 日では平日が平均 3,040 万、土日が 2,060 万 USDT で、週末は約 3 割薄い。
- Hyperliquid では、24h 出来高で 235 銘柄中 24 番目 (取得時)。BTC (約 52.7 億 USD) の約 540 分の 1、ETH (約 16.9 億 USD) の約 170 分の 1。
- Hyperliquid LINK perp の建玉は約 287 万 LINK (約 2,130 万 USD)。Binance 先物の建玉は約 708 万 LINK (約 5,260 万 USD)。
- Hyperliquid の板 (上位 20 段、数秒おきに 3 回取得): 買いの合計が約 0.9 万〜1.6 万 USD、売りの合計が約 7.8 万 USD。20 段目は仲値から約 5〜7bp の位置。最良気配に置かれた数量は 5〜78 LINK (約 40〜580 USD) しかない回があった。偏りと厚みは常に動く。
- 出典 (公開 API): Binance 現物 `GET /api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines` (`https://data-api.binance.vision`)、Binance 先物 `GET /fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/openInterest` (`https://fapi.binance.com`)、Coinbase Exchange `GET /products/LINK-USD/stats`・`/ticker` (`https://api.exchange.coinbase.com`)、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 LINKUSDT・BTCUSDT・ETHUSDT の日足終値 (UTC 0 時区切り、2026-12-05 まで) から計算。ボラティリティは対数収益率の標準偏差を 365 日換算。日数・相関・ベータは終値どうしの普通の騰落率で計算した。ベータは「BTC (ETH) が 1% 動いた日に LINK が平均で何 % 動いたか」。

| 期間 | LINK のボラティリティ (年率) | BTC | ETH | 1 日で 5% 超動いた日数 | 10% 超 |
|---|---|---|---|---|---|
| 直近 30 日 | 約 72% | 約 71% | 約 69% | 3 日 | 1 日 |
| 直近 90 日 | 約 73% | 約 53% | 約 56% | 16 日 | 3 日 |
| 直近 365 日 | 約 65% | 約 47% | 約 61% | 45 日 | 8 日 |

| 期間 | BTC との相関 | BTC に対するベータ | ETH との相関 | ETH に対するベータ | 期間の騰落率 (LINK / BTC / ETH) |
|---|---|---|---|---|---|
| 直近 30 日 | 0.80 | 0.82 | 0.89 | 0.93 | -32% / -43% / -41% |
| 直近 90 日 | 0.68 | 0.95 | 0.77 | 1.01 | -45% / -46% / -47% |
| 直近 365 日 | 0.81 | 1.12 | 0.86 | 0.92 | -46% / -52% / -56% |

- 相場の状況: どの期間も全体が大きく下げた局面。直近 365 日で BTC は約半値。上げ相場での数字ではない。
- 1 年で見ると BTC の約 1.4 倍荒い (65% 対 47%)。5% 超動いた日は 45 日で、BTC (同じ期間で 19 日、[[BTC]]) の 2 倍以上。
- BTC より ETH に近い動きをする (相関もボラティリティの水準も ETH 寄り)。
- 直近 30 日はベータが 1 を下回った。BTC が大きく下げたわりに LINK の下げが小さかった期間で、ベータは期間によって 0.8〜1.1 と動く。固定の値として扱わない。
- 直近 365 日の高値は 15.777 USDT (2026-09-29)、安値は 6.858 USDT (2026-12-05)。2 か月あまりで半値以下。
- LINK だけが動く日がある。2026-10-29 は LINK -10.1% に対し BTC -4.1%。2026-09-28 は LINK +10.2% に対し BTC -1.2%。2026-09-06 は LINK +9.8% に対し BTC +0.6%。原因は未確認。
- 直近 365 日で大きく動いた日 (終値どうし): 2026-02-05 に -14.4% (BTC -14.0%)、翌 02-06 に +12.1% (BTC +12.2%)、2026-02-25 に +13.2% (BTC +6.1%)、2026-12-04 に -12.0% (BTC -13.9%)。
- 日中の安値は終値よりずっと深いことがある。2026-12-04 は終値では -12.0% だが、安値は前日終値から -19.4%。

### 過去の大きな値動き (日足 999 本、2024-03-12 から 2026-12-05)

| 日付 (UTC) | LINK の騰落率 (終値) | 同じ日の BTC | 日中の安値 (前日終値比) | 原因 |
|---|---|---|---|---|
| 2025-10-10 | -21.3% | -7.3% | -64.1% | 米国の対中関税の表明をきっかけにした市場全体の清算 (下の注) |
| 2025-03-03 | -17.0% | -8.5% | -17.6% | 未確認 |
| 2024-12-09 | -14.7% | -3.8% | -25.0% | 未確認 |
| 2026-02-05 | -14.4% | -14.0% | -15.1% | 未確認 |
| 2024-08-05 | -12.8% | -7.1% | -25.7% | 未確認 |
| 2024-12-02 | +33.4% | -1.4% | — | 未確認 (下の注) |
| 2024-12-12 | +21.0% | -1.1% | — | World Liberty Financial による LINK の購入の報道など (下の注) |

- **2025-10-10**: Galaxy の調査記事 (2025-10-15) によると、20:50 UTC のトランプ大統領の投稿 (中国に 100% の関税) をきっかけに、約 24 時間で 190 億ドル超が清算された。複数の場で ADL (儲かっている側の建玉の強制決済) が動き、Binance では一部の銘柄 (wBETH、BNSOL、USDe) が一瞬だけ極端な安値を付けた。記事は LINK には触れていない。Binance 現物の LINKUSDT の日足では、安値が前日終値より 64% 低く、終値は -21% まで戻している。一瞬だけ板が抜けた形で、その場だけの値である可能性がある (ほかの場の LINK の安値は未確認)。[Galaxy Research](https://www.galaxy.com/insights/research/cryptos-flash-crash-liquidation-binance-adl-auto-deleveraging)、[[Hyperliquid]]
- **2024-12-12**: FXStreet の記事 (2024-12-12) は、World Liberty Financial のウォレットが 100 万ドルで 41,335 LINK を買ったこと (Lookonchain のデータ)、Emirates NBD との提携、CCIP の Ronin 対応、Coinbase の Project Diamond の採用を材料に挙げている。[FXStreet](https://www.fxstreet.com/cryptocurrencies/news/chainlink-surges-amid-world-liberty-purchase-emirates-nbd-partnership-and-ccip-launch-on-ronin-network-202412121018)
- **2024-12-02**: 原因は未確認。検索で出てきた報道は大口の買い、提携の発表、取引件数の増加など別々の材料を挙げていて 1 つに決まらず、記事の本文も開いて確かめていない。BTC が動いていない日に LINK だけが 33% 上げた、という事実だけを載せる。
- 数字はすべて実測。原因は報道 (二次情報) で、「同じ日にこういう材料があった」という以上のことは言えない。ほかの日の原因は調べていない。
- BTC が 4% も動いていない日に LINK が 15〜33% 動いた例が、999 日で 3 回ある (2024-12-02、2024-12-09、2024-12-12)。LINK だけの材料で大きく動くことがある。

## 先物の資金調達率 (funding)

仕組みは場ごとに違う。Hyperliquid は 1 時間ごと ([[Hyperliquid]]、[[BTC]])、Binance の LINKUSDT は 8 時間ごと (公開 API `fundingInfo` の `fundingIntervalHours` が 8、上限と下限は ±0.375%。直近 365 日の履歴の間隔もすべて 8 時間だった)。

Hyperliquid LINK perp (実測。`fundingHistory`、2025-12-06 12:00 から 2026-12-06 11:00 UTC の 8,760 時間分):

| 期間 | 平均 (1 時間あたり) | 年率換算 | マイナスだった時間の割合 | ちょうど 0.00125%/時の割合 |
|---|---|---|---|---|
| 直近 365 日 | 0.00105% | 約 9.2% | 9% | 71% |
| 直近 90 日 | 0.00086% | 約 7.6% | 14% | 61% |
| 直近 30 日 | 0.00053% | 約 4.7% | 24% | 46% |
| 直近 7 日 | 0.00074% | 約 6.5% | 17% | 54% |

- 平常時は 0.00125%/時 (金利分だけ。年率で約 11%) に張り付き、買い持ちが払い続ける。BTC と同じ形。
- 365 日の最大は +0.0302%/時 (2026-08-22 05:00 UTC)、最小は -0.0060%/時 (2026-12-05 00:00 UTC、安値を付けた日)。上限の 0.5%/時にはまったく届いていない。
- 直近 30 日は最大でも 0.00125%/時で、上に振れた時間がない。下げ局面でマイナス (売り持ちが払う) の時間が 4 分の 1 近くまで増えた。
- 取得時の率は +0.00004%/時で、プレミアムは -0.046% (perp がオラクル価格より安い)。

Binance 先物 LINKUSDT (実測。`GET /fapi/v1/fundingRate`、2025-12-06 から 2026-12-06 08:00 UTC の 1,096 回分):

| 期間 | 平均 (8 時間あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|
| 直近 365 日 | 0.0043% | 約 4.7% | 21% |
| 直近 90 日 | 0.0047% | 約 5.1% | 19% |
| 直近 30 日 | 0.0045% | 約 4.9% | 23% |
| 直近 7 日 | 0.0056% | 約 6.5% | 14% |

- 365 日の最大は +0.01%/8 時間 (金利分ちょうど。全体の 26% の回がこの値)、最小は -0.0232%/8 時間。0.01% を超えた回は 1 度もない。
- 同じ 365 日で、買い持ちの払いは Hyperliquid が年率約 9.2%、Binance が約 4.7%。Hyperliquid のほうが約 2 倍高い。金利分が Hyperliquid は年率約 11%、Binance は 0.01% × 3 回 × 365 日で約 11% と同じなのに差が出るのは、Binance のほうが金利分より低い回が多かったため (理由は未確認)。
- 年率換算は、Hyperliquid は平均 × 24 × 365、Binance は平均 × 3 × 365 の単純な掛け算。将来の率を約束するものではない。

## bot で扱うときの注意

- **Hyperliquid での仕様 (公開 API `meta`、2026-12-06 取得)。** `szDecimals` は 1 (数量は 0.1 LINK 刻み)。最大レバレッジは 10 倍。建玉が 2,000 万 USD 以上の部分は 5 倍 (証拠金の表 `tiered 10x (2)`)。維持証拠金は最大レバレッジでの必要証拠金の半分なので、10 倍の段で 5% ([[Hyperliquid]])。BTC (40 倍、1.25%) よりずっと早く清算にかかる。
- **価格の刻みは固定ではない。** 有効数字 5 桁まで、かつ小数は 6 − szDecimals = 5 桁まで。10 ドル未満 (取得時は 7.42 ドル) では有効数字 5 桁の制限で 0.0001 ドル刻み (約 0.13bp)。10 ドル以上 100 ドル未満では 0.001 ドル刻みに変わる。直近 365 日の高値は 15.8 ドルなので、この 1 年の間に刻みが変わる水準をまたいでいる。固定の刻みで丸めず、`meta` と価格から計算する。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件の代金が 10 USD 以上。7.42 ドルなら 1.4 LINK 以上 (0.1 LINK 刻みなので切り上げる)。Binance 現物は数量 0.01 LINK かつ代金 5 USDT 以上。
- **板が薄い。** Hyperliquid の上位 20 段は片側 1 万〜8 万 USD ほどで、最良気配には数十〜数百 USD しか無いことがある。数千 USD の成行でも数 bp 滑る前提にする。BTC の板 (上位 20 段で 100 万〜570 万 USD、[[BTC]]) とは 2 桁違う。厚みは 3 回の取得だけの値で、時間帯による違いは未確認。
- **気配の幅より手数料のほうが大きい。** 気配の幅は約 0.5〜1bp。Hyperliquid の手数料は最下位の段で taker 0.045% (4.5bp)、maker 0.015% (1.5bp) ([[Hyperliquid]])。
- **価格は Binance の先物で決まると見ておく。** 出来高は Hyperliquid の約 15 倍。Hyperliquid の値は遅れて付いていく側になりやすい (遅れの大きさは測っていない。未確認)。
- **funding は毎時かかる。** 平常時の買い持ちは年率 11% 前後の持ち越し費用。荒れた日は向きが変わる。
- **BTC と一緒に動く。** 相関は 0.7〜0.8。BTC と LINK を両方持っても、分散にはあまりならない。一方で LINK だけが 10% 動く日が年に数回あるので、BTC を当てにしたヘッジは外れることがある。
- **1 日で 10% 超動く日が年に 8 日あった。** 日中の安値はさらに深い (2025-10-10 は Binance 現物で前日終値比 -64%)。最大 10 倍のレバレッジでは 1 日で清算に届く幅。損切りの幅と注文の大きさはそれを前提にする。
- **週末は薄い。** Binance 現物の出来高は週末に約 3 割落ちる。
- **日足の区切り。** ここでの日足は UTC 0 時区切り。場や API で区切りが違うと数字がずれる。

## 出典

一次情報 (2026-12-06 に確認):

- https://docs.chain.link/data-feeds (オラクル網の説明。本文を直接取得)
- https://docs.chain.link/resources/link-token-contracts (LINK の用途、規格、小数、アドレス。本文を直接取得)
- https://chain.link/economics (供給の上限、流通、ステーキングと Reserve の残高の表示。要約ツール経由)
- https://chain.link/economics/staking (ステーキング v0.2 の枠、報酬、引き出し。要約ツール経由)
- https://chain.link/blog/chainlink-reserve-strategic-link-reserve (Chainlink Reserve、2025-08-07。要約ツール経由)
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size (刻みの決まり。このページでは開き直しておらず、[[Hyperliquid]] のページの記述を参照)

二次情報 (2026-12-06 に確認。どちらも要約ツール経由):

- https://www.galaxy.com/insights/research/cryptos-flash-crash-liquidation-binance-adl-auto-deleveraging (2025-10-10 の急落)
- https://www.fxstreet.com/cryptocurrencies/news/chainlink-surges-amid-world-liberty-purchase-emirates-nbd-partnership-and-ccip-launch-on-ronin-network-202412121018 (2024-12-12 の上げ)

実測に使った公開 API (読み取りだけ、認証なし):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (LINKUSDT・BTCUSDT・ETHUSDT、日足 1,000 本)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/openInterest`、`/premiumIndex`、`/fundingInfo`、`/fundingRate` (LINKUSDT)
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/LINK-USD/stats`、`/ticker`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`fundingHistory`、`l2Book`)

## 検証

未検証
