# ETH (イーサ) と WETH

確認日: 2026-12-06 (実測値はすべて 2026-12-06 11:30 UTC ごろに取得)

## ひとことで

- Ethereum というチェーンの手数料 (ガス) を払うための通貨。板は厚く、Binance 現物の売買代金は BTC の約 4 割 (直近 30 日、実測)。
- 値動きは BTC とほぼ同じ向き (直近 1 年の日次の相関は約 0.90) で、振れ幅は BTC より大きい (同じ期間のベータは約 1.16、実測)。
- Hyperliquid の無期限先物 (perp) の funding は BTC と同じく、平常時は「買い持ちが 1 時間に 0.00125% 払う」に張り付く。下げ局面ではマイナスの時間が増える。
- WETH は ETH を ERC-20 の形に包んだもの。DEX (Uniswap V3 など) で出てくる「ETH」は、たいてい WETH。

## 何のための通貨か

ethereum.org の説明は要約ツール経由で読んだ。数字は原文と 1 字ずつ照合できていない。

**ガス (手数料)**

- ETH の第一の用途は、Ethereum の取引手数料 (ガス) の支払い。ガスは ETH でしか払えない。[ethereum.org: What is ether](https://ethereum.org/en/eth/)、[ethereum.org: Gas](https://ethereum.org/en/developers/docs/gas/)
- ガスの値段は gwei で表す。1 gwei は 10 億分の 1 ETH。ふつうの ETH の送金は 21,000 ガス。[ethereum.org: Gas](https://ethereum.org/en/developers/docs/gas/)
- 手数料は「基本料 (base fee)」と「上乗せ (priority fee)」の 2 つ。基本料はプロトコルが決め、払われた分は **burn される (消えて、流通から無くなる)**。上乗せはバリデータの取り分。
- 基本料は混み具合で動く。ブロックの目標の大きさはガス上限の半分で、それより混むと上がり、空くと下がる。1 ブロックで動くのは最大 12.5%。
- ブロックは 12 秒ごと。最終確定 (ファイナリティ) まで約 15 分。[ethereum.org: What is ether](https://ethereum.org/en/eth/)

**ステーキング**

- 2022-09-15 の「The Merge」で、採掘 (プルーフ・オブ・ワーク) からステーキング (プルーフ・オブ・ステーク) に切り替わった。[ethereum.org: The Merge](https://ethereum.org/en/roadmap/merge/)
- 自分でバリデータを動かすには 32 ETH 以上が要る (1 つのバリデータに持てるのは 2,048 ETH まで)。ブロックの提案と承認の仕事に対して報酬が出る。止まっていると小さな罰、二重署名などの不正は大きな没収 (スラッシング)。[ethereum.org: Staking](https://ethereum.org/en/staking/)
- ethereum.org の表示では、利回りは年 2.5%、預けられている量は約 4,419 万 ETH (全体の約 35%)。ページ上の動く表示で、いつの時点の値かは書かれていない (2026-12-06 に見た値)。
- 預けた ETH と報酬は引き出せる (Shanghai/Capella の更新以降。その日付は未確認)。

**発行と burn**

- BTC と違い、発行の上限は無い。新しく出る分と、burn で消える分の差し引きで、総量が増えたり減ったりする。[ethereum.org: What is ether](https://ethereum.org/en/eth/)
- The Merge で採掘者への発行 (1 日に約 13,000 ETH) が無くなり、残ったのはステーキングの報酬だけ (約 1,700 ETH/日、年に約 0.52%)。発行は約 88% 減った。ただしこの数字は「預け入れ 1,400 万 ETH」を前提にした ethereum.org の概算。いまの預け入れはその約 3 倍なので、いまの発行量はこれより多いはず (いまの値は未確認)。[ethereum.org: Merge と発行](https://ethereum.org/en/roadmap/merge/issuance/)
- burn は 2021 年 8 月の London の更新から。同じページの概算では、1 日平均のガス代が約 16 gwei 以上なら、burn が発行を上回って総量が減る (これも預け入れ 1,400 万 ETH が前提)。
- いま総量が増えているか減っているか、いまの総量は未確認。

**WETH (ラップした ETH)**

- ETH は ERC-20 (トークンの共通の規格) より前に生まれたので、その規格に合っていない。そのままでは、ERC-20 を前提にしたアプリ (DEX など) で扱いにくい。[ethereum.org: Wrapped ether](https://ethereum.org/en/wrapped-eth/)
- WETH は、ETH をコントラクトに預けると **同じ量だけ** 発行される ERC-20 のトークン。戻すときは WETH が消えて、同じ量の ETH が返る。値段は ETH と同じと考えてよい。
- **WETH ではガスを払えない。** 包むときも戻すときも、売買するときも、ガス用に素の ETH が別に要る。
- コントラクトはチェーンごとに別。ethereum.org に載っているアドレス: メインネット `0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2`、Arbitrum `0x82af49447d8a07e3bd95bd0d56f35241523fbab1`、Optimism `0x4200000000000000000000000000000000000006`。ほかのチェーンは未確認。「WETH」を名乗る別物もあるので、アドレスで確かめる。
- Uniswap V3 などの DEX のプールは WETH で組まれている。DEX で「ETH を売買する」は、中では WETH の売買。
- WETH の小数の桁数、ETH の最小単位 (wei) は、今回読んだページに記載が無く未確認。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 現物 ETHUSDT | 約 144 万 ETH (約 19.2 億 USDT) | 0.01 USDT | 価格 0.01 / 数量 0.0001 ETH / 最小約定代金 5 USDT |
| Binance 現物 ETHBTC | 約 7.75 万 ETH (約 2,400 BTC) | 0.00001 BTC (約 3bp) | 価格 0.00001 / 数量 0.001 ETH / 最小約定代金 0.0001 BTC |
| Coinbase 現物 ETH-USD | 約 37.7 万 ETH | 0.05 USD (1 回の取得) | 価格 0.01 / 数量 0.00000001 ETH / 成行の最小 1 USD |
| Hyperliquid ETH perp | 約 127 万 ETH (約 16.9 億 USD) | 0.1 USD | 価格 0.1 USD (いまの価格帯で) / 数量 0.0001 ETH / 最大レバレッジ 25 倍 |
| Binance 先物 ETHUSDT perp (参考) | 約 990 万 ETH (約 132 億 USDT) | 未確認 | 未確認 |
| bitFlyer 現物 ETH_JPY (国内の一例) | 約 9,300 ETH | 376 円 (約 17bp、1 回の取得) | 未確認 |

- 取得時の価格は約 1,408 ドル。24h の安値が約 1,243 ドルで、急落の直後の数字。出来高は普段より多い可能性が高い。
- Binance ETHUSDT の直近 30 日の平均は 1 日あたり約 7.3 億 USDT (同じ期間の BTCUSDT は約 18.8 億 USDT で、ETH はその約 4 割)。直近 90 日では平日が平均 7.7 億、土日が 5.1 億 USDT で、週末は約 3 割薄い。
- 現物より先物のほうが売買が多い。Binance では、同じ 24 時間で先物 ETHUSDT の出来高が現物の約 7 倍だった。
- 建玉: Hyperliquid ETH perp は約 77.2 万 ETH、Binance 先物 ETHUSDT は約 269.7 万 ETH。
- Hyperliquid ETH perp の板の上位 20 段の合計は、買い約 932 万ドル、売り約 773 万ドル (1 回の取得での値。常に動く)。
- 国内の現物は海外の主要な場よりかなり薄く、気配の幅も広い。上の表は bitFlyer の 1 回の取得だけで、ほかの国内業者は未確認。
- L2 の Uniswap V3 の WETH プールの出来高と深さは、このページでは未確認 (測っていない)。

## 値動きの癖 (実測)

Binance の ETHUSDT・BTCUSDT・ETHBTC の日足終値 (UTC 0 時区切り、2026-12-05 まで) から計算。ボラティリティは対数収益率の標準偏差を 365 日換算。相関・ベータ・日数は終値どうしの普通の騰落率で計算した。

| 期間 | ETH の実現ボラティリティ (年率) | BTC (同じ期間) | 1 日で 5% 超動いた日数 (ETH / BTC) | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|---|
| 直近 30 日 | 約 69% | 約 71% | 5 日 / 4 日 | 0.84 | 0.83 |
| 直近 90 日 | 約 56% | 約 53% | 8 日 / 7 日 | 0.88 | 0.94 |
| 直近 365 日 | 約 61% | 約 47% | 33 日 / 19 日 | 0.90 | 1.16 |

- **相場の状況。** この 1 年は下げ相場。ETH は 365 日で -56% (BTC は -52%)、直近 90 日で -47% (BTC -46%)、直近 30 日で -41% (BTC -43%)。数字はすべて下げ相場の中での値で、上げ相場では違う可能性がある。
- 直近 365 日の高値は 3,447 USDT (2025-12-10)、安値は 1,243 USDT (2026-12-05)。高値から 6 割超の下げ。
- **1 年で見ると BTC より荒い。** 5% 超動いた日は ETH が 33 日、BTC が 19 日。BTC が 1 日で 3% 超下げた 27 日の平均は BTC -5.3% に対して ETH -5.8%、BTC が 3% 超上げた 21 日の平均は BTC +5.3% に対して ETH +6.9%。
- **ただし直近の急落では BTC と同じか、やや小さい。** 直近 30 日のベータは 0.83。2026-12-04 は BTC -13.9% に対して ETH -12.4%。ベータは期間で 0.8 から 1.2 まで動くので、固定の値として扱わない。
- **ETH だけが大きく動く日がある。** 2026-08-19 は ETH +17.5% (BTC +7.1%)、2026-06-05 は ETH -10.6% (BTC -4.4%)、2026-02-25 は ETH +11.1% (BTC +6.1%)。原因は未確認。
- 大きく動いた日 (終値どうしの騰落率): 2026-02-05 に -15.0%、翌 02-06 に +12.9%。2026-12-04 に -12.4%。BTC と同じ日に動いている。
- **ETH/BTC の推移 (Binance ETHBTC の終値)。** 1 年前 (2025-12-06) は 0.0341。高値は 0.0361 (2025-12-10)、安値は 0.0258 (2026-06-06)、直近 (2026-12-05) は 0.0309。1 年で約 9% 下げたが、6 月の底からは約 2 割戻している。0.026 から 0.036 の間を行き来した 1 年で、一方向ではない。
- 時間帯ごとの動きは未確認 (計算していない)。

### 過去の大きな値動きとその原因

値動きは Binance ETHUSDT の日足 (UTC 0 時区切り、2017-08-17 から 2026-12-05 の 3,398 本) から計算した実測。終値どうしの普通の騰落率。原因は報道などの二次情報で、検索の要約で読んだだけのもの (原文と照合していない)。「その日にそう報じられた」という意味で、因果を確かめたわけではない。

| 日付 (UTC) | ETH | BTC | 報じられた原因 | 出典 |
|---|---|---|---|---|
| 2020-03-12 | -44.6% | -39.5% | 新型コロナによる世界的な売り。DeFi の MakerDAO で担保の ETH の清算が連鎖し、ガス代も高騰した | [Glassnode](https://insights.glassnode.com/what-really-happened-to-makerdao)、[The Block](https://www.theblock.co/news/defi/2020-03-12-crypto-market-drop-triggers-liquidations-across-makerdao-compound-lending-protocols-58541) |
| 2020-03-13 | +24.3% | +16.2% | 前日の急落の戻り | (実測のみ) |
| 2021-05-19 | -27.7% | -14.4% | 中国の業界 3 団体が、金融機関の暗号資産サービスを禁じる声明。日中の安値は前日終値から -44% | [Al Jazeera](https://www.aljazeera.com/economy/2021/5/19/china-bans-finance-firms-from-servicing-crypto-transactions)、[Fortune](https://fortune.com/2021/05/20/chinas-crypto-crackdown-bitcoin-ethereum-dogecoin-price/) |
| 2021-05-24 | +26.3% | +11.9% | 原因は未確認 | (実測のみ) |
| 2022-06-13 | -15.7% | -15.4% | 原因は未確認 | (実測のみ) |
| 2022-09-15 | -10.1% | -2.6% | The Merge が実行された日。下げた理由は未確認 | [ethereum.org](https://ethereum.org/en/roadmap/merge/) (日付のみ) |
| 2022-11-08、11-09 | -14.9%、-17.4% | -9.9%、-14.1% | 取引所 FTX の資金繰りの行き詰まり。11-08 に Binance が買収の意向を表明 (拘束力なし) | [TechCrunch](https://techcrunch.com/2022/11/08/binance-signs-letter-of-intent-to-acquire-ftx/) |
| 2024-05-20 | +19.2% | +7.8% | 米国の現物 ETH の ETF が承認されるとの見方が急に強まった。SEC は 05-23 に取引所の申請 (19b-4) を承認 | [Blockworks](https://blockworks.co/news/sec-approves-ether-etf-proposals)、[Mayer Brown](https://www.mayerbrown.com/en/insights/publications/2024/05/sec-approves-listings-of-spot-ether-etfs-waiting-is-the-hardest-part) |
| 2025-10-10 | -12.3% | -7.3% | 米大統領が中国への追加関税 100% を表明。先物の強制決済が 24 時間で約 191 億ドル (Coinglass の集計、過去最大と報じられた)。日中の安値は前日終値から -21% | [PYMNTS](https://www.pymnts.com/cryptocurrency/2025/tariffs-trigger-record-19-billion-in-crypto-liquidations/)、[CoinShares](https://coinshares.com/fr/insights/knowledge/billions-in-liquidations-what-happened) |
| 2026-02-05、02-06 | -15.0%、+12.9% | -14.0%、+12.2% | 原因は未確認 | (実測のみ) |
| 2026-12-04 | -12.4% | -13.9% | 原因は未確認 | (実測のみ) |

- **大きな下げの日は、ほぼ毎回 BTC より深い。** 上の表の下げた日のうち、ETH のほうが浅かったのは 2026-12-04 だけ。
- **終値より日中の底がずっと深い日がある。** 2021-05-19 は終値 -27.7% に対して安値 -44%、2025-10-10 は終値 -12.3% に対して安値 -21%、2025-02-03 は終値 +0.4% なのに安値は -26%。日足の終値だけ見ると、途中の深さを見落とす。
- **ETH だけの材料で動く日がある。** 2024-05-20 (ETF) や 2022-09-15 (The Merge) は、BTC との差が大きい。
- Binance ETHUSDT での最高値は 4,956.78 USDT (2025-08-24)。
- **ETH/BTC の長い推移 (Binance ETHBTC の終値)。** 最高は 0.1132 (2018-02-01)、最低は 0.0164 (2019-09-06)。年初の値は 2022 年 0.0789、2023 年 0.0722、2024 年 0.0533、2025 年 0.0355、2026 年 0.0338。2025-07-01 には 0.0228 まで下げた。2022 年からの数年は、BTC に対して下げる流れだった。
- 2017 年より前の出来事 (2016 年の The DAO の事件など) は、価格の実測ができず未確認。

## 先物の資金調達率 (funding)

仕組みは場のページにまとめる ([[Hyperliquid]]、[[Binance]])。Hyperliquid は 1 時間ごと、Binance の ETHUSDT は 8 時間ごとの受け払い (Binance の公開 API `fundingInfo` の `fundingIntervalHours` が 8、上限と下限は ±0.3%)。

Hyperliquid ETH perp (実測。`fundingHistory`、2026-09-07 12:00 から 2026-12-06 11:00 UTC の 2,160 時間分):

| 期間 | 平均 (1 時間あたり) | 年率換算 | マイナスだった時間の割合 | 参考: BTC の年率換算 |
|---|---|---|---|---|
| 直近 90 日 | 0.00081% | 約 7.1% | 13% | 約 8.1% |
| 直近 30 日 | 0.00051% | 約 4.4% | 23% | 約 6.6% |
| 直近 7 日 | 0.00104% | 約 9.1% | 4% | 約 8.8% |

- 90 日のうち 57% の時間が、ちょうど 0.00125%/時 (金利分だけ。年率で約 11%)。BTC (63%) と同じ形。
- 90 日の最大は +0.0051%/時、最小は -0.0077%/時。下への振れは BTC (最小 -0.0029%/時) より大きい。
- 直近 30 日は最大でも 0.00125%/時で、上に振れた時間がない。下げ局面でマイナス (売り持ちが払う) の時間が増えた。

Binance 先物 ETHUSDT perp (実測。`/fapi/v1/fundingRate`、2026-09-07 16:00 から 2026-12-06 08:00 UTC の 270 回分):

| 期間 | 平均 (8 時間あたり) | 年率換算 | マイナスだった回の割合 | 参考: BTCUSDT の年率換算 |
|---|---|---|---|---|
| 直近 90 日 | 0.0035% | 約 3.9% | 19% | 約 5.4% |
| 直近 30 日 | 0.0032% | 約 3.5% | 23% | 約 5.1% |
| 直近 7 日 | 0.0056% | 約 6.2% | 10% | 約 5.2% |

- 90 日の最大は +0.0100%/8 時間、最小は -0.0188%/8 時間。0.01% を超えた回は無く、ここが事実上の上の天井になっていた。
- **同じ期間でも場で水準が違う。** 90 日の年率換算は Hyperliquid が約 7.1%、Binance が約 3.9%。どちらの場でも ETH は BTC より低かった。
- 年率換算は単純に回数を掛けただけ (Hyperliquid は 24 × 365、Binance は 3 × 365)。下げ相場の 90 日の値で、将来の率を約束するものではない。

### ステーキング利回りとの関係

- 現物の ETH は預ければステーキングの報酬が付く。先物 (perp) の買い持ちには付かない。逆に、perp の買い持ちは funding を払う。
- 数字を並べると: ステーキングの利回りは年 2.5% (ethereum.org の表示、時点不明)。perp の買い持ちが払った funding は、直近 90 日の年率換算で Hyperliquid 約 7.1%、Binance 約 3.9% (上の実測)。
- つまりこの 90 日は、「現物を持って預ける」と「perp で買い持ちする」の差が、年率で 6% から 10% ほどあった計算になる (2.5% をもらえない分 + funding を払う分)。同じ値動きを取るのに、perp のほうが持ち越しの費用が高かった。
- 裏返すと、「現物を預けて perp を同量売る」形は、funding がプラスの間は両方を受け取る。ただし funding はマイナスにもなる (90 日で Hyperliquid は 13%、Binance は 19% の時間・回がマイナス)。預けた ETH はすぐには引き出せない場合がある (待ち時間の長さは未確認)。現物と perp の値段の差も動く。
- 「ステーキングの利回りがあるぶん、ETH の funding は BTC より低くなる」という見方がある。今回の 90 日では、どちらの場でも ETH の funding は BTC より低かった (実測)。ただし、それがステーキングのせいかどうかは確かめていない (推測の域)。
- 米国の現物 ETH の ETF は、2024-05-23 に承認された時点ではステーキングをしない形だった (二次情報。その後の変更は未確認)。

## bot で扱うときの注意

- **ETH と WETH を混ぜない。** 取引所 (Binance、Coinbase、Hyperliquid、国内) で扱うのは ETH。DEX のプールにあるのは WETH。値段は同じだが、別のトークンで、アドレスはチェーンごとに違う。
- **DEX で動かすなら、ガス用の素の ETH を別に残す。** WETH ではガスを払えない。在庫を全部 WETH にすると動けなくなる。
- **場ごとに建値が違う。** Binance は USDT 建て、Coinbase は USD 建て、国内は円建て、DEX は相手のトークン (USDC など) 建て。場をまたいで比べるときは、USDT と USD の差や為替を混ぜない (Hyperliquid の建値は [[BTC]] と [[Hyperliquid]] を参照)。
- **Hyperliquid の価格の刻みは価格帯で変わる。** ETH は公開 API `meta` の `szDecimals` が 4。[[BTC]] のページにある規則 (有効数字 5 桁まで、小数は 6 - szDecimals 桁まで) を当てはめると、1,000 ドル以上では 0.1 ドル刻み、1,000 ドルを下回ると 0.01 ドル刻みになる。取得時 (約 1,408 ドル) の板は 0.1 ドル刻みだった (実測)。1,000 ドルをまたぐときの動きは実際には確かめていない。
- **最小注文は場ごとに違う。** Binance 現物は数量 0.0001 ETH かつ代金 5 USDT 以上、Coinbase は成行の最小 1 USD、Hyperliquid は数量の刻みが 0.0001 ETH (最小の注文代金は [[Hyperliquid]] を参照)。
- **レバレッジの上限は BTC より低い。** Hyperliquid の最大は ETH 25 倍、BTC 40 倍 (公開 API `meta`、2026-12-06)。維持証拠金の率は [[Hyperliquid]] を参照 (このページでは未確認)。
- **ベータを固定しない。** BTC に対するベータは期間で 0.8 から 1.2 まで動いた。BTC で ETH の値動きを打ち消す (またはその逆の) 計算は、比率が変わる前提で組む。
- **1 日に 10% を超える動きが年に数回ある。** 直近 365 日で 5% 超が 33 日。日中の底は終値よりさらに深いことがある。損切りの幅、注文の大きさ、証拠金の余裕はそれを前提にする。
- **funding は毎時 (Hyperliquid) または 8 時間ごと (Binance) にかかる。** 平常時の Hyperliquid の買い持ちは年率 11% 前後の持ち越し費用。場によって水準が違うので、別の場の funding で代用しない。
- **週末は薄い。** Binance 現物の出来高は、土日が平日より約 3 割少ない (直近 90 日)。
- **日足の区切り。** ここでの日足は UTC 0 時区切り。場や API で区切りが違うと数字がずれる。
- **入出金。** メインネットはブロックが 12 秒ごと、最終確定まで約 15 分。BTC より速いが、取引所ごとの必要な承認数、L2 とメインネットの間の移動にかかる時間は未確認。混むとガス代が跳ねる (2020-03-12 の例)。
- **国内の現物は薄い。** bitFlyer の ETH_JPY は 24h で約 9,300 ETH、気配の幅は約 17bp だった (1 回の取得)。海外の値段をそのまま当てはめない。

## 出典

一次情報 (すべて 2026-12-06 に確認。要約ツール経由で読んだもので、数字は原文と 1 字ずつ照合できていない):

- https://ethereum.org/en/eth/
- https://ethereum.org/en/developers/docs/gas/
- https://ethereum.org/en/staking/
- https://ethereum.org/en/wrapped-eth/
- https://ethereum.org/en/roadmap/merge/
- https://ethereum.org/en/roadmap/merge/issuance/

二次情報 (過去の値動きの原因。2026-12-06 に検索の要約で読んだだけで、原文は開いていない):

- https://insights.glassnode.com/what-really-happened-to-makerdao
- https://www.theblock.co/news/defi/2020-03-12-crypto-market-drop-triggers-liquidations-across-makerdao-compound-lending-protocols-58541
- https://www.aljazeera.com/economy/2021/5/19/china-bans-finance-firms-from-servicing-crypto-transactions
- https://fortune.com/2021/05/20/chinas-crypto-crackdown-bitcoin-ethereum-dogecoin-price/
- https://techcrunch.com/2022/11/08/binance-signs-letter-of-intent-to-acquire-ftx/
- https://blockworks.co/news/sec-approves-ether-etf-proposals
- https://www.mayerbrown.com/en/insights/publications/2024/05/sec-approves-listings-of-spot-ether-etfs-waiting-is-the-hardest-part
- https://www.pymnts.com/cryptocurrency/2025/tariffs-trigger-record-19-billion-in-crypto-liquidations/
- https://coinshares.com/fr/insights/knowledge/billions-in-liquidations-what-happened

実測に使った公開 API (読み取りだけ、認証なし):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (ETHUSDT・BTCUSDT・ETHBTC。直近の計算は日足 399 本、過去の値動きは上場からの全期間)、`/ticker/24hr`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/fundingRate`、`/fapi/v1/fundingInfo`、`/fapi/v1/ticker/24hr`、`/fapi/v1/openInterest` (ETHUSDT、BTCUSDT)
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/ETH-USD`、`/stats`、`/ticker`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`fundingHistory`、`l2Book`)
- bitFlyer: `https://api.bitflyer.com/v1/ticker?product_code=ETH_JPY`

## 検証

未検証
