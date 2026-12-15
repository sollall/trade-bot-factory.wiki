# USDC (USD Coin)

確認日: 2026-12-10 (実測値は 2026-12-09 21:11〜21:20 UTC ごろに取得)。2026-12-15 に追記 (「2026-12-15 追記」と書いた箇所。その実測値は 2026-12-14 22:17〜22:24 UTC ごろ、日本時間 12-15 07:17〜07:24 に取得)

## ひとことで

- 米国の Circle が出す、1 USDC = 1 米ドルを目指すステーブルコイン。流通は約 670〜700 億ドルで、USDT (約 1,720 億ドル) に次ぐ 2 番手。
- **Hyperliquid の証拠金は USDC。** このリポジトリの先物の損益は、実際には USDC 建てで動く。
- 1:1 で直接ドルに換えられるのは機関 (Circle Mint) だけ。個人は取引所で売るしかなく、市場の値は 1 ドルから少し外れうる。
- **2023-03-11 に 0.88 ドル台まで外れた** (SVB 破綻で準備金の約 8% が引き出せなくなった。Binance USDCUSDT の 1 時間足で安値 0.882、実測)。2 日ほどで戻った。
- 平常時は USDT より少し高く取引される (Binance USDCUSDT の直近 90 日の日足終値は 1.00002〜1.00225、平均 1.0008、実測)。
- **2026-12-15 追記:** 流通は 1 年で約 11% 減った (約 784 億 → 約 697 億ドル)。2023-03 の外れは、米ドル建ての板 (Bitstamp) では 1 時間足の安値 0.805 まであり、USDT 建ての 0.882 より深かった (実測)。相場の急落のときは USDT に対して一時的に安くなる (2025-10-10 に 0.985)。チェーンごとに入金の待ち時間が大きく違う。

## 何のための通貨か

