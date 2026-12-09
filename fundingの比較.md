# fundingの比較

確認日: 2026-12-10 (実測は公開 API、期間 2026-09-10 22:00 〜 2026-12-09 22:00 UTC の 90 日、取得は 2026-12-10 07:05〜07:15 JST。計算の式と上限は各取引所のページ (確認日 2026-12-06〜12-10) の公式文書と、2026-12-10 の公開 API の値。確かめられなかったものは「未確認」と書いてある)

## ひとことで

- **DEX (Hyperliquid・Lighter) は、取引所 (Binance・Bybit・OKX) より年率 2〜4% 高い。** 6 銘柄の平均で、HL は Binance より年率 2.6%、Bybit より 4.2% 高い。取引所 3 つの中では Binance がいちばん高く、Bybit がいちばん低い。
- **水準は年率 2〜10%。** 平常時の「金利ぶん」(8 時間 0.01% = 年率約 11%) より下で、どこも買いが払う向き (正) が 6〜9 割。
- **間隔は HL と Lighter が全銘柄 1 時間、取引所 3 つは 8 時間。** 例外は Binance の HYPE (4 時間)。比べるときは年率にそろえる。
- **差の「向き」は続くが、大きさは続かない。** 前半 44 日と後半 45 日の差の相関は、60 個 (10 組 × 6 銘柄) で +0.40。前半に年率 3% 超開いた差を後半も持つと、取れたのは年率 +2.3%。両方に証拠金を置くので資金あたりでは半分ほど。**薄い** ([[実測結果]] 1 節と同じ結論)。

## 調べ方

- スクリプト: `scripts/funding_compare.py` (標準ライブラリだけ、鍵不要、読み取りだけ。`python3 -I funding_compare.py [日数]`)
- 銘柄: BTC・ETH・SOL・XRP・DOGE・HYPE の USDT 建て無期限先物 (取引所 3 つ) と、同じ名前の perp (HL・Lighter)
- 年率: 1 回ごとの率を UTC の 1 日ごとに足し、その平均 (または中央値) × 365。端の 2 日を外した 89 日。どこも「買いが払う向きが正」
- 正の割合: 1 回ごとの率が 0 より大きい回の割合 (0 ちょうどは入れない)
- 差: 同じ日の年率の差 (行 − 列)。前半 / 後半は 89 日を 44 日と 45 日に分けた平均
- 相場: 期間の後半は BTC が大きく下げた時期 (12-10 時点で約 5 万ドル)
- データ:
  - Binance `https://fapi.binance.com/fapi/v1/fundingRate` (1 回 200 件ずつ取った。それ以上で 403 が出た報告があるため。今回 403 は出なかった)、上限と間隔は `/fapi/v1/fundingInfo`
  - Bybit `https://api.bybit.com/v5/market/funding/history`、上限と間隔は `/v5/market/instruments-info`
  - OKX `https://www.okx.com/api/v5/public/funding-rate-history` の `realizedRate`、上限は `/api/v5/public/funding-rate`
  - Hyperliquid `https://api.hyperliquid.xyz/info` の `fundingHistory` (429 を避けるため 1 回ごとに 3 秒空けた。今回 429 は出なかった)
  - Lighter `https://mainnet.zklighter.elliot.ai/api/v1/fundings` (`rate` は **%/時**。`direction` が `"long"` なら正。[[実測結果]] 11 節)、上限は `orderBookDetails`
- 取れた回数: Binance・Bybit・OKX は 270 回 (8 時間ごと。Binance の HYPE は 540 回 = 4 時間ごと)、HL・Lighter は 2,160 回 (1 時間ごと)。欠けは無かった

## 年率 (平均 / 中央値) と正の割合

| 銘柄 | Binance | Bybit | OKX | Hyperliquid | Lighter |
|---|---|---|---|---|---|
| BTC | 5.1% / 5.7% (88%) | 4.5% / 4.6% (84%) | 5.0% / 5.0% (84%) | 8.2% / 9.3% (89%) | 8.5% / 10.1% (92%) |
| ETH | 3.8% / 4.5% (80%) | 3.2% / 3.8% (76%) | 2.9% / 4.1% (76%) | 7.0% / 8.5% (86%) | 6.5% / 8.1% (84%) |
| SOL | 3.5% / 4.0% (74%) | 2.1% / 1.4% (60%) | 3.1% / 3.6% (70%) | 5.4% / 6.0% (79%) | 3.1% / 7.2% (75%) |
| XRP | 4.2% / 4.5% (74%) | 2.4% / 2.3% (64%) | 3.9% / 4.4% (74%) | 6.6% / 9.0% (80%) | 3.3% / 7.3% (71%) |
| DOGE | 4.7% / 4.6% (80%) | 2.1% / 1.9% (63%) | 5.0% / 4.8% (80%) | 6.2% / 8.7% (78%) | 8.7% / 10.5% (93%) |
| HYPE | 6.9% / 8.5% (85%) | 3.9% / 4.8% (75%) | 5.0% / 5.4% (81%) | 10.2% / 9.9% (91%) | 8.3% / 9.2% (90%) |

