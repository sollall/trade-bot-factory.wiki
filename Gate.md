# Gate

確認日: 2026-12-12 (数字はこの日に公式ページか公開 API で確かめたもの。確かめられなかったものは「未確認」と書いてある。報道などの二次情報はそうと書いてある)

## ひとことで

- 海外の中央集権型の取引所 (CEX)。旧名 Gate.io、**2025-05-19 から gate.com** (gate.io は転送される)。板方式で、現物と USDT 建ての無期限先物を API v4 (`https://api.gateio.ws/api/v4/`) で扱う。
- **上場銘柄がとても多い。** 実測で現物 2,120 ペア (USDT 建て 1,970)、無期限先物 1,036 銘柄。ただし **USDT 建て現物の半分近く (920) は 1 日の出来高が 1 万ドル未満**。
- 手数料はいちばん下の段で 現物 0.1% / 0.1%、先物 maker 0.02% / taker 0.05% (公式の解説記事。料率表のページは読めず)。
- 先物の funding の間隔は銘柄ごとに違い、**上限に張り付くと自動で 1 時間ごとに縮む**。
- 準備の証明 (PoR) は自社で出している。最新 2026-10-18 時点で全体 118.49%。

## 仕組み

- 板方式の CEX。資産は取引所が預かる。
- API v4: 現物 `/spot/...`、USDT 建て無期限先物 `/futures/usdt/...`、コイン建て `/futures/btc/...`、期限付き `/delivery/...` など。先物の数量は「枚」で、1 枚の大きさは `quanto_multiplier` (BTC_USDT は 0.0001 BTC)。
- 利用できない地域 (利用規約、2026-07-22 更新、一部): 米国・カナダ・日本・英国・中国本土・香港・シンガポール・韓国・フランス・ドイツ・オランダ・スペイン・インド・UAE など。規約の準拠法はパナマ。運営会社の名前は規約の読めた範囲に無く **未確認**。
- 日本の金融庁の「無登録で勧誘した海外業者」の一覧 (2026-11 更新) に Gate は載っていない (Bybit・Bitget などは載っている)。ただし日本は利用規約で対象外。

## 手数料

| | maker | taker | 出典 |
|---|---|---|---|
| 現物 (VIP0) | 0.10% | 0.10% | 公式の解説記事 (2026-11-04 更新) |
| 無期限先物 (VIP0) | 0.020% | 0.050% | 同上 |

