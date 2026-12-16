# KuCoin

確認日: 2026-12-16 (数字は公式ページか公開 API で確かめたもの。確かめられなかったものは「未確認」と書いてある。報道などの二次情報はそうと書いてある。公開 API の実測は 2026-12-16 03:12〜03:14 UTC。このとき現物の BTC-USDT は約 44,860 で直前 24 時間に −1.2%、ETH-USDT は約 1,401 で +1.2% と、大きな動きの無い時間帯だった)

## ひとことで

- 海外の中央集権型の取引所 (CEX)。板方式で、**現物 (`api.kucoin.com`) と先物 KuCoin Futures (`api-futures.kucoin.com`) は API のホストも銘柄名も別**。先物の BTC は `XBTUSDTM` という名前。
- 銘柄は多いが薄いものが多い。実測で現物 967 ペア (USDT 建て 815)、先物 733 契約 (うち株の無期限 201)。**USDT 建て現物の 3 分の 1 (267) は 1 日の出来高が 1 万 USDT 未満**。
- 手数料は一番下の段で、現物が銘柄の区分で **0.1% / 0.2% / 0.3%** (A / B / C)、先物は maker 0.02% / taker 0.06% (公開 API の値)。
- **米国から使えない。** 2025-01 に運営会社が米司法省に有罪を認め、約 2.97 億ドルを払い、少なくとも 2 年は米国から撤退することになった。日本は利用規約の禁止地域には入っていないが、金融庁の無登録業者の一覧に載り、2026-03 にも関東財務局から警告を受けている。
- ほかの場の指数の **脇役の材料** になっている (Binance 先物 6.5%、Bybit 2〜4%、Hyperliquid の中央値で重み 1)。KuCoin 自身の BTC 先物の指数は Binance 41%・OKX 33% が中心で、KuCoin は 8.6%。
- 先物の上場廃止は **告知から 1 日足らず** のことがある (2026-12-15 13:00 UTC 告知 → 翌 09:00 UTC 廃止)。

## 仕組み

- 板方式の CEX。資産は取引所が預かる。運営会社は Peken Global Limited (セーシェル。米司法省と FINTRAC の発表での名前)。利用規約は 2026-10-29 更新版。
- 現物と先物は別のホスト・別の銘柄名・別の口座。
  - 現物: `https://api.kucoin.com`。銘柄名は `BTC-USDT`。
  - 先物: `https://api-futures.kucoin.com`。USDT 建て無期限は `XBTUSDTM`・`ETHUSDTM` のように末尾が `USDTM`。コイン建て (inverse) は `XBTUSDM` など。数量は「枚」で、1 枚の大きさは `multiplier` (XBTUSDTM は 0.001 BTC、ETHUSDTM は 0.01 ETH)。
- **銘柄の数** (公開 API、2026-12-16 03:12 UTC)
  - 現物 (`/api/v2/symbols`): 967 ペア。API が返したものはすべて `enableTrading: true` (止まったペアは一覧に残らないらしい)。建て通貨は USDT 815・USDC 57・BTC 54・ETH 17・USD1 10 など。`market` の欄に `Stocks` (株のトークン) が 26。**ST (要注意) の印 `st: true` が 30**。
  - 先物 (`/api/v1/contracts/active`): 733 契約。USDT 建て 723・USDC 建て 5・コイン建て 4 (XBTUSDM・ETHUSDM・SOLUSDM・XRPUSDM)・期限付き 1 (XBTMZ26)。`marketType` は CRYPTO 532・**NASDAQ 201** (株の無期限)。新しいもの: `firstOpenDate` が直近 30 日 17、90 日 66。
- **指数の中身** は `GET /api/v1/index/query?symbol=.KXBTUSDT` で鍵なしで読める (03:12 UTC)。
  - BTC (`.KXBTUSDT`): Binance 41.15%・OKX 32.93%・KuCoin / Bybit / Gate 各 8.64%。
  - ETH (`.KETHUSDT`): Binance 32.26%・OKX 22.58%・KuCoin / Gate / Bybit / Bitget 各 11.29%。
  - コイン建ての XBTUSDM は材料の取引所が違う (Kraken・Bitstamp・Crypto.com・Coinbase・Binance。契約の `sourceExchanges` の値)。
  - マーク価格は「FairPrice」(funding をもとにした公正価格。契約の `markMethod` / `fairMethod` の値)。
