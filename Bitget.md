# Bitget

確認日: 2026-12-12 (数字はこの日に公式ページか公開 API で確かめたもの。確かめられなかったものは「未確認」と書いてある。報道などの二次情報はそうと書いてある)

## ひとことで

- 海外の中央集権型の取引所 (CEX)。板方式で、現物と USDT 建ての無期限先物を API v2 (`https://api.bitget.com/api/v2/`) で扱う。**先物のコピートレード** (上手な人の売買をそのまままねる) が売り。
- 手数料はいちばん下の段で 現物 0.1% / 0.1%、先物 maker 0.02% / taker 0.06% (公式の FAQ)。
- 先物の funding は 8 時間が基本で、4 時間・1 時間の銘柄もある (実測で 8 時間 547・4 時間 375・1 時間 4)。BTCUSDT の上限は ±0.3%。
- 現物 3,652 ペアのうち **3,091 は「rToken」** (rSPY・rNVDA などのトークン化した米国株)。暗号資産のペアは 561。
- **2026-09-24 にホット・ウォームウォレットから約 3.9 億ドルが盗まれたと報道** (公式の発表は未照合)。

## 仕組み

- 板方式の CEX。資産は取引所が預かる。
- API v2: 現物 `/spot/...`、先物 `/mix/...` (`productType=USDT-FUTURES` など)。新しい「UTA」(統合口座) の文書もあり、古い口座の文書は「classic」として分かれている。
- **rToken:** Bitget のトークン化した米国株・ETF。発行は「Reality Protocol」。1 トークンが 1 株に連動し USDT で売買する。株そのものの持ち分ではなく、議決権は普通は無い。配当は USDT で別に払う。注文はまず社内の突き合わせ (米国の最良気配と比べる) に回り、残りは米国の証券会社へ行く。成行は 2 秒の指値 (滑り 1% まで) になり、注文の変更はできない (公式の FAQ と API の手引き)。トークン化株全体の比較は [[トークン化株の比較]]。
- **株・商品の先物:** 2025-09-23 に米国株 25 銘柄の USDT 建て無期限先物を始めた (最大 25 倍、月曜 04:00〜土曜 04:00 (UTC+8) だけ取引、公式ブログ)。実測では先物 926 銘柄のうち 462 に `isRwa=YES` の印 (この印の公式の定義は **未確認**)。
- 運営会社: 利用規約 (2026-11-04 更新) の名義は BTG Technology Holdings Limited。
- **利用できない国 (利用規約):** 米国、カナダ全体、日本、オーストリア、フランス、ドイツ、香港、シンガポール、マレーシア、タイ、UAE、カザフスタン、ロシア、ベラルーシ、イラン、北朝鮮など。英国は一覧に無い。
- 日本: 金融庁の無登録業者の一覧に「Bitget Limited」が 2023-03 と 2024-11 の 2 回載っている。2025-06-20 に関東財務局が BTG Technology Holdings Limited に、無登録での店頭デリバティブの勧誘について警告した (どちらも公式)。

## 手数料

公式の FAQ・ヘルプによる。

| | maker | taker |
|---|---|---|
| 現物 (いちばん下の段) | 0.1% | 0.1% |
| USDT 建て先物 (いちばん下の段) | 0.02% | 0.06% |

