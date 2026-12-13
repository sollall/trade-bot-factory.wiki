# USDe (Ethena。sUSDe も含む)

確認日: 2026-12-14 (実測値は 2026-12-13 15:36〜16:00 UTC ごろに取得。日本時間では 2026-12-14 00:36〜01:00)

## ひとことで

- Ethena が出す、1 USDe = 1 米ドルを目指すトークン。流通は約 47 億ドルで、USDT・USDC に次ぐ 3 番手 ([[ステーブルコインの比較]])。預けると sUSDe になり、利回りがつく (いまは年 5% 前後)。
- 銀行のドルではなく、**持っている資産の値動きを先物の売りなどで消して** 1 ドルの価値を保つ作り。ただし **いまの裏付けは、先物を使う部分が 5% 弱しかない。** 約 6 割が貸し出し (Aave・Morpho・機関向け)、約 3 割がステーブルコイン (Ethena の公開 API、2026-12-13)。
- 1:1 で発行・償還できるのは、本人確認を通って登録されたアドレスだけ。米国の人は登録できない。ほかの人は取引所か DEX で売り買いする。
- **取引所の板の上だけで、一瞬深く下げることがある。** 2025-10-10 に Binance で 0.65 (同じ時間帯の Bybit は 0.92)、2026-09-22 に Binance で 0.92。1 分足の終値が初めて 1% 内に戻るまで、前者は 77 分 (0.99 を割る足はそのあとも約 30 分出た)、後者は 4 分。直近 90 日の Binance の 1 時間足の終値は、USDT に対して -0.10〜+0.17% (実測)。
- USDe 自体の先物は Bybit に小さいものがあるだけ。funding が関係するのは裏付けの側で、マイナスの時期には先物の部分を減らしてステーブルコインや貸し出しに移す。

仕組みの元になる話と ENA (ガバナンス用の通貨) は [[ENA]]、ほかのステーブルコインとの比較は [[ステーブルコインの比較]]、sUSDe を「預けたもの」として見た比較は [[ラップトークンの比較]] にある。ここでは重ねず、USDe そのものの話をまとめる。

## 何のための通貨か