- ほかの場から見た KuCoin: [[オラクルの比較]] のとおり、Binance 先物の指数で 6.5% (12-15)、Bybit で 2.4〜3.6% (出来高で動く)、Hyperliquid のオラクルの重み付き中央値で重み 1 (Binance 3・OKX 2・Bybit 2・ほか各 1)。どこでも主役ではない。
- メンテナンスの有無は `GET /api/v1/status` (現物・先物とも) で読める。03:12 UTC はどちらも `open`。

## 手数料

現物 (LV0 = 一番下の段。2024-11-06 の公式告知、2024-11-08 から適用)

| 区分 | maker | taker | KCS で払う (20% 引き) |
|---|---|---|---|
| A | 0.100% | 0.100% | 0.080% |
| B | 0.200% | 0.200% | 0.160% |
| C | 0.300% | 0.300% | 0.240% |

- 区分は **基軸の通貨 (買う側の通貨) で決まり**、手数料は建て通貨で払う (公式の料率表のページの説明とされるが、検証では料率表のページの原文を読めず **未確認**)。
- 公開 API の現物の一覧には `feeCategory` (1 / 2 / 3) の欄があり、取引中 967 のうち 1 が 483・2 が 247・3 が 237。BTC-USDT と ETH-USDT は 1。**1 / 2 / 3 が A / B / C に当たる** (公式の API 文書「Get All Symbols」の `feeCategory` の欄の定義が 1 = classA・2 = classB・3 = classC。2026-12-16 の検証で確認)。BTC・ETH が A で 0.1% なのは上の告知の例と合う。同じ一覧の `makerFeeCoefficient` / `takerFeeCoefficient` は料率に掛ける係数 (文書では「ほとんどの通貨で 1、0 なら手数料なし」。BTC-USDT・ETH-USDT は 1)。
- KCS の割引は、料率が A で 0.025%・B で 0.050%・C で 0.075% を下回ると効かない (ヘルプセンター「Using KCS to Save 20% on Trading Fees」、2026-07-21 更新版を検証で直接読んだ)。
- 料率表のページ (`/vip/privilege/fee`) は JavaScript で描かれていて数字を読めなかった。**いまの料率は 2024-11 の告知が最新かどうか未確認**。自分の口座の API (鍵が要る) で確かめる。

先物

- 公開 API の契約情報では、無期限 732 契約すべてが `makerFeeRate` 0.0002 (0.02%)・`takerFeeRate` 0.0006 (0.06%)。口座の段との関係、公式の料率表の数字は **未確認**。ほかの場との比較は [[手数料の比較]] ([[Binance]] は FAQ の例で、[[Gate]] は解説記事で、先物 taker 0.05%)。

## 最小注文単位と刻み

現物 (`/api/v2/symbols/BTC-USDT` などの実値、2026-12-16 03:12 UTC)

| | BTC-USDT | ETH-USDT |
|---|---|---|
| 価格の刻み (`priceIncrement`) | 0.1 USDT | 0.01 USDT |
| 数量の刻み (`baseIncrement`) | 0.00000001 BTC | 0.0000001 ETH |
| 最小数量 (`baseMinSize`) | 0.00001 BTC | 0.0001 ETH |
| 金額の刻み・最小 (`quoteIncrement` / `quoteMinSize`) | 0.000001 / 0.1 USDT | 0.000001 / 0.01 USDT |
| 最小の注文金額 (`minFunds`) | 0.1 USDT | 0.1 USDT |
| `priceLimitRate` | 0.01 | 0.01 |

- 最小の注文金額は 0.1 USDT と、Binance (5 USDT)・Gate (3 USDT) よりずっと小さい。
- `priceLimitRate` 0.01 は、公式の API 文書では「価格保護の閾値 (Threshold for price protection)」とだけ書かれている。±1% の幅らしいが、何に対する幅か・どう効くかは **未確認**。
- 最良気配の幅 (`level2_20`、03:12 UTC): BTC-USDT 44,862.1 / 44,862.2 (0.02 bp)、ETH-USDT 1,401.59 / 1,401.60 (0.07 bp)。どちらも 1 刻み。
- **刻みは変わる。** 2026-12-03 11:00 UTC に一部の現物ペアの刻みを変える告知が出ていた (検索結果で確認。対象の銘柄は未確認)。コードに固定で書かず API から読む。