- 現物は BGB (Bitget のトークン) で払うと 20% 引き。先物も割り引かれるかは **未確認**。
- 料率表のページ (https://www.bitget.com/fee) は JavaScript で描かれていて数字を読めなかった。
- 公開 API の値は合わない: 現物 BTCUSDT の `makerFeeRate`・`takerFeeRate` は **0.002 (0.2%)**、rSPY は 0.001。先物 BTCUSDT は 0.0002 / 0.0006 で FAQ と一致。**自分の料率は鍵の要る API で読む。**

## 最小注文単位と刻み

公開 API の実値 (2026-12-12 10:20 UTC)。

| | 価格の刻み | 数量の刻み | 最小 | その他 |
|---|---|---|---|---|
| 現物 BTCUSDT | 0.01 USDT | 0.000001 BTC | 1 USDT (`minTradeUSDT`) | |
| 先物 BTCUSDT | 0.1 USDT | 0.0001 BTC | 0.0001 BTC かつ 5 USDT | 最大 150 倍、1 注文の最大 1,200 BTC (成行 220 BTC)、指値は価格の ±5% まで |

- 銘柄ごとに違う。`/spot/public/symbols` と `/mix/market/contracts` から読む。rToken の最小は 10 USDT (rSPY の例)。

## API のレート制限

公式の API 文書 (https://www.bitget.com/docs/uta/faq.md ほか) による。

- **全体: IP ごとに 1 分 8,000 回。** 当たると 5 分で戻る。超えると HTTP 429。UTA では REST と WebSocket で枠を分け合う。残りは応答ヘッダ `x-mbx-used-remain-limit`。古い資料の「1 分 6,000 回」は今の数字ではない。
- **エンドポイントごとの上限** も別にあり、各ページに書いてある。相場の API は多くが **1 秒 20 回 (IP ごと)**。先物の発注は 1 秒 10 回 (口座ごと)、まとめ発注 1 秒 5 回、取消・変更 1 秒 10 回、コピートレードの先導役の発注は 1 秒 1 回。
- **WebSocket:** 接続の要求は IP ごとに 5 分 300 回、接続は IP ごとに 100 本まで。1 接続の購読は 1,000 チャンネルまで (50 未満を勧める)、購読の要求は 1 時間 240 回。**30 秒ごとに "ping" を送る** (2 分来ないと切られる)。ping は 5 秒 10 回まで。切断を繰り返す IP は締め出されることがある。

## funding (USDT 無期限)

公式ヘルプ (2024-10-22 の記事) による。

- 計算: `F = clamp([P + clamp(I − P, −0.05%, 0.05%)] ÷ (8 ÷ N), 下限, 上限)`。I (金利) は 8 時間 0.01%、P (プレミアム指数) は 5 秒ごとに取って時間加重平均。N は間隔 (時間)。
- 上限は既定で ±0.75 × 維持証拠金率 (倍率は 0.01〜2 で変えられる)。BTCUSDT は API で **±0.3%** (`current-fund-rate` の `maxFundingRate`)。
- 8 時間の銘柄は 00:00・08:00・16:00 (UTC+8)。記事は「2 時間・4 時間の銘柄もある」と書く。間隔が自動で変わるかは **未確認**。今の間隔は `/mix/market/current-fund-rate` の `fundingRateInterval` か `contracts` の `fundInterval` で分かる。
- 実測 (2026-12-12 10:20 UTC、`/mix/market/contracts`): 926 銘柄のうち **8 時間 547・4 時間 375・1 時間 4** (2 時間は 0)。
- 実測 (BTCUSDT、`/mix/market/history-fund-rate` の直近 270 回 = 2026-09-13〜12-12): 平均 +0.00454%/8 時間 (年率 +5.0%)、マイナスは 16.3%。

## 清算 (USDT 無期限)

公式ページによる。

- **マーク価格** で見る。維持証拠金の比率が 100% に届くと清算。2 段目以上の大きい建玉は、まず 1 段下げるぶんだけ一部を清算する。残りは破産価格で保険基金が引き取る。
- 清算の手数料 0.06% (段ごとの維持証拠金率に上乗せ。2025-12-15 の記事)。
- 保険基金は銘柄ごとのものと共同のものがある。銘柄ごとの基金は残高が 0 以下で、共同の基金は 12 時間の最高から 50% 減ったときなどに **自動デレバレッジ (ADL)** が動く (2026-09-22 の記事)。
- 段ごとの維持証拠金率の数字は **未確認** (「Position tiers」のページにある)。

## コピートレード (先物)

公式ヘルプ (2026-01-09 の新しい先物コピートレード) による。

- 申し込んで認められた先導役 (「Elite trader」) が、専用の区画で売買する。そこでの売買だけがまねされる。
- 先導役が受け取る利益の取り分は 0〜10% で、先導役が決める。まねする最低額も先導役が決められる。
- まねしていない人には、建玉が 1 時間遅れで見える。
- 古い仕組み (2023 年) は段で 10〜20% の取り分だった。1 人の先導役に付ける人数の上限は **未確認**。
- API でもまねする側・される側の操作ができるが、先導役の発注は 1 秒 1 回までと遅い。

## 準備の証明 (PoR)

- 最新で見つかったもの: 2026-10 (48 回目、2026-10-30 公開)、**全体 115%**。対象を 4 資産から 19 資産に広げた回で、それより前と単純には比べられない。BTC 30,762・ETH 215,368・USDT 9.25 億・USDC 1.51 億を保有 (公式ブログ)。PoR のページは数字を読めなかった。2026-11 の分は見つからなかった。

## 実測 (公開 API、2026-12-12 10:20 UTC)

スクリプト `scripts/exchanges2.py bitget`。

- 現物 **3,652 ペア** (online 3,645・halt 7)。うち **rToken 3,091**、それ以外 561。
- **rToken の 24h 出来高は API の値で合計 約 8,556 億ドル** (例: RSPYUSDT 321 億ドル = 4,539 万株ぶん)。暗号資産のペア全体 (約 8.3 億ドル) の 1,000 倍で、米国の SPY ETF そのものの 1 日の売買代金と並ぶ大きさ。**そのまま信じない** (単位・数え方の違いか、実際の売買か、**未確認**)。
- rToken を除く現物 USDT 建ての 24h 出来高: BTC 3.10 億ドル / ETH 1.12 億 / SOL 0.79 億 / XRP 0.59 億 / NEAR 0.38 億 / USDC 0.36 億。
- USDT 先物 **926 銘柄**。24h 出来高の上位は BTC 20.4 億ドル / SOXL 8.0 億 / ETH 6.4 億 / XAU 1.8 億 / NVDA 1.2 億 / SOXS 1.1 億 / SOL 1.0 億。**株・商品の perp が上位に多い。**
- BTC の最良気配: 現物 47,683.67 / 47,683.68 (幅 0.01 USDT、刻みいっぱい)、先物 47,664.8 / 47,664.9 (幅 0.1 USDT = 0.02 bp、刻みいっぱい)。

## 既知の障害・事故

- **2025-04-20:** VOXELUSDT の先物で「異常な取引」。Bitget は相場操縦を疑い、24 時間以内に不正な取引を巻き戻すと発表し、補償も出した (報道)。**約定が後から取り消されることがある** 例。
- **2026-07-02:** EU の MiCA の認可をオーストリアの FMA に申請。認可までは EU の人に提供しない (公式)。
- **2026-09-24 のハッキング (報道):** 18:31 UTC に発覚。ホットとウォームのウォレットから、最初 3.516 億ドル、のちに **3.875 億ドル** と発表。ウォレットの仕組みのデータが偽装されたのが原因で、秘密鍵は盗まれていないと CEO。出金を止め、4.64 億ドル超の保護基金で全額を補うとした。CEO は北朝鮮を名指ししたが証明はされていない。**公式の発表の原文は今回は照合していない。**
- **2026-11-05:** タイの SEC が、Bitget の運営会社 BG Limited を 2022〜2025 年の無認可営業で刑事告発し、2026-12-05 からの接続の遮断を求めた (報道)。
- BGB の焼却 (2026 年)、経営陣の交代、大きな障害は **未確認**。

## bot で使うときの注意

- **日本の居住者は利用規約で対象外**、金融庁の警告も出ている。公開 API を読むところまで。
- **funding の間隔は銘柄ごとに読む。** 4 割は 4 時間。`fundInterval` (時間) は文字列で返る。
- **IP 全体の 1 分 8,000 回** と **エンドポイントごとの 1 秒 20 回** の両方に当たらないようにする。429 のあとは 5 分戻らない。
- **現物の一覧の 8 割以上は rToken。** 暗号資産の銘柄だけを見たいときは `baseCoin` が `r` + 大文字の銘柄を外す。出来高を足し合わせると rToken の大きな値に引きずられる。
- **株の perp は取引時間がある** (平日だけ)。閉まっている間の値の扱いに気を付ける。
- **約定が後から取り消されたことがある** (2025-04 の VOXEL)。薄い銘柄の急な値動きは、取引所の判断で無かったことにされうる。
- 取引所の資金が盗まれることがある (2026-09 の報道)。置く資金は必要な分だけにし、API キーに出金の権限を付けない。

## 出典

すべて 2026-12-12 に確認。

- 公開 API (実測): https://api.bitget.com/api/v2/spot/public/symbols 、 https://api.bitget.com/api/v2/spot/market/tickers 、 https://api.bitget.com/api/v2/spot/market/orderbook?symbol=BTCUSDT&limit=1 、 https://api.bitget.com/api/v2/mix/market/contracts?productType=USDT-FUTURES 、 https://api.bitget.com/api/v2/mix/market/tickers?productType=USDT-FUTURES 、 https://api.bitget.com/api/v2/mix/market/current-fund-rate?symbol=BTCUSDT&productType=USDT-FUTURES 、 https://api.bitget.com/api/v2/mix/market/history-fund-rate?symbol=BTCUSDT&productType=USDT-FUTURES
- 手数料: https://www.bitget.com/support/articles/12560603820584 (現物)、 https://www.bitget.com/support/articles/12560603892734 (先物)
- レート制限: https://www.bitget.com/docs/uta/faq.md 、 https://www.bitget.com/docs/classic/faq.md 、 https://www.bitget.com/docs/uta/quick-start.md 、 https://www.bitget.com/docs/classic/rest-api.md 、 https://www.bitget.com/docs/catalog/classic-contract-market/classic-contract-market 、 https://www.bitget.com/docs/catalog/classic-contract-trade/classic-contract-trade
- funding: https://www.bitget.com/support/articles/12560603817108
- 清算: https://www.bitget.com/futures/introduction/liquidation-summarize 、 https://www.bitget.com/support/articles/12560603812664 、 https://www.bitget.com/support/articles/12560603895828 、 https://www.bitget.com/support/articles/360059239211
- コピートレード: https://www.bitget.com/support/articles/12560603847588 、 https://www.bitget.com/support/articles/12560603777069 (古い仕組み)
- rToken: https://www.bitget.com/docs/uta/reality-trading-guide.md 、 https://www.bitget.com/support/articles/12560603887176
- 株の先物: https://www.bitget.com/blog/articles/bitget-launches-usdtm-stock-futures-2025
- 準備の証明: https://www.bitget.com/blog/articles/bitget-october-2026-proof-of-reserves
- MiCA の申請: https://www.bitget.com/support/articles/12560603885949
- 利用規約: https://www.bitget.com/support/articles/360014944032
- 日本: https://www.fsa.go.jp/ordinary/chuui/angoushisan_mutouroku.html 、 https://lfb.mof.go.jp/kantou/rizai/pagekthp033000339.html
- 報道: https://decrypt.co/379350/bitget-hack-387m-what-happened-why-north-korea-suspect (2026-09 のハッキング)、 https://coingape.com/bitget-faces-dec-5-thai-access-ban-as-regulators-target-years-of-unlicensed-local-promotion/ (タイ)、 The Block 2025-04-20 (VOXEL。記事の URL は控えておらず **未確認**)

## 検証

- 2026-12-15: 別の目で確認。公開 API (`/spot/public/symbols`、`/mix/market/contracts?productType=USDT-FUTURES`、`/mix/market/current-fund-rate?symbol=BTCUSDT`) と、公式の API 文書 (UTA の FAQ の原文の Markdown) を読んで突き合わせた。現物 BTCUSDT の刻み (価格 2 桁・数量 6 桁)・最小 1 USDT・API の料率 0.002 (FAQ の 0.1% と合わない点もページの書いたとおり)、先物 BTCUSDT の刻み 0.1・0.0001 BTC・最小 5 USDT・最大 150 倍・1 注文の最大 1,200 BTC (成行 220)・指値は ±5%・料率 0.0002 / 0.0006・funding 8 時間と上限 ±0.3%、先物の `isRwa=YES` 462、現物 3,652 ペア (r で始まる株のトークンが約 3,090)、IP ごとの全体の上限 8,000 回/分・当たると 5 分で戻る・429・`x-mbx-used-remain-limit` は同じだった。先物の銘柄は 926 → 925、funding の間隔は 8 時間 547・4 時間 373・1 時間 5 (12-12 は 375・4) と少し動いていたが、書き換えはしていない。直したところは無い。料率表のページ、清算・保険基金・ADL のヘルプ、コピートレードの決まり、2026-09-24 の盗難の報道、利用できない国は、今回は確かめていない。
