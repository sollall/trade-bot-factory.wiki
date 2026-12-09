# Bybit

確認日: 2026-12-10 (数字はこの日に公式ページか公開 API で確かめたもの。確かめられなかったものは「未確認」と書いてある)

## ひとことで

- 海外の大手の中央集権型の取引所 (CEX)。**板方式**で、約定は取引所の中。現物と USDT 建ての無期限先物 (linear) を同じ API (`https://api.bybit.com/v5/`) で扱う。
- 一般ユーザーの手数料は、現物 **maker 0.1% / taker 0.1%**、無期限先物 **maker 0.02% / taker 0.055%** (地域で違うことがある)。
- 公開 API の制限は IP ごとに **5 秒あたり 600 回**。超えると HTTP 403 で、**少なくとも 10 分** 締め出される。
- funding の間隔は銘柄ごとにばらばら (8 時間が約半分、4 時間が約 4 割)。BTCUSDT は 8 時間。
- **2025-02-21 に ETH のコールドウォレットから約 14〜15 億ドル相当が盗まれた** (暗号資産の盗難で過去最大級)。出金は止めず、2 日ほどで不足分を埋めたと発表。

## 仕組み

- 板方式の CEX。資産は取引所が預かる。
- API は v5 で、`category` で種類を分ける: `spot` (現物)、`linear` (USDT / USDC 建ての先物)、`inverse` (コイン建て)、`option`。
- 口座は「統合取引口座 (UTA)」が基本で、現物と先物の証拠金を 1 つの口座で扱う。
- API 文書の冒頭に「2026-11-12 に約定エンジンを AWS 東京に移した」というお知らせがある (文書の表示だけで、ほかでは確かめていない)。

## 手数料

一般ユーザー (Non-VIP)。公式ヘルプによる。

| | maker | taker |
|---|---|---|
| 現物 (全ペア) | 0.1% | 0.1% |
| 無期限・期限付き先物 | 0.02% | 0.055% |

- VIP の段で下がる。「料率は地域によって違うことがある。本人確認のあと My Fee Rate のページで確かめるように」と公式にある。
- 公式の料率表のページは、今回は読み込みがタイムアウトし、数字は検索で出てきた公式ヘルプの本文で確かめた (原文を直接は開けていない)。

## 最小注文単位と刻み

公開 API `GET /v5/market/instruments-info` の実値 (2026-12-10)。

| | 価格の刻み | 数量の刻み | 最小数量 | 最小金額 | その他 |
|---|---|---|---|---|---|
| 現物 BTCUSDT | 0.1 USDT | 0.000001 BTC | 0.000001 BTC | 5 USDT | 1 注文の最大 230 BTC (成行 120 BTC)、最大金額 8,000,000 USDT |
| 現物 ETHUSDT | 0.01 USDT | 0.00001 ETH | 0.00001 ETH | 5 USDT | 最大 5,400 ETH (成行 1,800 ETH) |
| 無期限 BTCUSDT | 0.10 USDT | 0.001 BTC | 0.001 BTC | 5 USDT | 最大 150 倍、1 注文の最大 1,500 BTC (成行 150 BTC) |
| 無期限 ETHUSDT | 0.01 USDT | 0.01 ETH | 0.01 ETH | 5 USDT | 最大 150 倍、最大 10,000 ETH (成行 2,000 ETH) |

- 指値の価格には範囲がある (`riskParameters` の `priceLimitRatioX` / `Y`)。正確な使われ方は **未確認**。
- 銘柄ごとに違い、変わることがある。**コードに固定で書かず、instruments-info から読む。**

## API のレート制限