先物の無期限 (`/api/v1/contracts/XBTUSDTM` などの実値)

| | XBTUSDTM | ETHUSDTM |
|---|---|---|
| 1 枚の大きさ (`multiplier`) | 0.001 BTC | 0.01 ETH |
| 数量の刻み (`lotSize`) | 1 枚 | 1 枚 |
| 価格の刻み (`tickSize`) | 0.1 USDT | 0.01 USDT |
| 1 注文の最大 (指値・成行) | 1,000,000 枚 | 1,000,000 枚 |
| 最大レバレッジ | 125 倍 | 100 倍 |
| 1 段目の当初 / 維持証拠金率 | 0.8% / 0.4% (建玉 25 万 USDT まで) | 1.0% / 0.5% (50 万 USDT まで) |
| `orderPriceRange` | 0.05 | 0.05 |

- 最小は 1 枚なので、BTC は約 45 USDT、ETH は約 14 USDT が最小の注文になる (03:12 UTC の値段で)。
- 維持証拠金の段は `GET /api/v1/contracts/risk-limit/XBTUSDTM` で鍵なしで読める。BTC は 12 段で、2 段目 (60 万 USDT まで) 0.5%、3 段目 (250 万) 0.7%、4 段目 (1,000 万) 1.0%。ETH も 12 段。
- 先物全体の最大レバレッジは 20 倍が 307 契約で最多、ほか 30 倍 120・50 倍 99・10 倍 89 など。

## API のレート制限

公式の「Rate Limit Rule (Classic)」の表 (2026-12-16 に確認)。30 秒ごとの枠。

| 段 | 現物 (信用含む) | 先物 | 管理 | 公開 |
|---|---|---|---|---|
| VIP0 | 4,000 | 2,000 | 2,000 | 2,000 |
| VIP5 | 16,000 | 7,000 | 7,000 | 2,000 |
| VIP12 | 40,000 | 20,000 | 20,000 | 2,000 |

- 公開の枠は **IP ごと**、ほかは口座 (uid) ごと。呼び出しごとに「重み」を枠から引く。
- 応答ヘッダに `gw-ratelimit-limit` (枠)・`gw-ratelimit-remaining` (残り)・`gw-ratelimit-reset` (戻るまでのミリ秒) が入る。実測でも現物・先物とも `limit: 2000` が返った。
- 超えると **HTTP 429、エラーコード 429000**。待つ時間はヘッダで分かる。サーバーが混むと一時的に絞ることがある、とも書いてある。IP の締め出しの決まりはこのページには無く **未確認**。
- 文書の食い違い: 表は「30 秒あたり」だが、同じページの重みの説明は「1 秒ごとに更新」と書き、例も 1 秒あたり (VIP5 で 700 回 / 秒) になっている。**公開の枠は 30 秒で正しいと見てよい** (2026-12-16 の検証): 旧版の文書 (`docs/basic-info/request-rate-limit/rest-api`) は「最初の呼び出しから 30 秒ごとに更新」と書いている。実測でも、1.5 秒おきに呼ぶと `gw-ratelimit-remaining` は秒をまたいで減り続け (1998 → 1996 → … → 1975)、`gw-ratelimit-reset` は 約 29,976 ms から減っていき 0 で 2,000 に戻った。口座ごとの枠 (現物・先物・管理) は鍵が要るので測っておらず **未確認**。
- 2026-06-08 から UTA (統合口座、Pro API) の枠は親口座と子口座で共有に変わった (公式告知)。Classic API は変わらないと書いてある。

重みの実測 (2026-12-16 03:13 UTC。同じ URL を 2 回続けて呼び、`gw-ratelimit-remaining` の減り方を見た。1 回だけの測定)

