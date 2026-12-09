# Lighter

確認日: 2026-12-10 (数字はこの日に公式文書か公開 API で確かめたもの。確かめられなかったものは「未確認」と書いてある)

## ひとことで

- 無期限先物の **DEX (板方式)**。約定は Lighter のシーケンサーが行い、その結果を **ゼロ知識証明 (zk) で Ethereum に載せる** 作り (zk ロールアップ)。
- **標準口座は手数料 0** (maker・taker とも)。その代わり、成行 (taker) と取り消し・変更に **300 ms の遅延** が入る。手数料を払う口座 (Plus・Premium) もある。
- funding は **1 時間ごと**。暗号資産・株などの RWA・Pre-IPO で計算の倍率が違う (×1 / ×1/2 / ×1/100)。
- 株・商品・Pre-IPO の perp が多く、Hyperliquid との funding の差は 90 日続いた ([[実測結果]] の 11)。
- 公開 API の制限は標準口座で **1 分 60 回** と少ない。
- **2025-10-10〜11 に約 4.5 時間止まった** (急落の最中、シーケンサーのデータベースの不調)。

## 仕組み

- 板方式。注文の照合と清算は Lighter のシーケンサー (運営が動かすサーバー) が行い、状態の更新を zk 証明とともに Ethereum のコントラクトに送る。預かり資産と状態の要約 (ルート) は Ethereum のコントラクトにある (公式文書の技術解説)。
- **脱出口 (escape hatch)**: Ethereum 上に優先の依頼の列があり、出金と「減らすだけの即時注文」を Ethereum から直接出せる。シーケンサーが期限内に処理しないとコントラクトが凍結され、公開データと証明を使って各自が引き出せる (公式文書)。凍結までの期限の長さは **未確認**。
- 銘柄 (公開 API `orderBookDetails`、2026-12-10): 255 件、うち取引中 217。funding の倍率で分けると、暗号資産 (100 = ×1) 145、RWA (50 = ×1/2) 107、Pre-IPO・プレローンチ (1 = ×1/100) 3。

## 手数料

公式文書 (Account Types、Trading Fees) による。

| 口座 | maker | taker | taker の遅延 | maker の遅延 | 取り消し・変更の遅延 |
|---|---|---|---|---|---|
| 標準 (既定) | 0% | 0% | 300 ms | 0 ms | 300 ms |
| Plus (申し込み) | 0.005% | 0.005% | 300 ms | 0 ms | 300 ms |
| Premium (申し込み、LIT を預けないとき) | 0.0040% | 0.0280% | 140 ms | 0 ms | 0 ms |

- Premium は LIT を預ける量で下がり、50 万 LIT で maker 0.0028% / taker 0.0196%。
- 標準口座でも、TWAP などの高度な注文と RFQ は 1 bp (0.01%)。
- 公開 API の `taker_fee` / `maker_fee` は全 255 銘柄で 0 (標準口座の値と思われる。推測)。
- **[[DEXの違い]] の 2 節には「成行 300ms / 指値 200ms の遅延」とあるが、2026-12-10 の文書では指値 (maker) の遅延は 0 ms、取り消し・変更が 300 ms。** 文書が変わったのか、前の読み違いかは **未確認**。

## 最小注文単位と刻み

公開 API `GET /api/v1/orderBookDetails?market_id=<id>` の実値 (2026-12-10)。

| | BTC (market_id 1) | ETH (market_id 0) |
|---|---|---|
| 価格の小数の桁 | 1 桁 (0.1 ドル) | 2 桁 (0.01 ドル) |
| 数量の小数の桁 | 5 桁 (0.00001 BTC) | 4 桁 (0.0001 ETH) |
| 最小数量 | 0.00007 BTC | 0.0020 ETH |
| 最小金額 | 10 USDC | 10 USDC |
| 初期証拠金率 (既定 / 最小) | 500 / 200 | 500 / 200 |
| 維持証拠金率 | 120 | 120 |
| 全部の清算に移る証拠金率 (closeout) | 80 | 80 |
| 清算手数料 (`liquidation_fee`) | 1.0000 | 1.0000 |