- 料率表のページ (https://www.gate.com/fee) は JavaScript で描かれていて数字を読めなかった。解説記事の中にも「基本の現物手数料 0.20%」という食い違う一文がある。**料率は自分の口座の API (鍵が要る) で確かめる。**
- 公開 API の値も一致しない: 現物 BTC_USDT の `fee` は `0.2` (%)、先物 BTC_USDT の `maker_fee_rate` は −0.0001 (−0.01%)・`taker_fee_rate` は 0.00075 (0.075%)。公式 SDK の説明では、これは銘柄ごとの設定で、マイナスはリベート。口座の段との関係は **未確認**。
- GT (Gate のトークン) で払うと割り引かれる。割引率は **未確認**。

## 最小注文単位と刻み

公開 API の実値 (2026-12-12 10:20 UTC)。

| | 価格の刻み | 数量の刻み | 最小 | その他 |
|---|---|---|---|---|
| 現物 BTC_USDT | 0.1 USDT | 0.000001 BTC | 0.000001 BTC かつ 3 USDT | |
| 無期限 BTC_USDT | 0.1 USDT | 1 枚 (= 0.0001 BTC) | 1 枚 | 最大 200 倍、維持証拠金率 0.3% (最初の段)、1 注文の最大 1,200 万枚 |

- 銘柄ごとに違う。`/spot/currency_pairs` と `/futures/usdt/contracts` から読む。

## API のレート制限

公式 (https://www.gate.com/docs/developers/apiv4/en/) による。

- **鍵の要らない API:** エンドポイントごとに **10 秒 200 回**、IP ごと。
- **現物の発注・まとめ発注・変更:** 合わせて **1 秒 10 回** (口座と銘柄ごと)。取消は 1 秒 200 回。
- **先物の発注・変更:** 合わせて 1 秒 100 回。取消は 1 秒 200 回。
- そのほかの鍵の要る API はおおむねエンドポイントごとに 10 秒 150〜200 回。
- 残りは応答ヘッダ `X-Gate-RateLimit-Requests-Remain`・`X-Gate-RateLimit-Limit`・`X-Gate-RateLimit-Reset-Timestamp`。超えると **HTTP 429**。締め出しの長さは書いていない (**未確認**)。
- 文書のサイトは curl などの自動の取得を拒むことがある (今回は取得ツール経由で読めた)。

## funding (USDT 無期限)

公式ヘルプ (2022-08-17 の記事) と公式 SDK の説明による。

- 計算: `F = clamp[(平均プレミアム指数 + clamp(8 時間の金利 − 平均プレミアム指数, −0.05%, 0.05%)) ÷ (8 ÷ N), −上限, 上限]`。N は間隔 (時間)。金利は暗号資産の銘柄で 1 日 0.03% (8 時間 0.01%)、株・商品などは 0。60 秒ごとに計算。
- 上限 = (1 ÷ 最大レバレッジ − 維持証拠金率) × `funding_cap_ratio` (BTC_USDT は 0.75)。この欄は API の変更履歴で廃止予定とされている。
- **間隔は動く。** 決済のときに上限に張り付いた銘柄は 1 時間ごとに切り替わり、絶対値 0.025% 未満が 16 回続くと 4 時間に戻る。株・商品などは 8 時間のまま。最初から 4 時間の銘柄の決め方は **未確認**。
- 実測 (2026-12-12 10:20 UTC、`/futures/usdt/contracts`): 1,036 銘柄のうち **8 時間 673・4 時間 358・1 時間 5**。`funding_interval` (秒) を銘柄ごとに読む。BTC_USDT は 8 時間。
- 実測 (BTC_USDT、`/futures/usdt/funding_rate` の直近 90 回 = 2026-11-12〜12-12): 平均 +0.00265%/8 時間 (年率 +2.9%)、マイナスは 23.3%。

## 清算 (USDT 無期限)

公式ヘルプ (2021 年の記事)。

- 維持証拠金率を割った建玉が清算される。板で閉じきれない分は **保険基金** が破産価格で引き取る。保険基金は残った維持証拠金・清算の利益・Gate の補充でまかない、毎日 00:00 UTC に残高を更新。
- 市場でも保険基金でも吸収できないときは **自動デレバレッジ (ADL)**。利益の出ている建玉から、利益率と維持証拠金率で順位を付けて減らす。
- 維持証拠金の段ごとの数字は **未確認** (BTC_USDT の最初の段は API で 0.3%)。

## 上場と上場廃止

- 銘柄の数: 公式のトップページは「5,500+ coins」、公式ブログは本文「3,800 以上」・表「3,500+」と書き、**公式の数字どうしが合わない**。実測の現物 2,120 ペアとも数え方が違う (入出金だけの通貨を含むかなど、**未確認**)。
- 上場廃止の告知の例 (2026-08-12 の公式の告知): 告知の時点で入金はもう止まっていて、約 7 日後 (2026-08-19 03:00 UTC) に現物の取引を止めた。理由は「活発な取引の基準に届かない」で、基準は書いていない。そのあと 1 人 100 USDT までの買い取りの申し込みがあった。
- **「ST」の印:** 2025-07-14 から現物の銘柄一覧の API に `st_tag` が付き、`true` は「取引所がリスクを審査中」の意味 (公式の告知)。ST の基準は **未確認**。
- **他所で廃止された銘柄が Gate に残るか:** 公式の方針は見つからなかった。[[実測結果]] 20 節では、Binance が 2024-12〜2026-12 に上場廃止した 82 銘柄のうち、Gate の現物で値が取れたのは 34 銘柄だけ (残り 48 は Gate でも `INVALID_CURRENCY_PAIR`)。**残ることはあるが、Gate でも廃止されることが多い。**

## 準備の証明 (PoR)

- 最新 (公式の告知、2026-10-21 公開、2026-10-18 時点): 準備 86.88 億ドル、利用者の純資産 73.32 億ドル、**全体 118.49%**。BTC 121.60% (25,727 BTC に対し 21,156 BTC)、ETH 123.78%、ステーブル合計 116.59%、GT 129.00%。対象 500 資産。
- 方式: マークルツリーと zk-SNARK。利用者が自分で確かめるツールがある。実装を Hacken が 2024-01-03 に点検。監査法人の名前は告知に無く、自己申告のもの (DefiLlama も自己申告と分類、検索の抜粋)。

## 実測 (公開 API、2026-12-12 10:20 UTC)

スクリプト `scripts/exchanges2.py gate`。

- 現物 **2,120 ペア** (取引できる 2,119)。建て通貨は USDT 1,970・USDC 66・ETH 27・BTC 21・USD1 13。
- 現物 USDT 建ての 24h 出来高合計 約 15.4 億ドル。上位は BTC 6.43 億 / ETH 1.89 億 / SOL 0.96 億 / USDC 0.58 億 / XRP 0.34 億 / EVAA 0.26 億 / NEAR 0.23 億。**1 万ドル未満が 920 ペア。**
- USDT 無期限 **1,036 銘柄** (上場廃止の手続き中 `in_delisting` は 0)。24h 出来高の上位は BTC 27.2 億ドル / ETH 20.2 億 / ZEC 5.0 億 / SOXL 3.8 億 / SOL 2.5 億 / XAU 2.1 億。株・金の perp が上位に入る。
- BTC の最良気配: 現物 47,686.7 / 47,686.8、先物 47,663.8 / 47,663.9 (どちらも幅 0.1 USDT = 0.02 bp、刻みいっぱい)。

## 既知の障害・事故

- **2018-11-03〜06:** アクセス解析の StatCounter のスクリプトが書き換えられ、Gate.io のページで BTC の出金先が差し替えられた (ESET の調査。被害額は不明)。
- **2024-05-22:** 香港の関連会社 Gate.HK が香港 SFC への認可の申請を取り下げ、現地のサービスを畳んだ (報道)。
- **2026-07:** 利用者が「口座から 170 万ドルが抜かれた」と訴え、Gate は最初は侵入を否定、のちに謝って調査を約束した。7 日で約 2.07 億ドルが純流出 (報道。弁済の結果は **未確認**)。
- ほかに出回っている「2018 年に 2.3 億ドル」「2025-11 に 2 億ドル」などの話は確かめられなかった (**未確認**)。

## bot で使うときの注意

- **日本の居住者は利用規約で対象外。** 公開 API を読むところまで。
- **銘柄は多いが、ほとんどは薄い。** 出来高と板を見てから使う。価格の参照に使うと、薄い銘柄は外れ値が混じる。
- **funding の間隔は銘柄ごとに、しかも途中で変わる。** 上限に張り付くと 1 時間ごとになる。毎回 `funding_interval` を読み直す。
- **先物の数量は枚。** `quanto_multiplier` を掛けて BTC などの量に直す。
- **公開 API の手数料の欄は、自分の料率ではない** ことがある (上の食い違い)。
- 上場廃止は告知から約 1 週間で取引が止まり、告知の時点で入金が止まっていることがある。`st_tag` の付いた銘柄は審査中。
- 取引所の資金・口座が狙われることがある。置く資金は必要な分だけにし、API キーに出金の権限を付けない。

## 出典

すべて 2026-12-12 に確認。

- 公開 API (実測): https://api.gateio.ws/api/v4/spot/currency_pairs 、 https://api.gateio.ws/api/v4/spot/tickers 、 https://api.gateio.ws/api/v4/spot/order_book?currency_pair=BTC_USDT&limit=1 、 https://api.gateio.ws/api/v4/futures/usdt/contracts 、 https://api.gateio.ws/api/v4/futures/usdt/tickers 、 https://api.gateio.ws/api/v4/futures/usdt/order_book?contract=BTC_USDT&limit=1 、 https://api.gateio.ws/api/v4/futures/usdt/funding_rate?contract=BTC_USDT
- API 文書・レート制限: https://www.gate.com/docs/developers/apiv4/en/
- 欄の説明 (公式 SDK): https://github.com/gateio/gateapi-python/blob/master/docs/Contract.md
- 手数料: https://www.gate.com/learn/articles/gatecom-fees-explained 、 https://www.gate.com/fee (数字は読めず)
- funding: https://www.gate.com/help/futures/futures-logic/27569/funding-rate-and-funding-fee
- 清算: https://www.gate.com/help/futures/futures_logic/22081/instructions-of-insurance-fund 、 https://www.gate.com/help/futures/futures-logic/22082/instructions-of-auto-deleveraging-adl
- 銘柄の数・名前の変更: https://www.gate.com/ 、 https://www.gate.com/blog/gate.io-vs-gate.com-official-domain-migration-explained
- 上場廃止の例: https://www.gate.com/announcements/article/101101
- ST の印: https://www.gate.com/announcements/article/46105
- 準備の証明: https://gate.com/announcements/article/102351 、 https://www.gate.com/proof-of-reserves
- 利用規約: https://www.gate.com/legal/user-agreement
- 金融庁の一覧: https://www.fsa.go.jp/ordinary/chuui/angoushisan_mutouroku.html
- 二次情報: https://www.eset.com/blog/en/research/supply-chain-attack-cryptocurrency-exchange-gate-io (2018)、 https://www.theblock.co/post/296203/gate-io-affiliate-withdraws-license-application-in-hong-kong-winds-down-local-services (2024、抜粋)、 https://cryptobriefing.com/gate-207m-outflows-user-theft-incident/ (2026-07)

## 検証

未検証 (書いた担当以外による照合はまだ)。