| 呼び出し | 重み |
|---|---|
| 現物 時刻 (`/api/v1/timestamp`) | 0 (枠の切り替わりと重なった可能性あり) |
| 現物 全ペアの一覧 (`/api/v2/symbols`) | 4 |
| 現物 全ペアの 24 時間の統計 (`/api/v1/market/allTickers`) | **15** |
| 現物 板 (level1・20 本・100 本) | 2 |
| 現物 足 (`/api/v1/market/candles`)・約定 | 3 |
| 先物 全契約 (`/api/v1/contracts/active`)・1 契約 | 3 |
| 先物 板 20 本 (`/api/v1/level2/depth20`) | 5 |
| 先物 足 (`/api/v1/kline/query`) | 3 |
| 先物 いまの funding | 2 |

- 公開の枠 2,000 / 30 秒なら、全ペアの統計は 30 秒に 130 回ほど読める計算。**現物と先物の公開の枠は同じ 1 つの枠** (2026-12-16 の検証: 同じ IP から現物と先物を交互に呼ぶと、残りが 1987 → 1985 → 1982 → 1980 → 1977 → 1975 と 1 本の数で減り、`reset` も同じ値だった)。両方を読む bot は合わせて 2,000 / 30 秒で考える。

## funding (KuCoin Futures の無期限)

- 現物に funding は無い。以下は先物の話。
- **間隔は銘柄ごとに違う。** 実測 (無期限 732、`currentFundingRateGranularity`): 4 時間 420・8 時間 288・1 時間 10・欄が空 14。株の無期限 201 は 8 時間 188・4 時間 13。**BTC と ETH は 8 時間** (次の授受は 2026-12-16 08:00 UTC)。
- 計算 (ヘルプセンター、2026-09-25 更新版を検証で直接読んだ): funding = clamp[ (平均プレミアム指数 + clamp(金利 − 平均プレミアム指数, ±0.05%)) ÷ (8 / N), 上限, 下限 ]。N は授受の間隔 (時間)。金利は 1 回あたり 0.01% (8 時間で 0.01% = 1 日 0.03%。API の `dailyInterestRate` 0.0003 と合う)。4 時間の銘柄は 8 時間の約半分、1 時間なら約 8 分の 1 になる。**2026-07-14 / 07-24 の改定で、8 時間以外の銘柄は「÷ (8 / N)」で割る式に変わった** (8 時間の銘柄は変化なし。改定の告知は検索結果の要約で確認)。極端なプレミアムのときは一時的に 1 時間ごとに変えることがある (ヘルプセンター)。2026-09-24 から、株の無期限と一部の契約 (プレマーケットを除く) は金利を 0% にした (ヘルプセンターにも同じ記載)。
- **上限・下限** (`fundingRateCap` / `fundingRateFloor`): XBTUSDTM は ±0.3%、ETHUSDTM は ±0.375%、コイン建ての XBTUSDM は ±0.525%。全体では **±2% が 661 契約** と大半で、ほか ±0.525% 20・±0.5% 15・±1% 10・±3.75% 7 など。
- **直近の実績** (`GET /api/v1/contract/funding-rates`、鍵なし。2026-06-19 08:00 〜 2026-12-16 00:00 UTC の 540 回。間隔はすべて 8 時間)

| | 平均 | 中央値 | 最大 | 最小 | マイナスの割合 | +0.01% ちょうど |
|---|---|---|---|---|---|---|
| XBTUSDTM | +0.0042% | +0.0048% | +0.0162% | −0.0335% | 14.6% | 18.3% |
| ETHUSDTM | +0.0038% | +0.0039% | +0.0100% | −0.0146% | 15.6% | 8.9% |

- 03:12 UTC のいまの値: XBTUSDTM −0.0016%、ETHUSDTM +0.0061% (次の 08:00 UTC の分)。
- [[Binance]] の BTCUSDT は 2026-06-23〜12-06 の平均 +0.0054% / 8 時間、マイナス 6.4% だった。期間が少し違うが、KuCoin の方が低めでマイナスが多い。ほかの場との比較は [[fundingの比較]]。

## 清算