- 証拠金率の単位は 1/10,000 と読んだ (500 = 5% = 最大 20 倍、200 = 2% = 最大 50 倍、維持 1.2%、清算 0.8%)。**単位は文書で確かめておらず推測。** 清算手数料は文書の「最大 1%」と合うので、% と読んだ。
- 12-10 のマーク価格は BTC 約 49,950 ドル、ETH 約 1,502 ドル。24 時間の出来高は BTC 約 11 億ドル、ETH 約 3.4 億ドル。
- 刻みと最小数量は銘柄で違う。**`orderBookDetails` から読む。**

## API のレート制限

公式文書 (Rate Limits) による。

- **標準口座: 1 分 (直近 60 秒) あたり 60 回。** 鍵なしで公開の値だけを読むときもこの枠と思われる (推測)。
- Premium・Plus: 読み取りは重み付きで 1 分 24,000。送信 (`sendTx` / `sendTxBatch`) は 1 分 4,000 (Premium は LIT を預けると最大 72,000)。
- 送信の種類ごとの既定の上限は 1 分 40 回。出金 (L2Withdraw) は 1 分 2 回・2 時間 3 回、高速出金は 1 時間 10 回。
- 超えると **HTTP 429 か 405**。ファイアウォールの冷却は **60 秒**。
- WebSocket: IP ごとに接続 50 本、送信は 1 分 200 メッセージまで (標準)。
- 公開 API の入口は `https://mainnet.zklighter.elliot.ai/api/v1/` ([[実測結果]] の 11 で使ったもの)。

## funding

公式文書 (Funding) と `orderBookDetails` による。

- **1 時間ごとに精算。** 利用者どうしの受け払いで、取引所の手数料は無い。
- 毎分ランダムな時刻にプレミアム (インパクト気配と指数価格の差 ÷ 指数価格) を取り、直近 60 回の時間加重平均を 1 時間のプレミアムにする。
- 計算: プレミアムに倍率 (`funding_premium_multiplier`) を掛け、金利のほうへ ±(SmallClamp × 倍率) まで寄せ、±BigClamp で切り、**8 で割る** (1 時間あたりにする)。
- 既定値: SmallClamp 0.05%、**BigClamp 4% / 8 時間 (= 0.5% / 時)**、金利 0.01% / 8 時間。BTC・ETH の実値も `funding_clamp_small` 0.05、`funding_clamp_big` 4.0、`base_interest_rate` 0.01。
- 倍率と金利の分け方:

| 種類 | 倍率 | 金利 |
|---|---|---|
| 暗号資産 | ×1 | 0.01% / 8 時間 |
| RWA (株・商品など) | ×1/2 | 多くは 0.0032%。為替・US10Y・STRC は 0 |
| Pre-IPO・プレローンチ | ×1/100 | 文書に記載なし |

- 支払い = −建玉 × 指数価格 × funding rate (正の値を受け取る)。
- **API の単位**: `GET /api/v1/fundings` の `rate` は **%/時**、`direction` は `"long"` = 買いが払う と解釈している ([[実測結果]] の 11。`direction` の意味は文書で未確認)。
- 直近の実績 (BTC、1 時間ごと 750 回、2026-11-08〜12-09): 平均 +0.00099% / 時 (年率 +8.7%)、最大 +0.0012% / 時、最小 −0.0047% / 時、マイナスは 4.5%。平常時の値はほぼ金利ぶん (0.01% / 8 時間 = 0.00125% / 時、`rate` は 0.0001 刻みに丸めて 0.0012) に張り付いている。この期間は BTC が大きく下げた時期。スクリプト `scripts/pages2.py` (この API は 1 回に約 1 か月分しか返さなかった)。

## 清算

公式文書 (Liquidations and LLP Insurance Fund) による。