- かっこ内は正の割合。
- HL と Lighter は中央値が平均より高い。ふだんは金利ぶん (年率約 11%) 近くにいて、ときどき大きく負に振れる形。とくに Lighter の SOL (平均 3.1%、中央値 7.2%) と XRP (3.3% / 7.3%) は、負に振れた日が平均を下げている (SOL の 1 時間の最小は −0.0279%)。
- [[実測結果]] 1 節 (同じ 90 日の考え方、取得日が少し前) と比べると、BTC は HL 8.1% → 8.2%、Binance 5.4% → 5.1%、Bybit 4.8% → 4.5%、OKX 5.2% → 5.0%。期間が少しずれた分の違いで、食い違いは無い。Lighter は 1 節では約 31 日で BTC 9.1%・SOL 0.1% だったが、90 日では BTC 8.5%・SOL 3.1%。

## 間隔・計算の式・上限

| 場 | 間隔 (2026-12-10 の API) | 計算の形 | 上限 (1 回あたり、API の実値) | 出典 |
|---|---|---|---|---|
| Binance USDⓈ-M | 6 銘柄のうち 5 つは 8 時間、HYPE は 4 時間。全体では銘柄ごとに 1・4・8 時間 | `[平均プレミアム + clamp(金利 − プレミアム, ±0.05%)] / (8 / N)`、金利 1 日 0.03% | BTC・ETH ±0.3%、SOL・XRP ±0.375%、DOGE ±0.4875%、HYPE ±2% | [公式 FAQ](https://www.binance.com/en/support/faq/introduction-to-binance-futures-funding-rates-360033525031)、`/fapi/v1/fundingInfo` |
| Bybit | 6 銘柄とも 8 時間。全体では 8 時間が約半分、4 時間が約 4 割 | `clamp[平均プレミアム + clamp(金利 − 平均プレミアム, ±0.05%), 上限, 下限]`、金利 1 日 0.03% | BTC・ETH ±0.333%、SOL・XRP ±0.5%、DOGE ±0.58%、HYPE ±0.63% | [公式の説明](https://www.bybit.com/en/help-center/article/Introduction-to-Funding-Rate)、`instruments-info` の `upperFundingRate` |
| OKX | 6 銘柄とも 8 時間。上限・下限に届くと 4 → 2 → 1 時間に縮む | `clamp[(平均プレミアム + clamp(金利 − 平均プレミアム, ±0.05%)) / (8 / N), 上限, 下限]`、金利 0.01% | BTC ±0.375%、ETH・SOL・XRP・DOGE ±0.75%、HYPE ±1% | [公式ヘルプ](https://www.okx.com/help/iv-introduction-to-perpetual-swap-funding-fee)、`/api/v5/public/funding-rate` |
| Hyperliquid | 全銘柄 1 時間 | 8 時間あたりの率 `平均プレミアム + clamp(金利 − プレミアム, ±0.05%)` の 1/8 を毎時。金利 8 時間 0.01% | 全銘柄 1 時間 0.5% | [公式 Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding) |
| Lighter | 全銘柄 1 時間 | プレミアム × 倍率 (暗号資産は ×1) を金利のほうへ ±0.05% 寄せ、±BigClamp で切り、8 で割る。金利 8 時間 0.01% | 6 銘柄とも BigClamp 4% / 8 時間 = **0.5% / 時** (`funding_clamp_big`) | [公式 Funding](https://docs.lighter.xyz/trading/funding)、`orderBookDetails` |

- 5 か所とも「金利 8 時間 0.01% + プレミアム」の同じ形。違いは間隔と上限と、プレミアムの取り方 (板のどの値段を使うか、毎分か毎分ランダムか)。
- 実際の 90 日の 1 回あたりの最大は、取引所 3 つはどれも +0.0100%/回 (= 金利ぶんで頭打ち。ただし 4 時間ごとの Binance の HYPE は +0.0050%/回)、HL は HYPE の +0.0217%/時。**上限に届いた回は 5 か所とも無かった。**
- 取引所 3 つは 8 時間の率が +0.0100% ちょうどで止まる回が多い (平常時は金利ぶんに張り付く)。HL・Lighter は 1 時間の率で、金利ぶんは 0.00125% (Lighter の API の丸めでは 0.0012%)。

## 取引所どうしの差 (年率、行 − 列)

6 銘柄の平均。かっこ内は前半 / 後半の相関 (銘柄 6 個だけなので参考)。

| | Bybit | OKX | Hyperliquid | Lighter |
|---|---|---|---|---|
| Binance | +1.7% | +0.6% | **−2.6%** | −1.7% |
| Bybit | | −1.1% | **−4.2%** | −3.4% |
| OKX | | | **−3.1%** | −2.3% |
| Hyperliquid | | | | +0.9% |

銘柄ごと (年率、前半 → 後半)

| 組 | BTC | ETH | SOL | XRP | DOGE | HYPE |
|---|---|---|---|---|---|---|
| HL − Binance | +3.1 (+4.3 → +1.9) | +3.2 (+4.7 → +1.8) | +1.9 (+3.5 → +0.3) | +2.4 (+6.7 → −1.8) | +1.5 (+6.0 → −2.9) | +3.3 (+3.5 → +3.1) |
| HL − Bybit | +3.7 | +3.8 | +3.3 | +4.2 | +4.1 | +6.3 |
| Lighter − Binance | +3.3 (+3.1 → +3.5) | +2.7 (+2.1 → +3.4) | −0.5 | −0.9 | +4.1 (+4.8 → +3.4) | +1.4 |
| Lighter − HL | +0.3 | −0.5 | −2.3 | −3.3 | +2.5 (−1.3 → +6.2) | −1.9 |
| Binance − Bybit | +0.6 | +0.6 | +1.5 | +1.8 | +2.6 | +3.0 |

- HL − Binance は [[実測結果]] 1 節の表 (BTC +2.7%、ETH +3.2%、SOL +1.8%、HYPE +3.2%) とほぼ同じ。
- HL が取引所より高い日は 6 割〜8 割 (BTC・ETH で 80%)。
- 日ごとの年率の相関は、取引所どうしで +0.68〜+0.72、取引所と DEX、DEX どうしで +0.41〜+0.52。DEX は取引所と動きがそろいにくい。

## 差は続くか (前半と後半)

- **60 個 (10 組 × 6 銘柄) の前半の差と後半の差の相関は +0.40。** 「DEX が取引所より高い」という向きは後半も残ったが、大きさは縮んだものが多い (HL − Binance は 6 銘柄とも後半が小さく、XRP・DOGE は向きが逆になった)。
- 前半に差が年率 3% 超あった 29 個を、同じ向きで後半も持つと、取れた差は **年率 +2.3%**。
- 組ごと (銘柄 6 個、参考): Lighter と取引所 3 つの組は +0.74〜+0.86 と続きやすく、HL と取引所の組は −0.82〜−0.15 で続かない。HL − Binance の −0.82 は、前半に大きく開いた銘柄 (XRP・DOGE) ほど後半に縮んだため。
- [[実測結果]] 1 節 (HL の全 66 銘柄 × Binance・30 日で相関 −0.10、追いかけると −0.5%) とは対象と期間が違う。主要 6 銘柄だけで見ると、向きはある程度続く。ただし大きさは年率 2〜4%。
- 両方に証拠金を置くので、資金あたりの年率はこの半分ほど (片側 1 倍なら半分)。往復の手数料 ([[手数料の比較]]: HL 先物 0.09%、Binance 先物 0.10%) を引くと、数か月持っても残りは年率 1% 前後の見当 (推測)。

## 当てにならないところ

- 90 日、1 つの期間だけ。後半は BTC が大きく下げた時期。
- 前半と後半の相関は 60 個だが、同じ銘柄・同じ組の値が重なっていて、独立な 60 個ではない。組ごとの相関は 6 個から出していて、ほぼ参考。
- Lighter の `direction` の意味は文書で **未確認** ([[実測結果]] 11 節の解釈を使った)。`rate` は 0.0001%/時 刻みで丸めてある。
- Binance の「200 件を超えると 403」は報告を受けてそうしたもので、この取得では確かめていない (**未確認**)。
- 上限は 2026-12-10 の値。Bybit・OKX は荒れたときに上限や間隔を変えることがあり、期間中ずっと同じだったかは **未確認**。

## 出典

- Binance funding (FAQ): https://www.binance.com/en/support/faq/introduction-to-binance-futures-funding-rates-360033525031 、間隔と上限 (公開 API): https://fapi.binance.com/fapi/v1/fundingInfo 、実績: https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&limit=200
- Bybit funding: https://www.bybit.com/en/help-center/article/Introduction-to-Funding-Rate 、間隔と上限: https://api.bybit.com/v5/market/instruments-info?category=linear&symbol=BTCUSDT 、実績: https://api.bybit.com/v5/market/funding/history?category=linear&symbol=BTCUSDT&limit=200
- OKX funding: https://www.okx.com/help/iv-introduction-to-perpetual-swap-funding-fee 、上限: https://www.okx.com/api/v5/public/funding-rate?instId=BTC-USDT-SWAP 、実績: https://www.okx.com/api/v5/public/funding-rate-history?instId=BTC-USDT-SWAP&limit=100
- Hyperliquid funding: https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding 、実績: `https://api.hyperliquid.xyz/info` に `{"type":"fundingHistory","coin":"BTC","startTime":…}`
- Lighter funding: https://docs.lighter.xyz/trading/funding 、上限と金利: https://mainnet.zklighter.elliot.ai/api/v1/orderBookDetails 、実績: https://mainnet.zklighter.elliot.ai/api/v1/fundings?market_id=1&resolution=1h&start_timestamp=…&end_timestamp=…&count_back=1000
- 関連: [[実測結果]] 1 節・11 節、[[手数料の比較]]、[[Binance]]、[[Bybit]]、[[OKX]]、[[Hyperliquid]]、[[Lighter]]

## 検証

2026-12-10 (別の担当が数字・日付・記述を出典と公開 API で照合。指摘のあった点は直した)