- 清算はマーク価格 (公正価格) で判定する。証拠金率が維持証拠金率まで下がった時のマーク価格が清算価格 (公式の用語集。検索結果の要約で確認)。
- 清算された建玉が破綻価格より悪い値で閉じた損は保険基金が埋め、足りなければ **自動デレバレッジ (ADL)** で利益の出ている反対側の建玉が減らされる。ADL の順番は利益と実効レバレッジで決まる (ヘルプセンターと公式の解説記事。検索結果の要約で確認)。
- 全契約で `isDeleverage: true` (XBTUSDTM・ETHUSDTM で確認)。
- 清算の手数料率は **未確認**。保険基金の残高は鍵なしで読める: `GET https://api.kucoin.com/api/ua/v2/market/insurance-fund?symbol=XBTUSDTM` (XBTUSDTM の基金は約 1.002 億 USDT、ADL 中の銘柄の欄 `adlSymbols` もある。2026-12-17 に確認。[[清算の比較]])。

## 上場と上場廃止

- 上場廃止の告知は **公開 API で鍵なしで読める**: `GET https://api.kucoin.com/api/v3/announcements?annType=delistings&lang=en_US`。告知の時刻 (`cTime`、UTC のミリ秒) と題・URL が返る。12-16 は直近 1 か月の 8 件を返した (現物 2・先物 6)。告知ページの表示時刻は UTC+8 (API で 13:00 UTC の告知がページでは 21:00)。
- **先物の例 (2026-12-15 13:00 UTC 告知):** PNUTUSDT は 2026-12-16 09:00 UTC、LYNUSDT・GUAUSDT は 12-17 07:00 UTC に廃止。**告知から 20 時間** のものがあった (告知ページの表示は 21:00 で時間帯の記載なし。UTC+8 とすると API の 13:00 UTC と合う)。廃止の 10 分前から新規の建てが止まり、最後の 30 分は指数価格の平均をマーク価格にし、**廃止前 30 分の指数の平均で決済**。残った注文は取り消し。
- 先物の別の例: HEIUSDT・MOVRUSDT は 12-09 12:34 UTC 告知 → 12-14 廃止 (約 5 日)。株の無期限は「廃止して上場し直す」告知が出ることがある (CYPHUSDT・SNXXUSDT。理由は本文を読んでおらず未確認)。
- **現物の例 (2026-12-03 10:50 UTC 告知、12 銘柄):** 入金停止 12-04 08:00 UTC → 取引の終了 12-07 08:00 UTC (告知から約 3.9 日。取引所の売買 bot はその 1 時間前の 07:00 UTC に止まる) → 出金の終了 2027-01-07 08:00 UTC。理由は「Special Treatment (ST) の決まり」。ST の印は公開 API の `st` の欄で読める (12-16 は 30 ペア)。
- 2026-11-26 09:33 UTC にモネロ (XMR) の廃止を告知 (11-30 廃止。題名で確認)。

## 国ごとの扱い

- **利用規約の禁止地域** (2026-10-29 更新版を直接読んだ): 米国 (領土を含む)・シンガポール・中国本土と香港・マレーシア・カザフスタン・ウズベキスタン・ロシア・ベラルーシ・カナダのオンタリオ州とブリティッシュコロンビア州・フランス・オランダ・ウクライナのクリミアなど 4 州と 1 地域。ブラジル在住者は別の規約 (KuCoin Brasil)。**日本は禁止地域に入っていない。**
- **米国 (司法省、2025-01):** Peken Global がニューヨーク南部地区で無許可の送金業の罪を認め、没収 約 1.845 億ドルと罰金 約 1.129 億ドル、計 約 2.97 億ドル。**少なくとも 2 年は米国の市場から退く**。共同創業者 2 人は 2 年の訴追猶予の合意・各 270 万ドルの没収・経営からの退任 (発表は 2025-01-27。司法省の本文は 12-16 の検証でもボット対策の確認画面で読めず、**一次情報では未確認**。The Block・Decrypt など複数の報道と検索結果の要約で金額と内容が一致する)。
- **カナダ (FINTRAC、2025-09 発表):** 外国の送金業者としての登録をしていない、1 万カナダドル以上の暗号資産の受け取りと疑わしい取引を報告していないとして、Peken Global に **19,552,000 カナダドル** の制裁金 (課したのは 2025-07-28、発表は 09-25。FINTRAC の発表を検証で直接読んだ)。KuCoin は連邦裁判所に不服を申し立てた (報道)。
- **日本:**
  - 金融庁の「無登録で暗号資産交換業を行う者」の海外業者の一覧に載っている (2026-11 更新版。[[国の違い]] の 7 を参照)。
  - 関東財務局が 2026-03-26 (令和 8 年 3 月 26 日) に「インターネットを通じて、店頭デリバティブ取引の勧誘を行っていた」として警告し公表 (所在地は「不明」。公表ページを直接読んだ)。報道では 2024-11 の警告に続く 2 回目で、2025-02 には金融庁がアプリの配信停止を Apple と Google に求めた (二次情報)。
  - 規約で禁止地域に入っていないことと、日本の法令上使ってよいかは別の話。**日本在住で使ってよいかは人間の確認が要る** ([[国の違い]] と同じ立場)。