公式 API 文書 (https://bybit-exchange.github.io/docs/v5/rate-limit) より。

- **IP ごと: 5 秒あたり 600 回** (HTTP)。超えると **HTTP 403 "access too frequent"**。そのときは HTTP の接続を全部やめて **最低 10 分待つ**。締め出しは自動で解ける。
- 鍵の要る API は **ユーザー (UID) ごと・エンドポイントごと** に 1 秒あたりの上限がある (例: 口座の残高 50 回/秒、手数料率 5 回/秒、発注は先物で 10 回/秒程度。表の読み取りが粗く、発注の数字は **未確認** 扱い)。超えるとエラー `retCode 10006 "Too many visits!"`。残りは応答ヘッダ `X-Bapi-Limit-Status` などで分かる。
- まとめて発注 (batch) は 1 回 1〜10 注文で、注文の数だけ上限を使う。
- WebSocket: 同じドメインへの接続は **5 分で 500 本まで**。相場データの接続は IP ごとに 1,000 本まで (現物・linear などの種類ごと)。**20 秒ごとに ping** を送るよう公式が勧めている。接続先は `wss://stream.bybit.com/v5/public/linear` (先物)・`/spot` (現物) など。

## funding (無期限先物)

- 計算: `F = clamp[平均プレミアム指数 + clamp(金利 − 平均プレミアム指数, 0.05%, −0.05%), 上限, 下限]`。金利は 1 日 0.03% (8 時間あたり 0.01%)。USDCUSDT などは金利 0。
- プレミアム指数 = `[max(0, インパクト買値 − 指数価格) − max(0, 指数価格 − インパクト売値)] / 指数価格`。毎分計算して、間隔の時間ぶんの時間加重平均を取る。
- 上限の考え方 (平時): `min((初期証拠金率 − 維持証拠金率) × 0.75, 維持証拠金率)`。荒れたときは一時的に変えることがある。BTCUSDT・ETHUSDT の実値は **±0.333%** (`upperFundingRate` / `lowerFundingRate`)。
- 受け払い = 建玉の金額 (数量 × マーク価格) × funding rate。8 時間の銘柄は 00:00 / 08:00 / 16:00 UTC。
- **間隔は銘柄ごとに違う。** instruments-info (linear、2026-12-10) で返った 956 件のうち、8 時間 498・4 時間 411・1 時間 7・0 (期限付きなど) 40。`fundingInterval` (分) を銘柄ごとに読む。
- 直近の実績 (BTCUSDT、`/v5/market/funding/history` の 400 回、2026-07-29〜12-10): 平均 +0.0043% / 8 時間 (年率 +4.7%)、最大 +0.0100%、最小 −0.0086%、マイナスは 12.5%。スクリプト `scripts/pages2.py`。期間の後半は BTC が大きく下げた時期。

## 清算 (USDT 無期限)

公式ヘルプ (USDT Perpetual の清算価格、UTA の清算の流れ) による。検索で出た本文を読んだもので、原文の細部は未照合。

- きっかけ: **マーク価格** (最終約定価格ではない) が清算価格に届いたとき。建玉は破産価格 (証拠金 0% の価格) で閉じられる。
- 維持証拠金率は建玉の大きさの段 (risk limit tier) で決まる。いちばん下の段の例は 0.5%。
- 段階的に減らす: 清算が近いと、建玉を段ごとに減らして必要な維持証拠金を下げる。証拠金の比率が 100% 未満に戻れば、そこで止まる。
- 板が薄いときは OTC のマーケットメーカーに引き取らせることがあり、そのときは清算手数料がかかる。
- 保険基金と自動デレバレッジ (ADL) が USDT 無期限でどう使われるかは、今回は確かめていない (**未確認**)。

## 既知の障害・事故

- **2025-02-21: ETH のコールドウォレットからの盗難。** Safe のマルチシグを操作する画面を偽装され、署名した人が「いつものウォームウォレットへの送金」のつもりで、ウォレットのコントラクトの中身を書き換える署名をしてしまった (Bybit の公式の時系列)。約 401,347 ETH (公式の時系列で ETH の分は約 11.2 億ドル。stETH などを入れた合計で約 14.6 億ドル) が出た。CEO は「ほかのコールドウォレットは無事、出金は通常どおり、損が戻らなくても支払い能力はある」と発表。公式の時系列では、2 日以内にブリッジローン・大口の入金・OTC での購入で 12.3 億ドル相当の ETH を確保した。攻撃者は北朝鮮の Lazarus と広く報じられたが、ここでは公的機関の発表は確かめていない (**未確認**)。報道では、事故のあと 50 億ドル超の出金があった。
- このほかの大きな障害 (売買の停止など) は、今回は調べきれていない (**未確認**)。

## bot で使うときの注意

- **IP の上限 (5 秒 600 回) を超えると 10 分以上止まる。** 同じ IP の別の bot と上限を分け合う。403 が来たら全部止めて待つ。
- **funding の間隔は銘柄ごとに読む。** 8 時間と思い込むと、4 時間の銘柄 (全体の約 4 割) で年率が半分にずれる。
- **最小金額 5 USDT と数量の刻みは instruments-info から読む。** 先物 BTCUSDT の最小は 0.001 BTC で、現物 (0.000001 BTC) よりずっと大きい。
- **WebSocket は自分から 20 秒ごとに ping を送る。** つなぎ直しを入れる。
- **取引所の資金が盗まれることがある。** 2025 年はコールドウォレットでも起きた。置く資金は必要な分だけにし、API キーには出金の権限を付けない。
- 日本の居住者向けのサービスの扱い (金融庁の警告など) は、ここでは調べていない (**未確認**)。

## 出典

すべて 2026-12-10 に確認。

- 刻み・最小金額・funding の間隔と上限 (公開 API): https://api.bybit.com/v5/market/instruments-info?category=spot&symbol=BTCUSDT 、 https://api.bybit.com/v5/market/instruments-info?category=linear&symbol=BTCUSDT 、 https://api.bybit.com/v5/market/instruments-info?category=linear&limit=1000
- funding の実績 (公開 API): https://api.bybit.com/v5/market/funding/history?category=linear&symbol=BTCUSDT&limit=200
- レート制限: https://bybit-exchange.github.io/docs/v5/rate-limit
- WebSocket: https://bybit-exchange.github.io/docs/v5/ws/connect
- 手数料: https://www.bybit.com/en/help-center/article/Trading-Fee-Structure 、 https://www.bybit.com/en-US/help-center/s/article/Bybit-Spot-Fees-Explained 、 https://www.bybit.com/en/help-center/article/Bybit-Fees-You-Need-to-Know
- funding の説明: https://www.bybit.com/en/help-center/article/Introduction-to-Funding-Rate 、 https://www.bybit.com/en/help-center/article/Funding-fee-calculation
- 清算: https://www.bybit.com/en/help-center/article/Liquidation-Price-USDT-Contract 、 https://www.bybit.com/en/help-center/article/UTA-Trading-Rules-Liquidation-Process
- 2025-02 の盗難 (公式の時系列): https://www.bybit.com/en/learn/this-week-in-bybit/bybit-security-incident-timeline
- 2025-02 の盗難 (報道): https://techcrunch.com/2025/02/21/crypto-exchange-bybit-says-it-was-hacked-and-lost-around-1-4-billion 、 https://www.theblock.co/post/342667/crypto-exchange-bybit-hacked-as-over-1-billion-worth-of-eth-leaves-wallets 、 https://www.theblock.co/post/342896/bybit-ceo-says-exchange-has-closed-shortfall-in-eth-reserves-plans-to-release-audited-por-report

## 検証

未検証 (書いた担当以外による照合はまだ)。
