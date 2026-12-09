# USDC (USD Coin)

確認日: 2026-12-10 (実測値は 2026-12-09 21:11〜21:20 UTC ごろに取得)

## ひとことで

- 米国の Circle が出す、1 USDC = 1 米ドルを目指すステーブルコイン。流通は約 670〜700 億ドルで、USDT (約 1,720 億ドル) に次ぐ 2 番手。
- **Hyperliquid の証拠金は USDC。** このリポジトリの先物の損益は、実際には USDC 建てで動く。
- 1:1 で直接ドルに換えられるのは機関 (Circle Mint) だけ。個人は取引所で売るしかなく、市場の値は 1 ドルから少し外れうる。
- **2023-03-11 に 0.88 ドル台まで外れた** (SVB 破綻で準備金の約 8% が引き出せなくなった。Binance USDCUSDT の 1 時間足で安値 0.882、実測)。2 日ほどで戻った。
- 平常時は USDT より少し高く取引される (Binance USDCUSDT の直近 90 日の日足終値は 1.00002〜1.00225、平均 1.0008、実測)。

## 何のための通貨か

- **発行体:** Circle の規制下の子会社。公式は Circle Internet Financial, LLC (ニューヨーク州金融サービス局の送金業の免許) と Circle International Bermuda Limited (バミューダ金融庁の免許) を挙げる。[circle.com/usdc](https://www.circle.com/usdc)
- **裏付け:** 「流動性の高い現金と現金同等物で 100% 裏付け」と公式。大半は Circle Reserve Fund (USDXX。SEC に登録された政府系 MMF、運用は BlackRock) に置き、残りは主に大手銀行の預金。[circle.com/usdc](https://www.circle.com/usdc)、[Circle Transparency](https://www.circle.com/transparency)
- **開示:** 準備金の中身は週に 1 回、発行と償還の流れと一緒に公開。四大監査法人の 1 つによる月次の保証報告 (attestation)。確認時の透明性ページは 2026-12-03 時点の数字を示していたが、金額の欄は自動の取得では読めなかった。公式の USDC ページには流通 672 億ドル (2026-12-03 時点) とある。[Circle Transparency](https://www.circle.com/transparency)
  - 保証報告は監査 (audit) ではなく、ある時点の残高の確認。確認時、リンクが張られた最新の報告は 2026 年 10 月分 (11 月・12 月分はまだリンク無し)。
- **償還の仕組み:** Circle Mint の口座を持つ取引所・機関投資家・銀行などが、USDC を 1:1 で米ドルに直接換えられる。**個人や小さな事業者は Mint を使えない** (公式の文面)。個人は取引所やウォレット経由で売る。[circle.com/usdc](https://www.circle.com/usdc)
- **チェーン:** 多くのチェーンで Circle が直接発行する (ブリッジで包んだものではない)。チェーン間は CCTP (元のチェーンで燃やして先のチェーンで発行) で 1:1 で動かせる。流通の内訳 (DefiLlama、2026-12-09 取得): Ethereum 約 432 億、Solana 約 67 億、Hyperliquid L1 約 57 億、Base 約 41 億、Arbitrum 約 22 億ドル。
- **Hyperliquid:** Circle は 2025-07-31 に Hyperliquid でのネイティブ発行と CCTP を発表し、2025-09-16 に HyperEVM から始めたと報じられている。[The Block](https://www.theblock.co/news/markets/2025-09-16-circle-launches-usdc-natively-on-hyperliquid-370946)、[Circle: USDC on HyperEVM](https://www.circle.com/multi-chain-usdc/hyperevm)

## 過去のペッグ外れ

| 時期 | きっかけ | 深さ | 戻り | 出典 |
|---|---|---|---|---|
| 2023-03-10〜13 | 準備金のうち 33 億ドル (約 8%) が破綻した Silicon Valley Bank に残っていると Circle が 03-10 夜に公表 | Binance USDCUSDT の 1 時間足で安値 **0.882** (2023-03-11 14:00 UTC の足)。日足の終値は 03-11 が 0.9592、03-12 が 0.9848、03-13 が 0.9949 (実測)。報道では最安 0.8774 ドル | 03-12 に米当局が預金の全額保護を発表、Circle は 33 億ドルが翌朝に引き出せると告知。03-16 には終値 0.9975 まで戻った (実測) | [Circle 公式 (2023-03-12/13)](https://www.circle.com/pressroom/3-3-billion-of-usdc-reserve-risk-removed-dollar-de-peg-closes)、[The Block](https://www.theblock.co/news/business/2023-03-10-circle-says-3-3-billion-of-usdc-reserves-are-with-silicon-valley-bank-218971)、[CoinDesk](https://www.coindesk.com/business/2023/03/11/circle-confirms-33b-of-usdcs-cash-reserves-stuck-at-failed-silicon-valley-bank) |
| 2022-05 (UST 崩壊のころ) | USDC ではなく USDT 側が売られた | USDCUSDT の日足終値は 1.006 (05-11)、1.003 (05-12)。1 時間足の高値 3.99 (05-11 20:00 UTC の足) は一瞬の約定で、実際の値動きとは見ない (実測) | 数日で 1.001 前後 | Binance 公開 API (下の「出典」) |

- 2023-03 のとき、Circle の公表では準備金の 77% (324 億ドル) が短期の米国債、23% (97 億ドル) が現金で、現金は主に BNY Mellon に移したとある。[Circle 公式](https://www.circle.com/pressroom/3-3-billion-of-usdc-reserve-risk-removed-dollar-de-peg-closes)
- 外れたのは週末 (銀行が閉まっていて、1:1 の償還が動かない時間)。土日に銀行の問題が起きると戻りが遅い、という形だった。
- 2023-03 は Binance の USDCUSDT (USDT 建て) の値。米ドル建ての値はこのページでは取っていない (Coinbase には USDC-USD の板が無い。下の注意)。

## 流動性と主な取引の場 (実測)

| 場 | ペア | 24h / 30 日の代金 | 最良気配 | 刻み・最小 |
|---|---|---|---|---|
| Binance 現物 | USDCUSDT | 24h 約 19.2 億 USDT、直近 30 日の平均 1 日 約 18.3 億 USDT | 買い 1.00023 / 売り 1.00024 (幅 0.1bp) | 価格 0.00001 / 数量 1 USDC / 最小 5 USDT |
| Coinbase Exchange | USDT-USDC | 24h 約 376 万 USDT | 未取得 | 価格 0.0001 / 数量 0.01 / 成行の最小 1 |
| Hyperliquid | 証拠金そのもの | — | — | — |

- Coinbase では USDC は口座の中で米ドルと 1:1 で扱われ、`USDC-USD` という商品は無い (`GET /products/USDC-USD` は 404)。
- 取得時の Binance USDCUSDT は 1.00024 (24h の高値 1.00077、安値 1.00015)。直近 90 日 (2026-09-11〜12-09) の日足は、終値が 1.00002〜1.00225、安値の最小 0.9998、高値の最大 1.02125 (一瞬の約定)。USDC は USDT より 0.1〜0.2% 高い時期が続いている。
- 出典 (公開 API): Binance `GET /api/v3/ticker/24hr`・`/ticker/bookTicker`・`/klines`・`/exchangeInfo` (`https://data-api.binance.vision`)、Coinbase `GET /products/USDT-USDC`・`/stats`、DefiLlama `https://stablecoins.llama.fi/stablecoins`

## 値動きの癖

- 価値は米ドルに連動するように作られているので、BTC との連動やボラティリティは該当しない。見るのは「1 ドルからどれだけ外れるか」と「USDT との差」。
- 平常時の外れは 0.1% 以下。大きく外れるのは、発行体や準備金の預け先に不安が出たときで、2023-03 の 1 回だけ (このページで調べた範囲)。

## 先物の資金調達率 (funding)

- USDC そのものの無期限先物は主な場には無い (USDC は先物の証拠金・建値の側)。該当しない。
- Hyperliquid の funding の受け払いは USDC で行われる。[[Hyperliquid]]

## bot で扱うときの注意

- **「USD」と「USDT」と「USDC」を混ぜない。** Coinbase は USD 建て、Binance は USDT 建て、Hyperliquid は証拠金が USDC でオラクル価格は CEX の現物から作られる。普段は 0.1% 前後の差だが、2023-03 のように 10% 以上ずれることがある。場をまたぐ損益の計算と裁定の判定には、この差を入れる。
- **Hyperliquid の残高は USDC。** USDC がドルから外れると、建玉の損益が 0 でも口座の価値 (ドル換算) が動く。ペッグ外れの監視は、BTC の値動きとは別に要る。
- **週末に弱い。** 1:1 の償還は銀行が動く時間だけ。銀行の問題が週末に起きると、市場の値だけが先に動く。
- **USDT 建ての場との間で資金を動かすときは、換える費用がかかる。** Binance 現物の USDCUSDT にどの料率がかかるか (通常の 0.1% か、USDC 建ての別表か、キャンペーンか) は **未確認**。Coinbase Exchange のステーブルペアは maker 0% / taker 0.0045% と検索結果の抜粋にある (原文は **未確認**)。[[手数料の比較]]
- **日本からの扱い:** 国内では、電子決済手段等取引業者の登録を受けた業者だけが扱える。SBI VC トレードが USDC を扱っている (2026-03-19 に USDC のレンディングを始めたと報道: [Impress Watch](https://www.watch.impress.co.jp/docs/news/2094568.html))。登録番号と取り扱い開始日は **未確認**。 GMO コインと bitbank の公開 API の銘柄一覧 (2026-12-09 取得) に USDC は無い。国内で USDC を海外の場に送ることの可否・条件は **未確認**。
- **EU:** Circle は MiCA に対応した発行体として扱われ、Binance などが EEA の利用者向けに USDT を外したあとも USDC は残っている (報道による)。[Cointelegraph](https://cointelegraph.com/news/binance-delist-non-mica-stablecoins-eea-march-31)

## 出典

一次情報 (2026-12-10 に確認):

- https://www.circle.com/usdc (発行体、償還、裏付け、流通 672 億ドル (2026-12-03))
- https://www.circle.com/transparency (週次の開示、月次の保証報告。金額の欄は読めず)
- https://www.circle.com/pressroom/3-3-billion-of-usdc-reserve-risk-removed-dollar-de-peg-closes (2023-03-12 の公表)
- https://www.circle.com/multi-chain-usdc/hyperevm

二次情報 (報道):

- https://www.theblock.co/news/business/2023-03-10-circle-says-3-3-billion-of-usdc-reserves-are-with-silicon-valley-bank-218971
- https://www.coindesk.com/business/2023/03/11/circle-confirms-33b-of-usdcs-cash-reserves-stuck-at-failed-silicon-valley-bank
- https://www.theblock.co/news/markets/2025-09-16-circle-launches-usdc-natively-on-hyperliquid-370946
- https://www.watch.impress.co.jp/docs/news/2094568.html (SBI VC トレードの USDC)
- https://cointelegraph.com/news/binance-delist-non-mica-stablecoins-eea-march-31

実測に使った公開 API (読み取りだけ、認証なし、2026-12-09 21:11〜21:20 UTC):

- Binance: `https://data-api.binance.vision/api/v3/klines` (USDCUSDT の 1 時間足 2022-05・2023-03、日足 90 本)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/USDT-USDC`、`/stats`、`/products/USDC-USD` (404)
- DefiLlama: `https://stablecoins.llama.fi/stablecoins?includePrices=true` (流通量とチェーン別の内訳)
- GMO コイン `https://api.coin.z.com/public/v1/symbols`、bitbank `https://api.bitbank.cc/v1/spot/pairs` (銘柄一覧)
- スクリプト: `scripts/pages.py` (`stable_history`)

## 検証

未検証。