## 既知の障害・事故

- **2020-09-26 の流出。** ホットウォレットから BTC や ERC-20 などが持ち出された。公式の当日の告知 (2020-09-26) は「初期のホットウォレットのバックアップのイメージ」からの攻撃とし、利用者の損は KuCoin と保険基金で全額補うとした。被害額は報道で 約 2.75 億〜2.85 億ドル、2020-11-11 時点で **84% を回収** (追跡・コントラクトの更新・司法手続き。共同創業者で CEO の Johnny Lyu 氏の投稿、The Block)。残りは保険基金で埋めたと報じられた (二次情報)。北朝鮮の Lazarus Group の犯行とする分析会社の見方がある (KuCoin 自身は名指ししていない)。
- **2025-04-15 の AWS の障害。** Binance とともに影響を受けた。KuCoin は「AWS の大規模な障害による一時的な不具合」と告知した。出金を止めたのは Binance で、KuCoin で出金・取引のどれが止まったかは報道に書かれておらず **未確認** (報道)。
- **報道だけの話:** 2026 年の大きな流出・全面停止は、検索した範囲では見つからなかった。検索で「2026 年の 1.5 億ドルの流出」に見える結果が出たが、元の記事は 2020 年の初報 (当初の推定額) だった。個別の通貨の入出金の一時停止 (2026-02 の IOTX、2026-10 の INIT など) は普通に起きる。

## bot で使うときの注意

- **現物と先物で銘柄名が違う。** BTC は現物 `BTC-USDT`・先物 `XBTUSDTM`。名前の対応表を持つか、先物の `baseCurrency` (XBT) を読み替える。
- **先物は「枚」。** 数量 × `multiplier` が実際の量。BTC は 1 枚 0.001 BTC、ETH は 0.01 ETH で、銘柄ごとに違う。
- **funding の間隔は銘柄で 1・4・8 時間とまちまち。** BTC・ETH は 8 時間だが、全体では 4 時間が最多。`currentFundingRateGranularity` を銘柄ごとに読む (空の契約もある)。
- **先物の上場廃止は告知から 1 日足らずのことがある。** 告知の API を定期的に読み、廃止が決まった契約は早めに外す。決済は廃止前 30 分の指数の平均。
- **薄い銘柄が多い。** USDT 建て現物の出来高の中央値は 1 日 約 2.2 万 USDT、10 万 USDT 未満が 815 のうち 629。銘柄の数に惑わされない。
- **現物の手数料は銘柄で 3 倍違う** (A 0.1% / C 0.3%)。区分は API の `feeCategory` で見当が付くが、口座の料率は鍵付きの API で確かめる。
- 取引所の資金・口座が狙われたことがある。置く資金は必要な分だけにし、API キーに出金の権限を付けない。
- 国の制限は規約の改定で予告なく変わる (規約自身がそう書いている)。

## 出典

すべて 2026-12-16 に確認。実測の計算は `scripts/kucoin_spec.py` (標準ライブラリだけ、鍵なし、読み取りだけ)。