- **発行体:** 規約の相手は Ethena BVI Limited (規約の表記。英領バージン諸島)。EU 向けの発行体だった Ethena GmbH は、独 BaFin の命令で 2025 年に撤退した ([[ステーブルコインの比較]] の「ヘッジ型」)。[USDe の規約](https://docs.ethena.fi/resources/usde-terms-and-conditions)
- **1 ドルを保つ仕組み:** 値動きのある資産 (暗号資産の現物、トークン化した株や金) は、同じ大きさの先物の売りと組にして値動きを消す。もともと値段がドルで安定している資産 (ステーブルコイン、短期の国債などのトークン) はそのまま持つ。[How USDe Works](https://docs.ethena.fi/overview/how-usde-works)
- 公式文書は「これまでは暗号資産の現物 + 先物の売りに寄っていたが、いまは裏付けを複数の種類に分けている」と書く。種類は、暗号資産以外の現物 + 先物 (金など)、DeFi の貸し出し、機関向けの貸し出し、国債などのトークン (RWA)、ステーブルコイン。[Backing Assets: Overview](https://docs.ethena.fi/backing-assets/overview)

### 発行と償還ができる人

- **登録されたアドレスだけ。** 本人確認 (KYC/AML) を通り、Ethena が登録 (ホワイトリスト) したアドレスだけが、発行と償還をできる。**米国の利用者は登録できない。** [FAQ](https://docs.ethena.fi/resources/faq)、[USDe の規約](https://docs.ethena.fi/resources/usde-terms-and-conditions)
- **1 回の取引で終わる。** 利用者が値段に署名し、資産の受け渡しと USDe の発行が同じ取引で起きる。Ethena は注文を断ることはできるが、中身は変えられない。[Minting USDe](https://docs.ethena.fi/technical-design/minting-usde)
- **手数料:** Ethena は発行・償還で利益を取らない。先物を建てる費用とガス代は値段に含まれる (How USDe Works)。規約は「費用の実費を取ることがあり、予告なく変えられる」と書く。[Mint User Agreement](https://docs.ethena.fi/resources/usde-mint-user-agreement) 最小額は公式文書に見つからなかった (未確認)。
- **歯止め:** オラクル (Pyth・Redstone) の値から 5% を超えて外れた値段では約定しない。1 ブロックあたりの発行・償還の上限がある。USDe と USDT/USDC の値段の差が決めた幅を超えると、発行・償還が通らない設定もある。[Key Trust Assumptions](https://docs.ethena.fi/technical-design/key-trust-assumptions)、[Mint and Redeem Contract V2](https://docs.ethena.fi/technical-design/minting-usde/mint-and-redeem-contract-v2) 全体の上限は 1 ブロックあたり発行 5,000 万 USDe・償還 2,000 万 USDe (発行と償還のコントラクト `0xe349…62D3` の `globalConfig()`、2026-12-13 に実測。USDe の `minter()` がこのコントラクトを指しているのも確かめた)。償還 2,000 万は LlamaRisk の資料を引いた CryptoSlate の記事とも合う。これは上限で、その額がすぐ出せるという意味ではない (同じ記事)。`stablesDeltaLimit()` は 0 だった (公式文書は「既定は 0」と書く。0 のときにこの歯止めがどう働くかは確かめていない。未確認)。
- **ずれを戻す役:** USDe が外の市場で 1 ドルより安ければ、登録された人が市場で買って Ethena で償還する。高ければ逆。[Peg Arbitrage Mechanism](https://docs.ethena.fi/protocol-overview/peg-arbitrage-mechanism) つまり、ずれが戻る速さは「登録された人がその場で動けるか」で決まる (推測)。
- 登録されていない人が受け取るのは、取引所か DEX の値段。1 ドルは保証されない。

### 裏付けの内訳 (Ethena の公開 API、2026-12-13 取得)

| 種類 (公式の分類) | 金額 | 割合 | 中身 (API の表記) |
|---|---|---|---|
| DeFi の貸し出し | 約 21.4 億ドル | 44.8% | Aave、Morpho |
| ステーブルコイン | 約 13.5 億ドル | 28.2% | USDT、USDC、USDtb、PYUSD |
| 機関向けの貸し出し | 約 7.6 億ドル | 15.9% | BTC (担保の種類と見られる。推測) |
| 国債などのトークン (RWA) | 約 3.1 億ドル | 6.5% | JAAA、STAC |
| 暗号資産の現物 + 先物の売り | 約 1.3 億ドル | 2.7% | BTC、ETH、SOL、XRP、BNB |
| 株・金の現物 + 先物の売り | 約 0.9 億ドル | 2.0% | CRCL、GOOGL、INTC、MSTR、MU、SNDK、SPCX、GOLD |

- **「現物 + 先物の売り」は合わせて 4.7%。** 仕組みの説明でいちばん有名な部分が、いまはいちばん小さい。残りの 95% は、貸し出し・ステーブルコイン・国債などのトークン。
- **割合は大きく動く。** 同じ API の履歴 (2026-04-18 から) で、暗号資産の現物 + 先物の割合は、04-18 に 11.0%、07-01 に 0.9%、09-01 に 14.5%、10-01 に 19.0%、11-01 に 14.6%、12-01 に 8.8%、12-13 に 2.7%。ステーブルコインは 04-18 の 63.2% から 12-13 の 28.2% に減り、貸し出し (DeFi + 機関) は 21.4% から 60.7% に増えた。
- **置き場:** 取引所に証拠金として割り当てている分は約 6.3% (Binance 4.6%、OKX 0.9%、Bybit 0.5% など)。残りは取引所の外。資産は Copper・Ceffu などの保管の仕組みに置き、取引所には渡さずに証拠金として使う、と公式は書く。[Backing Asset Custody](https://docs.ethena.fi/backing-custody-and-security/backing-asset-custody)
- **裏付けと発行の比:** `collateralization/status` (2026-12-13 14:58 UTC) は、裏付け 約 47.39 億ドル、準備の積み立て (Reserve Fund) 約 0.62 億ドル、発行 約 47.52 億ドル。積み立てを足すと発行の 1.010 倍、足さないと 0.997 倍。同じ日の別の API (`positions/current/collateral`、09:58 UTC) は裏付けを約 47.79 億ドルとしていて、時点で 0.4 億ドルほど動く。
- **準備の積み立て (Reserve Fund):** 約 6,211 万ドル (発行の 1.3%)。月末の値は 2025-09 から 6,190 万〜6,210 万ドルでほぼ動いていない。収益から積み立てに回す割合は、いまは 0% (公式文書)。[Reserve Fund](https://docs.ethena.fi/protocol-overview/reserve-fund)
- **開示:** 週 1 回の証明が API (`/api/por`) に並ぶ。2025-04-11 から 90 件。最新は 2026-12-11 で、LlamaRisk・Harris & Trotter・Chainlink が「値動きを消せている」「裏付けが発行を上回る」を確認した、という記録。証明の中身 (どこまで見たか) は読んでいない (未確認)。保管会社の証明は [[ステーブルコインの比較]]。
- 貸し出しに置いた分をすぐ引き出せるかは、相手の仕組みの手元の量しだい (Aave・Morpho は借りられていない分しか引き出せない)。機関向けの貸し出しの回収の条件は公開されていない (CryptoSlate、2026-10-13。二次情報)。Aave で引き出せなくなった実例は [[AAVE]] の 2026-04 の節。

### sUSDe

- USDe を預けると sUSDe になる。報酬が入るたびに、1 sUSDe で引き出せる USDe が増える。報酬は 8 時間かけてならして入る。[Staking USDe: User Security Measures](https://docs.ethena.fi/technical-design/staking-usde/user-security-measures)
- **報酬は 0 より下がらない設計。** 収益がマイナスの時期は積み立てが負担し、その間 sUSDe には報酬が入らない (How USDe Works)。
- いまの比率は 1 sUSDe = 1.2633 USDe。預けられているのは約 8.46 億 USDe で、発行の約 18% (コントラクトの `convertToAssets()`・`totalAssets()`、実測)。
- 預かりは直近 1 週間で約 14% 減った: 2026-12-06 の約 9.81 億ドル → 12-10 の約 9.40 億 → 12-13 の約 8.45 億ドル (DefiLlama の日次。二次情報)。12-03〜04 の急落のあとに当たる (関係は推測)。
- 引き出しの待ち時間は、いまは 0 (`cooldownDuration()` = 0、実測)。運営が変えられる。経緯は [[ラップトークンの比較]]。
- EU・EEA に住む人には sUSDe を提供しない、と利用規約にある。[Terms of Service](https://docs.ethena.fi/resources/terms-of-service)

**sUSDe の利回り (年率、実測)**

| 測り方 | 直近 7 日 | 直近 30 日 | 直近 90 日 | 直近 約 1 年 |
|---|---|---|---|---|
| コントラクトの比率の増え方 (増えた割合 ÷ 日数 × 365) | 5.2% | 5.0% | 4.9% | 4.3% |
| Ethena の公開 API (2026-12-09 更新の値) | 4.75% (直近) | 4.59% | 4.88% | — |

- Ethena の API は、始まってからの平均を 10.06% としている。DefiLlama の月ごとの平均では、2024-03 に約 38%、2024-12 に約 20%、2025-09 に約 7%、2026-03 に約 3.5%、2026-12 に約 5.3%。**2025 年の春からは 3〜8% の範囲。**
- DefiLlama の日次 1,032 点 (2024-02-16〜) で、利回りが 0 以下の日は無く、2% 未満の日が 2 日 (2024-05 と 2025-10)。

### 凍結や止める権限

- **発行・償還を止める役 (GATEKEEPER):** 発行と償還を止める、個別のアドレスから発行・償還の役を外す、ができる。再開はできない。Ethena の中と、外の関係者 (マーケットメイカーや取引所) に配ってある。[Key Trust Assumptions](https://docs.ethena.fi/technical-design/key-trust-assumptions)
- **管理者 (7 人の署名が要るマルチシグ):** 1 ブロックの上限、受け付ける資産、保管先のアドレスを変えられる。ほかの役がやれることは全部できる。大事な変更には 7 日の待ち時間がある (同じ文書)。
- **USDe 本体:** 公式文書の役の一覧では、USDe のコントラクトでできるのは「発行できるアドレスを決める」だけで、個別の残高を凍結する役は載っていない。一方、規約は「違法な行為に関わると見たアドレスを Ethena が『ブロック』でき、償還の権利を失うことがある」と書く。これは発行・償還の登録の側の話と読める (推測)。
- **sUSDe:** 管理者は、制限をかけたアドレスの sUSDe をほかのアドレスへ移せる (同じ文書)。コントラクトの関数は [[ラップトークンの比較]]。
- 止まると、登録された人も償還できない。そのあいだ USDe を手放す道は取引所と DEX だけになる。

### チェーン

- 流通の内訳 (DefiLlama、2026-12-13 取得): Ethereum 約 27.5 億、Ink 約 5.6 億、Robinhood Chain 約 2.7 億、Solana 約 2.7 億、Plasma 約 2.2 億、Base 約 1.7 億、Avalanche 約 1.5 億ドル。
- 流通の合計は、DefiLlama で約 47.2 億ドル、Ethena の API とコントラクトの `totalSupply()` で約 47.5 億。**最大は 2025-10-04 の約 148.2 億ドル。** 月末の値は 2025-09 に 144.6 億 → 2025-10 に 95.6 億 → 2025-12 に 63.0 億 → 2026-03 に 58.8 億 → 2026-04 に 38.1 億 → 2026-11 に 49.2 億ドル (DefiLlama)。[[ENA]] の 46.7 億 (2026-12-12) とは取得日の差。

## 流動性と主な取引の場 (実測)

| 場 | ペア | 24h / 平均の出来高 | 刻み・最小 |
|---|---|---|---|
| Bybit 現物 | USDEUSDT | 24h 約 1,370 万 USDT | 未取得 |
| Binance 現物 | USDEUSDT | 24h 約 548 万 USDT、直近 90 日の平均 1 日 約 230 万 USDT | 価格 0.0001 / 数量 1 USDe / 最小 5 USDT |
| Bybit 現物 | USDEUSDC | 24h 約 75 万 USDC | 未取得 |
| Binance 現物 | USDEUSDC | 24h 約 21 万 USDC、直近 90 日の平均 1 日 約 60 万 USDC | 価格 0.0001 / 数量 1 USDe / 最小 5 USDC |
| Bybit 先物 | USDEUSDT (perp) | 24h 約 0.9 万 USDT、建玉 約 72 万 USDe | 価格 0.0001 / 数量 1 / 最小 5 USDT / 最大レバレッジ 50 倍 |
| Kraken | USDE/USD | 24h 約 1,600 ドル | — |
| Hyperliquid 現物 | USDE/USDC | 24h 約 630 ドル | — |

- 取得時の値: Binance USDEUSDT 1.0006、USDEUSDC 1.0000、Bybit USDEUSDT 1.0005。USDT より少し高く、USDC とほぼ同じ。USDT 自体が USDC より少し安い ([[USDT]]) ので、この並びになる。
- **流通 47 億ドルに対して、板は薄い。** Binance USDEUSDT は 1 日 数百万ドル。USDCUSDT (1 日 約 20 億ドル) の 1,000 分の 1 ほど。取得は日曜 (UTC)。
- **Binance USDEUSDT の板 (1 回の取得):** 最良気配から 0.1% の中に、買い約 38 万〜51 万 USDT、売り約 48 万 USDT。0.5% まで広げてもほぼ同じで、0.99〜0.995 に約 370 万 USDT の買いが置いてあった。つまり **数十万ドルの売りで 0.5% 動きうる。**
- **Curve のプールは小さくなっている (Curve の公開 API、Ethereum)。** USDe/USDC は合計 約 47 万ドル、USDe/USDT は約 55 万ドル、USDe/crvUSD は約 30 万ドル。大きいのは FRAX/USDe (約 2,606 万ドル、うち USDe 約 671 万) と DOLA/sUSDe (約 2,748 万ドル、うち sUSDe 約 346 万枚)。Uniswap やほかのチェーンの DEX は測っていない (未確認)。
- OKX と Coinbase Exchange の公開 API には USDE の組が無かった (公式文書は OKX でも売り買いできると書いている。地域や名前の違いかは未確認)。
- 国内では、調べた 5 社 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade) の公開 API に USDE の円建ての組が無かった (2026-12-13 取得)。
- 出典 (公開 API): Binance `GET /api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/depth`・`/klines` (`https://data-api.binance.vision`)、Bybit `GET /v5/market/tickers`・`/instruments-info`・`/kline` (`https://api.bybit.com`)、Kraken `GET /0/public/Ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`spotMetaAndAssetCtxs`)、Curve `GET https://api.curve.finance/v1/getPools/ethereum/factory-stable-ng`

## 値動きの癖

- ドルに連動するように作られているので、BTC との連動やボラティリティは該当しない。見るのは「1 ドル (USDT・USDC) からどれだけずれるか」と「それがどの場で起きるか」。

### 平常時 (実測)

Binance の 1 時間足 2,160 本 (2026-09-14 15:00〜2026-12-13 14:00 UTC)。ずれ = 値段 ÷ 1 − 1 (建ての通貨に対して)。

| ペア | 終値の平均 | 終値の範囲 | 期間の安値 | 安値が 0.995 未満の足 |
|---|---|---|---|---|
| USDEUSDT | +0.044% | -0.100〜+0.170% | 0.9202 (2026-09-22 05 時台) | 5 本 |
| USDEUSDC | -0.035% | -0.290〜+0.040% | 0.9201 (同じ) | 4 本 |
| (参考) USDCUSDT | +0.080% | -0.012〜+0.225% | 0.9998 | 0 本 |

- **1 時間足の終値で 0.5% を超えてずれた足は無い。** ずれるときは 1 時間の中で落ちて戻っている。
- 直近 30 日に限ると、USDEUSDT の終値は -0.010〜+0.170%、安値の最小は 0.9925。
- DefiLlama の日次価格で見たずれ (平均 -0.05%、最小 -0.21%、2026-12-12) は [[ステーブルコインの比較]]。場と測り方が違うだけで、食い違いではない。

### 過去の大きなずれ (Binance の足、実測)

Binance USDEUSDT の日足 (2025-09-09 の上場から 2026-12-12 までの 460 本) で、安値が 0.99 を割った日は 6 日。日足の終値が 0.3% を超えてずれた日は無い。「戻り」は、最安値のあとで 1 分足の終値が初めて 1% 内に入った時刻。

| 日 (UTC) | Binance USDEUSDT の安値 (1 分足) | 戻り | ほかの場 |
|---|---|---|---|
| 2025-09-21 | 0.9886 (14:48) | 1 分で 1% 内 | Bybit 現物は 0.9985 より下がらず |
| **2025-10-10** | **0.6500 (21:54)**。USDEUSDC は 0.6268 (21:46) | 1% を超えたのは 21:20。終値が初めて 5% 内に戻ったのは 22:04、1% 内は 22:37。そのあとも行き来し、安値が 0.95 を割る足は 22:14 まで、0.99 を割る足は 23:04 まで出た | Bybit 現物 USDEUSDT は 0.9207 (21:28)。0.99 を割ったのは 21:21〜21:47 (初めて終値が 1% 内に戻ったのは 21:35)。Bybit の USDEUSDC は 0.9691 (21:40)。DEX はずれ 0.3% 以下 (創業者の発言。報道) |
| 2026-07-11 | 0.9562 (09:53) | 1 分で 1% 内 | Bybit 現物は 1.0002 より下がらず |
| 2026-08-19 | 0.9508 (03:20) | 1 分で 1% 内 (0.99 を割る足は 03:24 まで 3 本) | Bybit 現物は 1.0000 より下がらず |
| 2026-09-22 | 0.9202 (05:04) | 05:06 に 1% 内 (1% を超えた 05:02 から 4 分)。07:14 にもう一度 0.984 | Bybit 現物は 0.9994 より下がらず |
| 2026-10-30 | 0.9800 (01:24) | 1 分で 1% 内 | Bybit 現物は 0.9989 より下がらず |

- **2025-10-10 の Binance のずれ。** 相場全体の急落の最中に、Binance の板の上で USDe が 0.65 まで下げた。1% を超えてから、終値が初めて 1% 内に戻るまで 77 分 (21:20〜22:37)。ただしそこで落ち着いたわけではなく、終値が 0.99 未満の 1 分足は 22:53 まで (86 本)、安値が 0.99 未満の足は 23:04 まで (95 本) 出た。始まりから数えると約 1 時間 45 分。安値が 0.95 を割った 1 分足は 53 本 (最後は 22:14)。この 8 時間 (20:00〜04:00 UTC) の Binance USDEUSDT の代金は約 20.5 億 USDT で、いまの 1 日 (数百万) の数百倍。
  - 同じ時間帯の Bybit も動いたが浅い。USDEUSDT は 0.92 までで、0.99 を割ったのは 21:21〜21:47 の約 27 分 (25 本。0.95 を割った 1 分足は 5 本)。Bybit の値は Binance が最安値をつけた 21:54 には 0.99 より上に戻っていた。Curve や Uniswap のずれは 0.3% 以下だった、と Ethena の創業者は述べた (Cointelegraph。チェーン上の値段は自分では測っていない。[[通貨の違い]] の 2)。
  - Ethena の創業者は「発行と償還は動き続け、24 時間で 20 億ドルの償還を処理した」「原因は Binance の中の値段の決め方で、裏付けの問題ではない」と述べた (Cointelegraph。二次情報。償還の額はチェーン上で確かめていない)。
  - Binance は、USDe などを担保にしていて清算された人に約 2.83 億ドルを補償した。対象は 21:36〜22:16 UTC (The Block)。上の 1 分足では、終値が 0.90 を割って深く下げ始めたのが 21:36、0.95 を最後に割ったのが 22:14 で、この時間帯と合う。Binance 側の経緯は [[Binance]]、担保の値の決め方は [[オラクルの比較]]、同じ日の WBETH・BNSOL は [[ラップトークンの比較]]。
  - そのあと USDe の流通は、10-04 の約 148 億ドルから 10 月末に約 96 億ドル、12 月末に約 63 億ドルへ減った (DefiLlama)。
- **2026 年の 4 回は、どれも Binance だけで、1〜4 分で終値が 1% 内に戻った** (08-19 は 4 分後まで、09-22 は約 2 時間後にもう一度、0.99 を割る足が出た)。2026-07-11 と 08-19 は既存のページに載っていない日で、理由は未確認。
- **USDC 建ての組 (Binance USDEUSDC) だけが下げた日もある。** 日足の安値が 0.99 を割ったのは 6 日で、うち 2026-05-21 (0.9501) と 2026-09-04 (0.9503) は USDT 建てでは 0.99 を割っていない。USDC 建ては代金が USDT 建ての 4 分の 1 ほどで、板がさらに薄い。10-30 は Binance の不正出金の件 ([[Binance]]) の翌日に当たる (関係は推測)。
- **2026-12-03〜04 の急落 (BTC が 2 日で約 -23%) では、Binance USDEUSDT の 1 分足の安値は 1.0000 だった。** 相場が荒れれば必ずずれる、というわけではない。
- こうした一瞬の下げに指値を置いて拾う話は [[実測結果]] の 31。

## 先物の資金調達率 (funding)

- **USDe 自体の先物はほぼ無い。** Binance 先物・Hyperliquid・OKX には USDE の perp が無い (2026-12-13、公開 API。Binance 先物の USDEXUSDT は名前が似た別の銘柄)。**Bybit にだけ USDEUSDT の perp がある** (2024-08-07 から)。建玉は約 72 万 USDe、24h は約 0.9 万 USDT と小さい。funding は 8 時間ごと、上下限 ±0.8%。直近 90 日 (270 回) の平均は年率 約 -1.1%、直近 30 日は約 -6.7% で、マイナスの回が 59%。取得時の値段は 0.9988 (指数は 0.9996)。
- **funding が効くのは裏付けの側。** Ethena は「現物 + 先物の売り」の売り持ちで funding を受け取る。funding がプラス (買い持ちが払う) なら収益、マイナスなら費用になる。収益の元は [[ENA]] の「何のための通貨か」。

裏付けの側の funding (Binance 先物、8 時間ごと、2026-09-14 16:00〜2026-12-13 08:00 UTC の 270 回、実測):

| 銘柄 | 直近 90 日 (年率) | 直近 30 日 | 直近 7 日 | マイナスの回 (90 日) |
|---|---|---|---|---|
| BTCUSDT | 約 4.9% | 約 3.4% | 約 0.1% | 14% |
| ETHUSDT | 約 3.6% | 約 2.6% | 約 0.1% | 21% |
| SOLUSDT | 約 3.6% | 約 0.9% | 約 2.4% | 26% |

### funding がマイナスの時期に何が起きるか

- **公式の説明は 3 段。** (1) 先物の売りを減らし、裏付けをステーブルコインに移す (米国債なみの利回りを取る)。(2) それでも全体の収益がマイナスなら、準備の積み立てが負担する。(3) sUSDe の報酬は 0 になるが、マイナスにはしない。[Funding Risk](https://docs.ethena.fi/protocol-overview/risks/funding-risk)、[Liquid Stablecoins](https://docs.ethena.fi/backing-assets/liquid-stablecoins)、[Reserve Fund](https://docs.ethena.fi/protocol-overview/reserve-fund)
- **実際に (1) が起きている。** 直近 7 日の BTC・ETH の funding は年率 0.1% まで細り、マイナスの回が約半分。暗号資産の現物 + 先物の割合は、2026-12-01 の 8.8% から 12-13 の 2.7% に減った。2026-07〜08 にも 1% 前後まで減っていた (上の「裏付けの内訳」)。
- **いまの sUSDe の利回り (年 5% 前後) は、funding より高い。** 先物の部分が 5% 弱しか無いので、利回りの大半は貸し出しとステーブルコインと国債などのトークンから出ている、と読める (推測。種類ごとの収益の内訳は確かめていない)。
- **(2) は、公開の数字では起きていない。** 積み立ての残高は 2025-09 から約 6,200 万ドルのまま減っていない。sUSDe の利回りが 0 以下になった日も無い (DefiLlama)。
- **積み立ては小さい。** 発行の 1.3%。仮に裏付けの全部が先物の売りで、funding が年率 -10% なら、約 47 日で使い切る大きさ (単純計算)。いまは先物の部分が小さいので、この計算の場面からは遠い。
- **利回りが細ると、流通が減る。** sUSDe の月の平均は 2024-12 の約 20% から 2025-04 に約 5% へ下がった。流通は 2025-10 の約 148 億ドルを頂点に、2026-04 には約 38 億ドルまで減った。減った理由は funding だけではない (2025-10-10 のずれ、2026-04 の Aave の件のあとにも減っている。因果は確かめていない。推測)。
- **流通が減るとき = 償還が続くとき。** 先物と現物を同時にたたむので、Ethena の売り持ちが大きい場では、funding と現物・先物の値段の差に影響しうる (推測)。相場全体の funding の水準は [[fundingの比較]]。
- **形が変わったぶん、心配の中身も変わった。** 先物の funding よりも、貸し出し先 (Aave・Morpho・機関) から引き出せるか、ステーブルコイン (USDT・USDC・USDtb・PYUSD) 自体がずれないか、の比重が大きい (裏付けの内訳からの読み。推測)。

## bot で扱うときの注意

- **「USDe = 1 ドル」と決め打ちしない。** Binance の USDT 建ての板の上で、一瞬 2〜35% 下げた日が 5 日ある (2025-10-10 に 35%、2026-09-22 に 8%、07-11 と 08-19 に 4〜5%、10-30 に 2%)。その場の値をそのまま担保の評価や損切りの基準に使うと巻き込まれる。複数の場の値を比べる。
- **ずれは Binance で深く、Bybit や DEX で浅い。** 2026 年の 4 回は Bybit ではほぼ動いていない。場ごとに別の値段がつく通貨だと考える。
- **板が薄い。** Binance USDEUSDT は 0.5% の中に片側 約 40 万〜50 万ドル。まとまった額を USDe に換える・戻すと、それだけで値段が動く。1:1 の償還は登録された人しか使えない。
- **刻み。** Binance も Bybit も 0.0001 (1bp)。USDCUSDT (0.00001) より 1 桁粗い。
- **証拠金・担保に使うときは、その場の値の決め方を見る。** 2025-10-10 は、担保の値を自分の板で決めていた Binance で清算が連鎖した。各社のその後の変更は [[オラクルの比較]]。
- **sUSDe は USDe と同じ値段ではない。** いまは 1.2633 USDe で、毎日少しずつ増える。比べるのは「市場の値段 ÷ コントラクトの比率」([[ラップトークンの比較]])。引き出しの待ちは、いまは 0 だが運営が変えられる。
- **止まる・変わる権限がある。** 発行と償還は止められる。上限・受け付ける資産・待ち時間は運営が変えられる。裏付けの中身は月単位で大きく入れ替わる (上の表)。「仕組みの説明」ではなく、公開 API のいまの数字を読む。
- **Bybit の perp は使いにくい。** 建玉 約 72 万ドル、1 日 約 1 万ドル。値段は現物より約 0.1% 安く、funding はマイナス寄り。
- **使える国。**
  - 米国: 発行・償還の登録ができない。アプリも使えない (利用規約の禁止地域に米国が入っている)。
  - EU・EEA: sUSDe は提供されない (利用規約)。Ethena GmbH は BaFin の命令で撤退、Binance の USDe の組は EEA では出ない ([[ステーブルコインの比較]])。口座の国で銘柄一覧が変わる。
  - 制裁の対象地域 (キューバ・イラン・シリア・北朝鮮・クリミアなど) は持つこと自体が規約で禁止。利用規約の禁止地域にはロシア・ベラルーシ・ベネズエラ・ミャンマーなども入っている。
  - 日本: 利用規約の禁止地域には入っていない。国内の 5 社の公開 API に USDE の組は無い。日本の法律での扱い (電子決済手段に当たるかなど) は調べていない (未確認)。
- **ENA の値動きとつながる。** USDe のずれや流通の増減は ENA の材料になる ([[ENA]])。USDe を置き場にしながら ENA を持つと、偏りが重なる。

## 出典

一次情報 (すべて 2026-12-14 に確認。Ethena の公式文書は各ページの `.md` 版を読んだ):

- https://docs.ethena.fi/overview/how-usde-works (仕組み、sUSDe、発行の例)
- https://docs.ethena.fi/backing-assets/overview 、 https://docs.ethena.fi/backing-assets/liquid-stablecoins 、 https://docs.ethena.fi/backing-assets/real-world-assets-rwa 、 https://docs.ethena.fi/backing-assets/non-crypto-basis-trade (裏付けの種類)
- https://docs.ethena.fi/protocol-overview/risks/funding-risk (funding がマイナスのときの扱い)
- https://docs.ethena.fi/protocol-overview/reserve-fund (準備の積み立て。繰り入れは 0%)
- https://docs.ethena.fi/protocol-overview/peg-arbitrage-mechanism (ずれを戻す取引)
- https://docs.ethena.fi/technical-design/key-trust-assumptions (止める役、管理者、±5%、sUSDe の残高を移す権限)
- https://docs.ethena.fi/technical-design/minting-usde 、 https://docs.ethena.fi/technical-design/minting-usde/mint-and-redeem-contract-v2 (発行の流れ、1 ブロックの上限、ステーブルコインとの差の歯止め)
- https://docs.ethena.fi/technical-design/staking-usde/user-security-measures (sUSDe の待ち時間、報酬を 8 時間でならす)
- https://docs.ethena.fi/backing-custody-and-security/backing-asset-custody (保管)
- https://docs.ethena.fi/resources/faq (発行・償還できる人、米国)
- https://docs.ethena.fi/resources/usde-terms-and-conditions (発行体、制裁の対象地域、ブロック、米国の利用者)
- https://docs.ethena.fi/resources/usde-mint-user-agreement (登録、費用)
- https://docs.ethena.fi/resources/terms-of-service (禁止地域の一覧、EU・EEA と sUSDe)
- Ethena の公開 API (`https://app.ethena.fi`): `/api/collateral-breakdown`、`/api/collateral-breakdown/historical`、`/api/positions/current/collateral`、`/api/collateralization/status`、`/api/solvency/reserve-fund`、`/api/solvency/token-supply?symbol=USDe`、`/api/yields/protocol-and-staking-yield`、`/api/por`
- USDe のコントラクト `0x4c9EDD5852cd905f086C759E8383e09bff1E68B3` (`totalSupply()`・`minter()`)、発行と償還のコントラクト `0xe3490297a08d6fC8Da46Edb7B6142E4F461b62D3` (`globalConfig()`・`stablesDeltaLimit()`。検証で `https://ethereum-rpc.publicnode.com` から読んだ)、sUSDe のコントラクト `0x9D39A5DE30e57443BfF2A8307A4256c8797A3497` (`convertToAssets()`・`totalAssets()`・`totalSupply()`・`cooldownDuration()`。過去のブロックでも読んだ)。公開の Ethereum のゲートウェイ `https://gateway.tenderly.co/public/mainnet`

二次情報 (2026-12-14 に確認):

- https://cointelegraph.com/news/usde-depeg-oracle-issues-ethena-founder (2025-10-12。創業者の説明、償還 約 20 億ドル、ほかの場のずれは 0.3% 以下。検証で本文を確認)
- https://theblock.co/post/374295/binance-pays-283-million-in-compensation-following-fridays-depegs-covering-user-losses (2025-10-12。Binance の補償 約 2.83 億ドル、対象は 21:36〜22:16 UTC。検証で本文を確認)
- https://cryptoslate.com/ethenas-usde-has-51-2-of-backing-in-lending-making-redemption-liquidity-the-key-test/ (2026-10-13。LlamaRisk の 10-12 の内訳、償還の上限、貸し出しの回収。本文を確認)
- DefiLlama `https://stablecoins.llama.fi/stablecoin/146`・`/stablecoins` (流通とチェーン別)、`https://yields.llama.fi/chart/66985a81-9c51-46ca-9977-42b4fe7bc6df` (sUSDe の利回りの履歴)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages9.py`。`python3 -I scripts/pages9.py USDE`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (USDEUSDT・USDEUSDC・USDCUSDT の 1 時間足 90 日、USDEUSDT の日足、出来事の日の 1 分足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/depth`
- Binance 先物: `https://fapi.binance.com/fapi/v1/exchangeInfo` (USDE の perp の有無)、`/fundingRate` (BTCUSDT・ETHUSDT・SOLUSDT)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/kline` (現物の 1 分足)、`/instruments-info`、`/funding/history`
- OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/USDE-USD`、Kraken `https://api.kraken.com/0/public/Ticker`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`spotMetaAndAssetCtxs`)
- Curve: `https://api.curve.finance/v1/getPools/ethereum/factory-stable-ng`
- 国内: bitFlyer `/v1/markets`、bitbank `/v1/spot/pairs`、GMO コイン `/public/v1/symbols`、Coincheck `/api/exchange_status`、BitTrade `/v1/common/symbols`

## 検証

2026-12-14 (別の担当が数字・日付・記述を出典・コントラクト・公開 API で照合。約 210 件)

- 計算: `scripts/pages9.py` を読み、ずれ (値段 ÷ 1 − 1)・funding の年率 (合計 ÷ 日数 × 365)・sUSDe の利回り (比率の増えた割合 ÷ 日数 × 365 の単純な年率) が決まりどおりなのを確かめた。`python3 -I scripts/pages9.py USDE` の出力と本文を突き合わせ、書きかけは無かった。別に書いた `scripts/verify_pages8_9.py` で、Binance の 1 時間足 90 日 (USDEUSDT・USDEUSDC・USDCUSDT)、日足、出来事の日の 1 分足 (Binance と Bybit)、Bybit の USDe の perp と Binance の BTC・ETH・SOL の funding を取り直し、表の値は合った。
- コントラクト: 別のゲートウェイで読み直し、比率 1.2633、預かり 約 8.45 億 USDe、`cooldownDuration()` = 0、sUSDe の利回り (7 日 5.2%・30 日 5.0%・90 日 4.9%・約 1 年 4.3%) が一致。
- 記述: Ethena の公式文書 16 ページの `.md` 版を取り直し、発行と償還ができる人 (登録・本人確認・米国は不可)、1 回の取引で終わること、±5% の歯止め、止める役と 7 人の署名・7 日の待ち、USDe 本体の役が発行先の指定だけであること、sUSDe の残高を移す権限、報酬を 8 時間でならすこと、積み立てへの繰り入れ 0%、保管 (Copper・Ceffu)、制裁の対象地域、ブロック、禁止地域の一覧 (米国・ロシア・ベラルーシ・ベネズエラ・ミャンマーを含み、日本は入っていない)、EU・EEA に sUSDe を出さないこと、を照合して一致。Ethena の公開 API (内訳・履歴・置き場・裏付けと発行の比・積み立て・証明 90 件・利回り)、DefiLlama (流通・チェーン別・月末・利回りの履歴)、Curve のプール、CryptoSlate・Cointelegraph・The Block の本文も一致。
- 直したもの:
  - 2025-10-10 の続いた時間。「1% を超えていたのは約 77 分」は、終値が初めて 1% 内に戻るまでの時間だった。0.99 を割る足はそのあとも 23:04 まで出ていたので、書き分けた。Bybit の「約 15 分」も同じ (0.99 を割ったのは 21:21〜21:47)。2026-08-19 と 09-22 にも、戻ったあとの再度の下げを足した。
  - 「Curve や Uniswap は 0.3% 未満だった」は実測ではなく創業者の発言 (報道) なので、そう書いた。
  - 日足の本数 461 → 460 (取得時に確定していない当日の足を数えていた)。
  - 発行体の名前を規約の表記 (Ethena BVI Limited) に。
  - 埋めた未確認: 2025-09-21 の Bybit (0.9985)、1 ブロックの発行・償還の上限 (コントラクトの値)、Cointelegraph と The Block の本文。
  - 足したもの: USDC 建ての組だけが下げた 2 日、Binance の補償の対象の時間帯、sUSDe の預かりが 1 週間で約 14% 減ったこと。
- 既存ページとの照合: [[ENA]]・[[ステーブルコインの比較]]・[[ラップトークンの比較]]・[[オラクルの比較]]・[[実測結果]] の 31・[[通貨の違い]] の 2 と、最安値 (0.65・21:54)、戻りの時刻 (22:37)、2026-09-22 (0.9202・4 分)、補償の額と時間帯、待ち時間 0、凍結の権限、EU の扱いは食い違わない。流通や比率の差は取得日の違い。
- 残った未確認: 発行・償還の最小額、`stablesDeltaLimit` が 0 のときの働き、証明 (`/api/por`) の中身、機関向けの貸し出しの中身と回収の条件、種類ごとの収益の内訳、10-10 の償還 20 億ドル (チェーン上では確かめていない)、DEX の値段 (自分では測っていない)、2026-07-11・08-19・05-21・09-04 の下げの理由、OKX に組が無い理由、Bybit 現物の刻み、日本の法律での扱い。裏付けの内訳と相場の値は書いた人の取得時刻の値で、約 5 時間半後の取り直しでは、ステーブルコインが 13.5 億 → 12.6 億ドル (28.2% → 26.8%)、裏付け ÷ 発行 (積み立てを除く) が 0.997 → 0.996 に動いていた。時点の違いで説明できる範囲。