- **発行体:** Circle の規制下の子会社。公式は Circle Internet Financial, LLC (ニューヨーク州金融サービス局の送金業の免許) と Circle International Bermuda Limited (バミューダ金融庁の免許) を挙げる。[circle.com/usdc](https://www.circle.com/usdc)
- **裏付け:** 「流動性の高い現金と現金同等物で 100% 裏付け」と公式。大半は Circle Reserve Fund (USDXX。SEC に登録された政府系 MMF、運用は BlackRock) に置き、残りは主に大手銀行の預金。[circle.com/usdc](https://www.circle.com/usdc)、[Circle Transparency](https://www.circle.com/transparency)
- **開示:** 準備金の中身は週に 1 回、発行と償還の流れと一緒に公開。四大監査法人の 1 つによる月次の保証報告 (attestation)。確認時の透明性ページは 2026-12-03 時点の数字を示していたが、金額の欄は自動の取得では読めなかった。公式の USDC ページには流通 672 億ドル (2026-12-03 時点) とある。[Circle Transparency](https://www.circle.com/transparency)
  - 保証報告は監査 (audit) ではなく、ある時点の残高の確認。確認時、リンクが張られた最新の報告は 2026 年 10 月分 (11 月・12 月分はまだリンク無し)。
- **償還の仕組み:** Circle Mint の口座を持つ取引所・機関投資家・銀行などが、USDC を 1:1 で米ドルに直接換えられる。**個人や小さな事業者は Mint を使えない** (公式の文面)。個人は取引所やウォレット経由で売る。[circle.com/usdc](https://www.circle.com/usdc)
- **チェーン:** 多くのチェーンで Circle が直接発行する (ブリッジで包んだものではない)。チェーン間は CCTP (元のチェーンで燃やして先のチェーンで発行) で 1:1 で動かせる。流通の内訳 (DefiLlama、2026-12-09 取得): Ethereum 約 432 億、Solana 約 67 億、Hyperliquid L1 約 57 億、Base 約 41 億、Arbitrum 約 22 億ドル。
- **Hyperliquid:** Circle は 2025-07-31 に Hyperliquid でのネイティブ発行と CCTP を発表し、2025-09-16 に HyperEVM から始めたと報じられている。[The Block](https://www.theblock.co/news/markets/2025-09-16-circle-launches-usdc-natively-on-hyperliquid-370946)、[Circle: USDC on HyperEVM](https://www.circle.com/multi-chain-usdc/hyperevm)

### 流通量の動きとチェーン間の移動 (2026-12-15 追記)

取得は 2026-12-14 22:17〜22:24 UTC (日本時間 12-15 07:17〜07:24)。

- **流通は減っている。** DefiLlama の日次の値で、2026-12-14 は約 697 億ドル。30 日前は約 692 億、90 日前は約 744 億、1 年前 (2025-12-14) は約 784 億、2 年前は約 420 億ドル。1 年で約 −11%。直近 30 日は横ばい。減った理由は調べていない (**未確認**)。同じ 1 年で USDT は約 −7% ([[USDT]])。
- **チェーンごとの内訳 (億ドル、DefiLlama、2026-12-14):** Ethereum 439.4、Solana 61.9、Hyperliquid L1 56.0、Base 40.8、Arbitrum 20.6、Arc 19.2、Polygon 15.1、BSC 14.9、Stellar 4.1、Sui 3.7、Avalanche 3.2、Aptos 2.2。Hyperliquid は Ethereum・Solana に次ぐ 3 番目で、全体の約 8%。
- **Ethereum のコントラクト** (`0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48`) を公開の RPC で読んだ値: `totalSupply` は約 467.8 億、全体の停止 (`paused`) は false。DefiLlama の Ethereum 分との差 約 28 億は、ほかのチェーンに橋渡しされた分の数え方の違いと見る (推測)。
- **CCTP の速さ。** Circle の文書は、速い方式 (Fast Transfer) を約 8〜20 秒、ふつうの方式 (Standard Transfer) を Ethereum と L2 で約 15〜19 分と書く。燃やして発行する方式なので、ブリッジの流動性プールは使わない。手数料の差は、読んだページには書かれていなかった (**未確認**)。[Circle Docs: CCTP](https://developers.circle.com/cctp) 対応するチェーンの一覧は [[チェーンの比較]] の「ブリッジ (USDC)」。
- **Hyperliquid への出し入れ** は [[Hyperliquid]] の「仕組み」(Arbitrum のブリッジ、最小 5 USDC)。
- 凍結の権限と実績、米国 (GENIUS 法) と EU (MiCA) の扱いは [[ステーブルコインの比較]]。ブリッジ版の USDC.e は [[ラップトークンの比較]]。

## 過去のペッグ外れ

| 時期 | きっかけ | 深さ | 戻り | 出典 |
|---|---|---|---|---|
| 2023-03-10〜13 | 準備金のうち 33 億ドル (約 8%) が破綻した Silicon Valley Bank に残っていると Circle が 03-10 夜に公表 | Binance USDCUSDT の 1 時間足で安値 **0.882** (2023-03-11 14:00 UTC の足)。日足の終値は 03-11 が 0.9592、03-12 が 0.9848、03-13 が 0.9949 (実測)。報道では最安 0.8774 ドル | 03-12 に米当局が預金の全額保護を発表、Circle は 33 億ドルが翌朝に引き出せると告知。03-16 には終値 0.9975 まで戻った (実測) | [Circle 公式 (2023-03-12/13)](https://www.circle.com/pressroom/3-3-billion-of-usdc-reserve-risk-removed-dollar-de-peg-closes)、[The Block](https://www.theblock.co/news/business/2023-03-10-circle-says-3-3-billion-of-usdc-reserves-are-with-silicon-valley-bank-218971)、[CoinDesk](https://www.coindesk.com/business/2023/03/11/circle-confirms-33b-of-usdcs-cash-reserves-stuck-at-failed-silicon-valley-bank) |
| 2022-05 (UST 崩壊のころ) | USDC ではなく USDT 側が売られた | USDCUSDT の日足終値は 1.006 (05-11)、1.003 (05-12)。1 時間足の高値 3.99 (05-11 20:00 UTC の足) は一瞬の約定で、実際の値動きとは見ない (実測) | 数日で 1.001 前後 | Binance 公開 API (下の「出典」) |

- 2023-03 のとき、Circle の公表では準備金の 77% (324 億ドル) が短期の米国債、23% (97 億ドル) が現金で、現金は主に BNY Mellon に移したとある。[Circle 公式](https://www.circle.com/pressroom/3-3-billion-of-usdc-reserve-risk-removed-dollar-de-peg-closes)
- 外れたのは週末 (銀行が閉まっていて、1:1 の償還が動かない時間)。土日に銀行の問題が起きると戻りが遅い、という形だった。
- 2023-03 は Binance の USDCUSDT (USDT 建て) の値。米ドル建ての値はこのページでは取っていない (Coinbase には USDC-USD の板が無い。下の注意)。 (2026-12-15 追記: Bitstamp の USDC/USD で取った。下の「米ドル建てで見た 2023-03」)

### 米ドル建てで見た 2023-03 と、そのあとの小さな外れ (2026-12-15 追記)

上で「米ドル建ての値は取っていない」とした点を、Bitstamp の USDC/USD (公開 API の 1 時間足) で埋めた。

- **2023-03-11 の米ドル建ての安値は 0.80526** (Bitstamp、07:00 UTC の足。その足の終値は 0.86267 で、これが 1 時間足の終値の最小)。06:00〜08:00 UTC の 3 本が安値 0.80〜0.83 で、09:00 以降は 0.87〜0.92、17:00 の足の終値で 0.95 に戻った。
  - Binance の USDCUSDT の安値 0.882 (14:00 UTC の足) より深く、時刻も早い。Bitstamp のこの板は、この日の 1 時間の売買が 30〜210 万 USDC で、Binance よりずっと薄い。
  - 同じ時間、USDT は米ドルに対して上に外れていた (Coinbase USDT-USD の 1 時間足の高値 1.02659、[[USDT]])。「USDC ÷ USDT」で見た外れには、USDT が高くなった分も入っている。
- **直近 1 年は静か。** Binance USDCUSDT の日足終値 (2025-12-14〜2026-12-14) は 0.99940〜1.00225、平均 1.00051。1 を下回って引けた日は 48 日あるが、直近 90 日は 1 日も無い (USDT のほうが安い状態が続いている)。

| 日付 (UTC) | 何が起きたか | Binance USDCUSDT (1 分足) |
|---|---|---|
| 2025-10-10 | 相場の急落 (約 190 億ドルの清算、[[Hyperliquid]]) | 21:46 に安値 **0.985**。10-10 12:00〜10-11 12:00 のあいだずっと 1 未満 (最大 0.9998)。USDC が売られたのではなく、USDT が米ドルに対して高くなった ([[USDT]]: Coinbase で最大 1.07) |
| 2026-02-05・06 | BTC が −14.0% の日とその翌日 | 1.0002〜1.0024。終値が 1.002 を超えた分は 2 日で 38 分 |
| 2026-12-03・04 | BTC が −10.3%、−13.9% の日 | 1.0008〜1.0018。12-04 23:09 に 1.02125 の約定が 1 つ (上の「高値の最大 1.02125」はこれ) |

- **急落の向きは一定ではない。** 2025-10-10 は USDT が高くなって USDCUSDT が下がり、2026-02 と 2026-12 は逆に少し上がった。この 3 つの期間で 1% を超える値が付いたのは、2025-10-10 の安値 (0.985) と 2026-12-04 の 1 つの約定 (1.02125) だけ。

## 流動性と主な取引の場 (実測)

| 場 | ペア | 24h / 30 日の代金 | 最良気配 | 刻み・最小 |
|---|---|---|---|---|
| Binance 現物 | USDCUSDT | 24h 約 19.2 億 USDT、直近 30 日の平均 1 日 約 18.3 億 USDT | 買い 1.00023 / 売り 1.00024 (幅 0.1bp) | 価格 0.00001 / 数量 1 USDC / 最小 5 USDT |
| Coinbase Exchange | USDT-USDC | 24h 約 376 万 USDT | 未取得 | 価格 0.0001 / 数量 0.01 / 成行の最小 1 |
| Hyperliquid | 証拠金そのもの | — | — | — |

- Coinbase では USDC は口座の中で米ドルと 1:1 で扱われ、`USDC-USD` という商品は無い (`GET /products/USDC-USD` は 404)。
- 取得時の Binance USDCUSDT は 1.00024 (24h の高値 1.00077、安値 1.00015)。直近 90 日 (2026-09-11〜12-09) の日足は、終値が 1.00002〜1.00225、安値の最小 0.9998、高値の最大 1.02125 (一瞬の約定)。USDC は USDT より 0.1〜0.2% 高い時期が続いている。
- 出典 (公開 API): Binance `GET /api/v3/ticker/24hr`・`/ticker/bookTicker`・`/klines`・`/exchangeInfo` (`https://data-api.binance.vision`)、Coinbase `GET /products/USDT-USDC`・`/stats`、DefiLlama `https://stablecoins.llama.fi/stablecoins`

### ほかの場と、取得時の値 (2026-12-15 追記)

取得は 2026-12-14 22:17〜22:24 UTC。

| 場 | ペア | 24h の代金 | 最良気配 |
|---|---|---|---|
| Binance 現物 | USDCUSDT | 約 16.8 億 USDT | 1.00073 / 1.00074 |
| Bybit 現物 | USDCUSDT | 約 1.70 億 USDT | 1.0007 / 1.0008 |
| OKX 現物 | USDC-USDT | 約 1.40 億 USDT | 1.00073 / 1.00074 |
| Kraken | USDC/USD | 約 5,200 万 USDC | 0.9998 / 0.9999 |
| Kraken | USDC/USDT | 約 2,430 万 USDC | 1.0007 / 1.0008 |
| Coinbase Exchange | USDT-USDC | 約 863 万 USDT | — |

- **米ドル建ての板は Kraken にある。** Coinbase には USDC-USD の板が無い (上) が、Kraken の USDC/USD は 1 日 約 5,200 万 USDC の売買がある。取得時は 0.9998〜0.9999 で、米ドルより 0.01〜0.02% 安い。
- **USDT との交換は Binance が桁違いに厚い。** Bybit・OKX の約 10 倍。刻みは Binance と OKX が 0.00001、Bybit と Kraken は 0.0001 (1bp) で、Bybit と Kraken では最良気配の幅が 1bp より狭くならない。
- 出典 (公開 API): Binance `/api/v3/ticker/24hr`・`/ticker/bookTicker`、Bybit `/v5/market/tickers`、OKX `/api/v5/market/ticker`、Kraken `/0/public/Ticker`、Coinbase `/products/USDT-USDC/stats`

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

### 入出金のチェーン (2026-12-15 追記)

Bitget と KuCoin の公開 API (鍵なしで読める) から、USDC の出金の手数料と入金に要る承認の数 (2026-12-14 22:19 UTC)。Binance・Bybit・OKX の値は鍵が要るので見ていない。値は場ごと・日ごとに変わる。

| チェーン | Bitget: 出金の手数料 / 入金の承認 | KuCoin: 出金の手数料 / 入金の承認 |
|---|---|---|
| Ethereum (ERC-20) | 約 1 USDC / 12 | 5.5 USDC / 64 (12 で先に反映) |
| Solana | 0.5 USDC / 5 | 1 USDC / 200 |
| Base | 約 0.1 USDC / 200 | 0.5 USDC / 500 (200 で先に反映) |
| Arbitrum | 約 0.15 USDC / 12 | 1 USDC / 1,900 (120 で先に反映) |
| Polygon | 0.12 USDC / 60 | 0.7 USDC / 300 (200 で先に反映) |
| BSC (BEP-20) | 約 0.15 USDC / 15 | (一覧に無い) |
| Avalanche C-Chain | 0.056 USDC / 60 | 1 USDC / 32 |
| OP Mainnet | 0.05 USDC / 50 | 1 USDC / 500 (100 で先に反映) |
| Arc | 0.02 USDC / 60 | 1 USDC / 120 (30 で先に反映) |
| Aptos | 0 / 10 | (一覧に無い) |

- **同じチェーンでも、場で待ち時間が大きく違う。** Arbitrum の入金は Bitget が 12 承認、KuCoin が 1,900 承認。Hyperliquid から Arbitrum に出して取引所に入れる、という動かし方は、受ける側の承認の数で数分にも数十分にもなる。
- **Hyperliquid (HyperCore・HyperEVM) を直接の入出金先にしている口は、この 2 社の一覧には無かった。** Hyperliquid との出し入れは、Arbitrum などを通す前提で見積もる ([[Hyperliquid]])。ほかの取引所に直接の口があるかは確かめていない (**未確認**)。
- **取引所を通さずチェーンを替えるなら CCTP。** 速い方式で約 8〜20 秒、ふつうの方式で約 15〜19 分 (上)。
- **米ドルとの差は Kraken の USDC/USD で読める。** 2023-03 のような時は、USDT 建て (Binance) より米ドル建て (Bitstamp) のほうが深く、早く外れた。USDT 建ての値だけを見ていると、外れを小さく・遅く見ることになる。
- **急落の数分は USDT に対して安くなることがある。** 2025-10-10 は 1.5%。Hyperliquid の証拠金 (USDC) とオラクルの値段 (USDT 建ての現物から作る、[[BTC]]) の単位が、この間だけずれる。
- **日本の取引所の板には無い。** 調べた 5 社 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade) の公開 API の銘柄一覧に USDC の組は無い (2026-12-14)。SBI VC トレードの API は見ていない。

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

### 2026-12-15 の追記の出典

一次情報 (2026-12-15 に確認):

- https://developers.circle.com/cctp (CCTP の方式と所要時間)
- Ethereum の公開 RPC `https://ethereum-rpc.publicnode.com` (USDC のコントラクトの `totalSupply`・`paused`)

二次情報 (2026-12-15 に確認):

- DefiLlama `https://stablecoins.llama.fi/stablecoins?includePrices=true` (チェーンごとの内訳)、`https://stablecoins.llama.fi/stablecoincharts/all?stablecoin=2` (流通量の日次)

実測に使った公開 API (読み取りだけ、認証なし、2026-12-14 22:17〜22:24 UTC。スクリプトは `scripts/` にまだ置いていない):

- Bitstamp `https://www.bitstamp.net/api/v2/ohlc/usdcusd/` (2023-03-10 からの 1 時間足)
- Binance `https://data-api.binance.vision/api/v3/klines` (USDCUSDT の日足 366 本、2025-10-10・2026-02-05〜06・2026-12-03〜04 の 1 分足)、`/ticker/24hr`、`/ticker/bookTicker`
- Coinbase Exchange `https://api.exchange.coinbase.com/products/USDT-USD/candles` (2023-03 と 2025-10-10 の USDT の値)、`/products/USDT-USDC/stats`
- Kraken `https://api.kraken.com/0/public/Ticker`、Bybit `https://api.bybit.com/v5/market/tickers`、OKX `https://www.okx.com/api/v5/market/ticker`
- 入出金: Bitget `https://api.bitget.com/api/v2/spot/public/coins`、KuCoin `https://api.kucoin.com/api/v3/currencies/USDC`
- 国内 5 社 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade) の銘柄一覧

## 検証

2026-12-15: 別の目で確認。circle.com/usdc の文面 (Circle Internet Financial, LLC と Circle International Bermuda Limited の免許、「100% backed by highly liquid cash and cash-equivalent assets」、USDXX と BlackRock、「Mint is not available to individuals or small businesses」)、DefiLlama の流通量 (695.7 億ドル) とチェーンの内訳・1 年前の値、Ethereum のコントラクトの `totalSupply` (約 468.4 億、時点差)、Binance USDCUSDT の 2023-03-11 14:00 の 1 時間足の安値 0.882 と 03-11〜16 の日足終値、Bitstamp USDC/USD の安値 0.80526 (07:00) と終値の最小 0.86267、1 年の日足終値 0.99940〜1.00225・平均 1.00050、90 日の終値 1.00002〜1.00225・安値 0.9998・高値 1.02125、2025-10-10 21:46 の 1 分足の安値 0.985、Coinbase の `/products/USDC-USD` が 404 であることを、公式ページと公開 API で取り直し、合っていた (取得は 2026-12-15 10:45〜11:00 UTC ごろ)。1 を下回って引けた日は取り直しで 49 日 (ページは 48 日。期間の端の 1 日の差と見る)。直したところは無い。Hyperliquid でのネイティブ発行の日付、CCTP の所要時間、凍結の実績、日本・EU の扱い、入出金の手数料の表は確かめていない (**未確認** のまま)。