- 公開 API (現物): https://api.kucoin.com/api/v2/symbols 、 https://api.kucoin.com/api/v2/symbols/BTC-USDT 、 https://api.kucoin.com/api/v2/symbols/ETH-USDT 、 https://api.kucoin.com/api/v1/market/allTickers 、 https://api.kucoin.com/api/v1/market/orderbook/level2_20?symbol=BTC-USDT 、 https://api.kucoin.com/api/v1/status 、 https://api.kucoin.com/api/v3/announcements?annType=delistings&lang=en_US
- 公開 API (先物): https://api-futures.kucoin.com/api/v1/contracts/active 、 https://api-futures.kucoin.com/api/v1/contracts/XBTUSDTM 、 https://api-futures.kucoin.com/api/v1/contracts/ETHUSDTM 、 https://api-futures.kucoin.com/api/v1/contracts/XBTUSDM 、 https://api-futures.kucoin.com/api/v1/contracts/risk-limit/XBTUSDTM 、 https://api-futures.kucoin.com/api/v1/index/query?symbol=.KXBTUSDT&maxCount=1&reverse=true 、 https://api-futures.kucoin.com/api/v1/funding-rate/XBTUSDTM/current 、 https://api-futures.kucoin.com/api/v1/contract/funding-rates?symbol=XBTUSDTM&from=…&to=… 、 https://api-futures.kucoin.com/api/v1/status
- レート制限: https://www.kucoin.com/docs-new/rate-limit-rule-classic 、 https://www.kucoin.com/docs/basic-info/request-rate-limit/rest-api 、 UTA の変更: https://www.kucoin.com/announcement/ae-announcement-on-uta-api-rate-limit-rule-upgrade
- 手数料: https://www.kucoin.com/announcement/ae-vip-program-update-spot-trading-fees-volume-requirements-will-be-updated (2024-11-06)、 https://www.kucoin.com/vip/privilege/fee (数字は読めず)、 https://www.kucoin.com/en-au/support/47497300093935 (料率の計算。KCS の割引の閾値はこのページには無い)、 https://www.kucoin.com/en-au/support/47497300094040 (KCS の割引と閾値)、 `feeCategory` の定義: https://www.kucoin.com/docs-new/rest/spot-trading/market-data/get-all-symbols.md
- funding: https://www.kucoin.com/support/26686295987353 (検証で直接読んだ)、 https://www.kucoin.com/announcement/en-revision-of-the-funding-rate-formula-for-kucoin-perpetual-futures-2026-07-24 、 https://www.kucoin.com/announcement/in-kucoin-futures-to-adjust-the-base-interest-rate-for-stock-index-perpetual-contracts-and-certain-perpetual-contracts-2026-09-24 (告知 2 つは検索結果の要約で確認)
- 清算: https://www.kucoin.com/support/26696094882969 (用語集)、 https://www.kucoin.com/support/26686471898009 (ADL)、 https://www.kucoin.com/learn/kucoin-guide/20260416article (保険基金と ADL) (いずれも検索結果の要約で確認)
- 上場廃止の告知: https://www.kucoin.com/announcement/en-kucoin-futures-will-delist-multiple-perpetual-contracts-and-related-services?lang=en_US 、 https://www.kucoin.com/announcement/en-kucoin-will-delist-multiple-tokens-on-2026-12-07?lang=en_US 、 ST の決まり: https://www.kucoin.com/legal/special-treatment (本文は未読)
- 利用規約: https://www.kucoin.com/legal/terms-of-use
- 米司法省: https://www.justice.gov/usao-sdny/pr/kucoin-pleads-guilty-unlicensed-money-transmission-charge-and-agrees-pay-penalties (直接は取得できず、検索結果の要約で確認)、 報道: https://www.theblock.co/post/337275/crypto-exchange-kucoin-pleads-guilty-to-us-charges-and-agrees-to-pay-300-million-bloomberg 、 https://decrypt.co/303051/kucoin-co-founders-step-down-amid-300m-settlement-over-us-charges
- FINTRAC: https://fintrac-canafe.canada.ca/new-neuf/nr/2025-09-25-eng (検証で直接読んだ)、 https://www.theblock.co/news/business/2025-09-26-crypto-exchange-kucoin-appeals-14-million-penalty-from-canadian-regulator-over-aml-violations-372485 (不服の申し立て。検索結果の要約で確認)
- 日本: https://www.fsa.go.jp/ordinary/chuui/angoushisan_mutouroku.html 、 https://lfb.mof.go.jp/kantou/rizai/pagekthp033000395.html 、 報道: https://cointelegraph.com/news/japan-fsa-kucoin-otc-derivatives-transactions
- 2020-09 の流出: https://www.kucoin.com/blog/kucoin-security-incident-update (公式、当日)、 https://www.theblock.co/news/markets/2020-11-11-kucoin-280m-stolen-recovered-84248 、 https://hacken.io/insights/kucoin-september-2020-hack-hacken-research (二次情報)
- 2025-04 の AWS の障害 (報道): https://crypto.news/binance-kucoin-face-interruptions-due-to-large-scale-outage-in-amazons-data-center/