- 3 段階: (1) 清算の手前の段階、(2) **一部の清算** (即時注文で建玉を減らす。最大 1% の清算手数料が LLP に入る)、(3) **全部の清算** (LLP が建玉を引き取る)。
- LLP は Lighter の流動性プールで、保険基金を兼ねる。LLP で破産した口座の損を埋めきれないときは **自動デレバレッジ (ADL)**。
- 証拠金率の閾値は銘柄ごと (`orderBookDetails` の維持証拠金率・closeout)。どの価格 (マーク価格) で判定するかの細部は **未確認**。

## 既知の障害・事故

- **2025-10-10〜11: 約 4.5 時間の停止。** 10-10 の急落 (清算が過去最大級だった日) の最中に止まった。運営の説明は「データベースの更新の不調」「取引量の急増」など報道で食い違う。報道では、シーケンサーの中のデータベースの障害で、更新を後回しにしていたのが誤りだったと運営が認めた。2,000 人以上に影響し、ステーブルコインとポイント (報道では約 2,000 万ドル相当) で補償。数字は報道によるもので、公式の事後報告は読んでいない (**未確認**)。
- 出金の遅れが報じられたこともあるが、日付と原因は確かめていない (**未確認**)。

## bot で使うときの注意

- **標準口座は手数料 0 だが、成行と取り消しは 300 ms 遅れる。** 速い値動きを追う bot や、板の上で指値を出し直す bot には不利。Premium は手数料がかかる代わりに遅延が小さい。
- **公開 API は 1 分 60 回しか使えない (標準)。** 全銘柄の funding を毎回取り直す作りは無理。WebSocket を使うか、間を空ける。429 / 405 が来たら 60 秒待つ。
- **funding は 1 時間ごと、`rate` は %/時。** 8 時間ごとの取引所と比べるときは 8 倍する。Pre-IPO (倍率 ×1/100) は値段の差がほとんど funding に乗らない。
- **株・Pre-IPO の板は薄いものが多い。** 出来高が 1 日 100 万ドル前後の銘柄もある ([[実測結果]] の 11)。
- **止まることがある。** 2025-10 の急落時に 4.5 時間止まった。止まっている間は建玉を動かせない (脱出口は Ethereum 経由で時間がかかる)。片脚を Lighter に置く bot は、止まったときの反対側の扱いを決めておく。
- 運営のシーケンサーに頼る作り。DEX でも、約定の順番は運営が決める。

## 出典

すべて 2026-12-10 に確認。

- 手数料と遅延: https://docs.lighter.xyz/developers/reference/account-types.md 、 https://docs.lighter.xyz/trading/trading-fees.md
- レート制限: https://docs.lighter.xyz/developers/reference/rate-limits.md
- funding: https://docs.lighter.xyz/trading/funding
- 清算と LLP: https://docs.lighter.xyz/trading/liquidations-and-llp-insurance-fund.md
- 仕組み (zk、脱出口): https://docs.lighter.xyz/about-lighter/technical-architecture-lighter-core.md
- 銘柄・刻み・証拠金率・funding の値 (公開 API): https://mainnet.zklighter.elliot.ai/api/v1/orderBookDetails?market_id=1 、 https://mainnet.zklighter.elliot.ai/api/v1/orderBookDetails
- funding の実績 (公開 API): https://mainnet.zklighter.elliot.ai/api/v1/fundings?market_id=1&resolution=1h&start_timestamp=…&end_timestamp=…&count_back=2200
- 2025-10 の停止 (報道): https://www.cryptotimes.io/2025/10/13/lighter-ethereum-l2-goes-offline-for-5-hours-amid-volatile-trading/ 、 https://ambcrypto.com/lighter-dex-to-repay-users-in-stablecoins-after-major-outage-details/ 、 https://thedefiant.io/lighter-distributes-points-to-users-affected-by-platform-outage

## 検証

2026-12-10 (別の担当が数字・日付・事故の記述を出典と公開 API で照合。問題なし)