## 検証

- 2026-12-16: 別の目で確認。照合したのは約 180 件 (公開 API の値 約 110、公式の文書・告知・規約・当局の発表・報道 約 70)。
  - 公開 API: `scripts/kucoin_spec.py` を 03:18 UTC に走らせ直した。銘柄の数 (現物 967・USDT 建て 815・ST 30・`feeCategory` 483 / 247 / 237、先物 733・NASDAQ 201・新規 17 / 66)、出来高の分布 (1 万未満 267・10 万未満 629・中央値 約 2.26 万)、BTC・ETH の刻みと最小、先物の契約の値 (枚の大きさ・レバレッジ・証拠金率・料率・funding の上限・`orderPriceRange`・`sourceExchanges`)、funding の間隔と上限の分布、指数の重み、維持証拠金の段、funding の 540 回の統計、上場廃止の告知 8 件は、どれも本文と同じ値だった (値段は 03:18 UTC で BTC-USDT 約 44,792、ETH-USDT 約 1,400 と少し動いただけ)。重みの実測は 2 件 (現物の板 level1 = 2、先物の 1 契約 = 3) を取り直して同じだった。
  - 文書: レート制限の表・ヘッダ・429000・UTA の告知、2024-11 の手数料の告知、funding のヘルプ、上場廃止の告知 2 つ、利用規約の禁止地域、関東財務局の警告、FINTRAC の発表、2020 年の流出の公式告知と The Block、AWS の障害の報道を開き直した。
  - 直したところ: (1) レート制限の「30 秒か 1 秒か」の食い違いを、旧版の文書と実測で「30 秒」と詰めた。(2) 現物と先物の公開の枠が 1 つの枠であることを実測で確かめた。(3) `feeCategory` の 1 / 2 / 3 = A / B / C を、推測から公式の API 文書での確認に直した。(4) KCS の割引の閾値の出典を、閾値が実際に書かれているヘルプのページに差し替えた (元の出典のページには閾値が無かった)。(5) funding の式をヘルプの原文で確かめ、金利が 1 回あたり 0.01% であること、内側の切り幅 ±0.05% を足した。(6) FINTRAC の制裁金を 1,960 万 → 19,552,000 カナダドル (課した日 2025-07-28) に正確にした。(7) AWS の障害で KuCoin の出金・取引が止まったという断定を「未確認」に直した (報道に書いてあるのは Binance の出金停止)。(8) `priceLimitRate` の文書上の説明、現物の廃止で売買 bot が 1 時間前に止まること、共同創業者の没収額を足した。
  - 既存のページとの突き合わせ: [[オラクルの比較]]・[[Binance]]・[[Bybit]] の指数の重み、[[Binance]] の funding の実績と最小の注文金額、[[Gate]] の最小の注文金額、[[国の違い]] の金融庁の一覧は、本文の書き方と食い違わない (Bybit の KuCoin の重みは 12-14 が 2.7%、12-15 が 2.4%、[[オラクルの比較]] の表が 3.6% で、本文の「2.4〜3.6%」に収まる)。
  - 公開してはいけない中身 (bot の戦略・成績、鍵、サーバー、個人の情報、売買の推奨) は無かった。
  - 残った未確認: 司法省の発表の原文 (ボット対策の画面で読めず。金額は複数の報道で一致)、料率表のページの原文 (区分が基軸の通貨で決まること、いまの料率が 2024-11 から変わっていないか)、先物の料率と口座の段の関係、口座ごとの枠 (鍵が要る)、IP の締め出しの決まり、`priceLimitRate` が何に対する幅か、funding の式の改定の告知 2 つの原文、清算の用語集・ADL の解説の原文、清算の手数料率と保険基金を読む口、2026-12-03 の刻みの変更の対象、日本の報道 (2024-11 の警告・2025-02 のアプリの件)、2020 年の流出の残りを保険基金で埋めたこと。
