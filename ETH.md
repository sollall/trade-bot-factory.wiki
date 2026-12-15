# ETH (イーサ) と WETH

確認日: 2026-12-06 (実測値はすべて 2026-12-06 11:30 UTC ごろに取得)。2026-12-15 に追記 (「2026-12-15 追記」と書いた箇所。その実測値は 2026-12-15 02:52〜02:56 UTC ごろ、日本時間 11:52〜11:56 に取得)

## ひとことで

- Ethereum というチェーンの手数料 (ガス) を払うための通貨。板は厚く、Binance 現物の売買代金は BTC の約 4 割 (直近 30 日、実測)。
- 値動きは BTC とほぼ同じ向き (直近 1 年の日次の相関は約 0.90) で、振れ幅は BTC より大きい (同じ期間のベータは約 1.16、実測)。
- Hyperliquid の無期限先物 (perp) の funding は BTC と同じく、平常時は「買い持ちが 1 時間に 0.00125% 払う」に張り付く。下げ局面ではマイナスの時間が増える。
- WETH は ETH を ERC-20 の形に包んだもの。DEX (Uniswap V3 など) で出てくる「ETH」は、たいてい WETH。
- **2026-12-15 追記:** 総量は約 1 億 2,230 万 ETH で、いまは **増えている** (1 年で +0.84%)。発行が 1 日 約 3,000 ETH に対し、burn は直近 30 日で 1 日 約 200 ETH しかない。預けられている (ステーキング) のは約 4,462 万 ETH (36.5%)。抜ける順番待ちは約 226 万 ETH・約 25 日分ある。売買の中心は先物で、Binance の先物は現物の約 15 倍。高値 4,956.78 USDT (2025-08-24) からいまは −72% (実測)。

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
- 預けた ETH と報酬は引き出せる (Shanghai/Capella の更新以降。この更新は 2023-04-12 22:27 UTC、ブロック 17,034,870。[ethereum.org: Ethereum forks](https://ethereum.org/en/ethereum-forks/)、確認日 2026-12-15)。

**発行と burn**

- BTC と違い、発行の上限は無い。新しく出る分と、burn で消える分の差し引きで、総量が増えたり減ったりする。[ethereum.org: What is ether](https://ethereum.org/en/eth/)
- The Merge で採掘者への発行 (1 日に約 13,000 ETH) が無くなり、残ったのはステーキングの報酬だけ (約 1,700 ETH/日、年に約 0.52%)。発行は約 88% 減った。ただしこの数字は「預け入れ 1,400 万 ETH」を前提にした ethereum.org の概算。いまの預け入れはその約 3 倍なので、いまの発行量はこれより多いはず (いまの値は未確認)。 (2026-12-15 追記: 直近 30 日で 1 日 約 3,000 ETH だった)[ethereum.org: Merge と発行](https://ethereum.org/en/roadmap/merge/issuance/)
- burn は 2021 年 8 月の London の更新から。同じページの概算では、1 日平均のガス代が約 16 gwei 以上なら、burn が発行を上回って総量が減る (これも預け入れ 1,400 万 ETH が前提)。
- いま総量が増えているか減っているか、いまの総量は未確認。 (2026-12-15 追記: 増えている。総量は約 1 億 2,230 万 ETH で、1 年で +0.84%。下の「供給とチェーンのいま」)

**WETH (ラップした ETH)**

- ETH は ERC-20 (トークンの共通の規格) より前に生まれたので、その規格に合っていない。そのままでは、ERC-20 を前提にしたアプリ (DEX など) で扱いにくい。[ethereum.org: Wrapped ether](https://ethereum.org/en/wrapped-eth/)
- WETH は、ETH をコントラクトに預けると **同じ量だけ** 発行される ERC-20 のトークン。戻すときは WETH が消えて、同じ量の ETH が返る。値段は ETH と同じと考えてよい。
- **WETH ではガスを払えない。** 包むときも戻すときも、売買するときも、ガス用に素の ETH が別に要る。
- コントラクトはチェーンごとに別。ethereum.org に載っているアドレス: メインネット `0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2`、Arbitrum `0x82af49447d8a07e3bd95bd0d56f35241523fbab1`、Optimism `0x4200000000000000000000000000000000000006`。ほかのチェーンは未確認。「WETH」を名乗る別物もあるので、アドレスで確かめる。
- Uniswap V3 などの DEX のプールは WETH で組まれている。DEX で「ETH を売買する」は、中では WETH の売買。
- WETH の小数の桁数、ETH の最小単位 (wei) は、今回読んだページに記載が無く未確認。

### 供給とチェーンのいま (2026-12-15 追記)

取得は 2026-12-15 02:52〜02:56 UTC (日本時間 11:52〜11:56)。ETH は約 1,386 ドルで、24 時間で約 −6.8% (BTC は約 45,300 ドルで約 −5.2%)。12-03・12-04 の急落から 11 日後で、また下げている日の数字。

**総量と発行・burn** (ultrasound.money の公開 API。二次情報だが、チェーンのデータから計算して公開しているもの)

- **総量は約 1 億 2,230.4 万 ETH。** 1 年前 (2025-12-15) は約 1 億 2,129.0 万で、**1 年で約 101 万 ETH (+0.84%) 増えた**。The Merge の日 (2022-09-15、約 1 億 2,052.1 万) からは +1.48%。12-06 には「増えているか減っているか未確認」と書いたが、**いまは増えている**。CoinGecko の総量 (約 1 億 2,230.6 万) とも合う。
- **発行は年 約 109 万 ETH (1 日 約 3,000 ETH)。** 直近 30 日の値。ethereum.org の概算 (預け入れ 1,400 万 ETH のとき 1 日 約 1,700 ETH) の約 1.8 倍で、12-06 に書いた「いまの発行量はこれより多いはず」のとおりだった。
- **burn は直近 30 日で 5,884 ETH (1 日 約 196 ETH)、直近 7 日で 536 ETH (1 日 約 77 ETH)、直近 24 時間で 44 ETH。** 発行の 15 分の 1 以下。ガス代が安いので burn が小さい。
- burn の累計は、London の更新 (2021-08) から約 465 万 ETH、The Merge からは約 203 万 ETH。The Merge 以降の平均では、発行が年 約 90 万、burn が年 約 48 万 ETH。
- 「ガス代が約 16 gwei 以上なら burn が発行を上回る」という ethereum.org の目安 (12-06 の記述) に対し、いまの基本料は 0.1 gwei 前後で、2 桁低い。

**ガス (手数料)** (Ethereum の公開 RPC `eth_feeHistory`、直近 1,024 ブロック = 約 3.4 時間)

- 基本料の中央値は **約 0.10 gwei** (最小 0.056、最大 0.99 gwei)。上乗せ (priority fee) の中央値は 0.012 gwei。
- ふつうの送金 (21,000 ガス) は約 0.0000024 ETH、**約 0.003 ドル**。ブロックのガス上限は約 6,000 万で、埋まり具合の平均は約 50% (目標どおり)。
- DefiLlama の集計では、Ethereum の手数料は直近 30 日で約 1,612 万ドル (二次情報。数え方は ultrasound.money と違う)。

**ステーキング** (ultrasound.money、ビーコンの公開 API)

- **預けられているのは約 4,462 万 ETH、総量の 36.5%** (ビーコンチェーンの残高の合計)。12-06 に ethereum.org で見た値は約 4,419 万 ETH (時点不明) で、ほぼ同じ水準。
- 利回りの目安 (ultrasound.money の計算): 発行分が年 **2.49%**、上乗せ (tips) が 0.04%、MEV が 0.04%。12-06 に書いた ethereum.org の 2.5% と合う。
- **抜ける順番待ちが長い。** 抜ける途中のバリデータは約 5.78 万、残高で約 226 万 ETH (預け入れの約 5%)。列の最後の出口は約 25 日先 (ビーコンの公開 API で `exit_epoch` を数えた)。いま抜けると決めても、引き出せるのは早くて 3〜4 週間後と見ておく (出口のあとの引き出しの待ちは別にあり、長さは **未確認**)。
- **入る側の順番待ちは約 33.9 万 ETH。** 列に残っているいちばん古い入金は約 9.5 日前のもの。入金から有効になるまで、いまは 1〜2 週間かかる計算 (推測)。
- 抜ける ETH が出たあと売られるかどうかは分からない (**未確認**)。
- **預け入れ先の偏り** (DefiLlama の TVL を取得時の値段で割った概算): Lido が約 967 万 ETH (預け入れ全体の約 22%)、Binance の staked ETH が約 389 万 (約 9%)、ether.fi が約 195 万 (約 4%)。

**チェーンの上のお金** (DefiLlama。二次情報)

- DeFi に預けられている額 (TVL) は Ethereum が約 310 億ドルで 1 位。2 位の Solana (約 39 億) の約 8 倍。
- チェーンの上のステーブルコインは Ethereum が約 1,290 億ドルで 1 位 (2 位は Tron の約 921 億)。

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

### ほかの場を足した表 (2026-12-15 追記)

取得は 2026-12-15 02:52〜02:53 UTC。価格は約 1,386 ドル、24 時間で約 −6.8% の下げの途中。上の表 (12-06) は急落の直後で、出来高が多い日だった。

| 場 | 24h の代金 | 建玉 | 刻み・最小・そのほか |
|---|---|---|---|
| Binance 先物 ETHUSDT | 約 67.5 億 USDT (約 470 万 ETH) | 約 268.9 万 ETH (約 37.3 億ドル) | 価格 0.01 / 数量 0.001 ETH / 最小 20 USDT (12-06 の表で未確認だった分) |
| OKX 先物 ETH-USDT-SWAP | 約 362 万 ETH (約 50.2 億ドル) | 約 9.3 億ドル | 価格 0.01 / 1 枚 = 0.1 ETH、最小 0.01 枚 / 最大 100 倍 |
| Bybit 先物 ETHUSDT | 約 16.0 億 USDT | 約 10.6 億ドル | 価格 0.01 / 数量 0.01 ETH / 最小 5 USDT / 最大 150 倍 |
| Hyperliquid ETH perp | 約 9.4 億ドル | 約 76.5 万 ETH (約 10.6 億ドル) | (上の表)。24h の代金は 235 銘柄中 2 位 |
| Binance 現物 ETHUSDT | 約 4.4 億 USDT (約 30.8 万 ETH) | — | (上の表) |
| Coinbase ETH-USD | 約 16.0 万 ETH (約 2.2 億ドル) | — | 価格 0.01 / 数量 0.00000001 ETH |
| OKX 現物 ETH-USDT | 約 1.5 億 USDT | — | 最良気配の幅 0.01 USDT |
| Bybit 現物 ETHUSDT | 約 1.5 億 USDT | — | 最良気配の幅 0.01 USDT |
| Kraken ETH/USD | 約 3.4 万 ETH (約 4,800 万ドル) | — | 最良気配の幅 0.01 USD |
| GMO コイン (レバレッジ) ETH_JPY | 約 7,726 ETH | — | 最良気配 224,036 / 224,134 円 (約 4.4bp) |
| GMO コイン (現物) ETH | 約 7,340 ETH (約 16.5 億円) | — | 最良気配 224,239 / 224,333 円 (約 4.2bp) |
| bitFlyer ETH_JPY | 約 3,266 ETH | — | 最良気配 224,166 / 224,418 円 (約 11bp) |
| bitbank ETH/JPY | 約 3,091 ETH (約 6.9 億円) | — | 最良気配 224,542 / 224,543 円 (幅 1 円) |

- **先物が現物の約 15 倍。** Binance では先物 約 67.5 億に対し現物 約 4.4 億 USDT (12-06 は約 7 倍。今回は現物の代金が 12-06 の 4 分の 1 以下に減った)。4 つの先物 (Binance・OKX・Bybit・Hyperliquid) の建玉の合計は約 67.7 億ドルで、半分強が Binance。
- **Hyperliquid の建玉は Bybit・OKX と同じくらい。** 24h の代金は Binance 先物の約 7 分の 1。建玉は 12-06 (約 77.2 万 ETH) とほぼ同じ。
- **中値から ±0.1% の中にある指値の合計 (1 回の取得):** Hyperliquid 買い 約 1,064 万 / 売り 約 659 万ドル、Binance 先物 約 530 万 / 約 271 万、OKX 先物 約 329 万 / 約 301 万、Bybit 先物 約 197 万 / 約 182 万、Binance 現物 約 191 万 / 約 148 万、Coinbase 約 54 万 / 約 94 万ドル。**ETH では Hyperliquid の板がいちばん厚かった** (API が返す片側 20 段が中値から約 14bp まで届いていて、±0.1% の中は全部数えられている)。
- 最良気配の幅は、中央集権の取引所 (Binance・OKX・Bybit・Kraken) では 0.01 ドル (約 0.07bp) で、刻みいっぱいまで詰まっている。Hyperliquid は 0.1 ドル刻みなので約 0.7bp。
- **国内は場で様子が違う。** bitbank は幅 1 円 (0.05bp ほど)、GMO コインは約 4bp、bitFlyer は約 11bp (12-06 は約 17bp)。1 日の売買はどこも 3,000〜8,000 ETH で、Binance 現物の 40〜100 分の 1。
- 円建てをドルに直すと、bitbank は約 1,387 ドル (ECB の参考レート 1 ドル = 161.87 円、2026-12-14)。Binance の約 1,386 USDT との差は 0.1% 未満。為替は 1 日 1 回の値なので目安。
- 出典 (公開 API): Binance 先物 `/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/openInterest`・`/depth`・`/exchangeInfo`、Binance 現物 `/api/v3/ticker/24hr`・`/depth`、OKX `/api/v5/market/ticker`・`/market/books`・`/public/open-interest`・`/public/instruments`、Bybit `/v5/market/tickers`・`/orderbook`・`/instruments-info`、Hyperliquid `metaAndAssetCtxs`・`l2Book`、Coinbase `/products/ETH-USD`・`/stats`・`/ticker`・`/book?level=2`、Kraken `/0/public/Ticker`、bitbank `https://public.bitbank.cc/eth_jpy/ticker`、GMO コイン `/public/v1/ticker`、bitFlyer `/v1/ticker`、為替 `https://api.frankfurter.app/latest`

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

### 12-15 の取り直しと時間帯の癖 (2026-12-15 追記)

Binance 現物の日足 (UTC 0 時区切り、2026-12-14 まで)。上の表 (12-05 まで) と同じ計算。

| 期間 | ETH のボラ (年率) | BTC | BTC との相関 | ベータ | 5% 超 / 10% 超動いた日 | 期間の騰落率 (ETH / BTC) |
|---|---|---|---|---|---|---|
| 直近 30 日 | 約 75% | 約 84% | 0.90 | 0.81 | 6 日 / 1 日 | −21.7% / −28.7% |
| 直近 90 日 | 約 60% | 約 59% | 0.90 | 0.92 | 11 日 / 1 日 | −42.3% / −39.5% |
| 直近 365 日 | 約 61% | 約 49% | 0.90 | 1.14 | 35 日 / 6 日 | −54.8% / −48.1% |

- **12-06 からの 9 日は大きな動きが続いた。** 12-06 +7.7%、12-09 +5.7%、12-10 −4.0%、12-14 −5.8% (BTC は +7.8%、+6.6%、−7.0%、−3.9%)。ETH/BTC は 0.030〜0.031 の間で、ほとんど動いていない。
- **直近 30 日のベータは 0.81 で、12-06 (0.83) と同じく 1 を下回る。** 365 日では 1.14。12-06 に書いた「ベータは期間で 0.8 から 1.2 まで動く」はそのまま。
- **高値からの下げ。** 最高値 4,956.78 USDT (2025-08-24) に対し、12-14 の終値 1,384.60 は −72%。
- **年ごとの騰落率** (年の最初の始値から最後の終値): 2018 年 −82%、2019 年 −2%、2020 年 +470%、2021 年 +399%、2022 年 −67%、2023 年 +91%、2024 年 +46%、2025 年 −11%、2026 年は 12-14 まで −53%。
- **下げた日の上位 10** (2017-08-17 からの 3,407 本、終値どうし。かっこ内は前日終値から見た日中の安値): 2020-03-12 −44.6% (−48.0%)、2021-05-19 −27.7% (−44.1%)、2017-09-14 −22.3% (−22.4%)、2018-01-16 −21.3% (−38.6%)、2018-09-05 −19.9% (−20.4%)、2021-01-21 −19.3% (−21.1%)、2017-12-22 −18.7% (−35.5%)、2019-09-24 −17.6% (−25.5%)、2022-11-09 −17.4% (−19.6%)、2017-09-04 −17.0% (−21.6%)。きっかけは上の表と [[BTC]] のページにあるもの (2020-03-12、2021-05-19、2022-11-09、2017-09-14) のほかは確かめていない。
- 上げた日の上位: 2021-05-24 と 2021-01-03 が +26.3%、2020-03-13 が +24.3%、2025-05-08 が +21.9%、2017-12-12 が +21.9%。
- **日中の安値がいちばん深かったのは 2017-08-22** (前日終値から −55.4%、終値は −4.2%)。Binance に上場して 1 週間ほどの、板が薄い時期の値。
- **時間帯の癖 (新しく測った)。** Binance 現物 ETHUSDT の 1 時間足 (直近 90 日、2,160 本) で、1 時間の騰落率の絶対値の平均は **UTC 14 時台と 15 時台が約 0.72%** で、静かな時間 (UTC 4 時台・19 時台、約 0.28〜0.30%) の 2 倍以上。出来高も 14・15 時台がそれぞれ全体の約 7.5% (平均は 4.2%)。米国の株式市場が開く時刻 (日本時間 23 時半ごろ) に重なる。13 時台 (約 0.49%) も高い。理由は確かめていない (米国の経済指標の発表と株の寄り付きが重なる時間、という見方はあるが推測)。
- **週末は約 3 割薄い。** 直近 90 日の Binance 現物は、平日 1 日 約 7.3 億、土日 約 5.1 億 USDT (12-06 と同じ)。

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
- 裏返すと、「現物を預けて perp を同量売る」形は、funding がプラスの間は両方を受け取る。ただし funding はマイナスにもなる (90 日で Hyperliquid は 13%、Binance は 19% の時間・回がマイナス)。預けた ETH はすぐには引き出せない場合がある (待ち時間の長さは未確認)。 (2026-12-15 追記: 取得時の抜ける順番待ちは約 25 日分。上の「供給とチェーンのいま」)現物と perp の値段の差も動く。
- 「ステーキングの利回りがあるぶん、ETH の funding は BTC より低くなる」という見方がある。今回の 90 日では、どちらの場でも ETH の funding は BTC より低かった (実測)。ただし、それがステーキングのせいかどうかは確かめていない (推測の域)。
- 米国の現物 ETH の ETF は、2024-05-23 に承認された時点ではステーキングをしない形だった (二次情報。その後の変更は未確認)。

### 4 つの場の比較 (2026-12-15 追記)

実測 (2026-09-16〜2026-12-15 の 90 日。Hyperliquid は 1 時間ごとで 2,160 回、Binance・Bybit・OKX は 8 時間ごとで 270 回)。年率は「期間の率の合計 ÷ 日数 × 365」。かっこ内はマイナスだった回の割合。

| 場 | 直近 90 日 | 直近 30 日 | 直近 7 日 | 1 回あたりの上下限 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | +6.8% (14%) | +4.5% (24%) | +4.6% (21%) | (下の注) |
| Binance 先物 (8 時間ごと) | +3.7% (21%) | +2.6% (30%) | +0.7% (38%) | ±0.3% |
| Bybit 先物 (8 時間ごと) | +3.0% (25%) | +1.5% (38%) | +0.1% (48%) | ±0.333% |
| OKX 先物 (8 時間ごと) | +2.6% (26%) | +0.3% (44%) | +0.1% (48%) | ±0.75% |

- **Hyperliquid がいちばん高く、OKX がいちばん低い。** 90 日で 4 ポイントほどの差。どの期間でも Hyperliquid が上。買い持ちの持ち越し費用は Hyperliquid が高く、売り持ちの受け取りも Hyperliquid が多い。
- Hyperliquid がちょうど金利分 (0.00125%/時) だった時間は、この 90 日で 54% (12-06 の 57% とほぼ同じ)。
- 直近 7 日は Binance・Bybit・OKX がほぼ 0 で、マイナスの回が 4〜5 割。下げ相場で買いが細っている形。取得時の率は、Hyperliquid が −0.00004%/時、OKX が −0.0069%/8 時間で、どちらもわずかにマイナス。
- 12-06 の表 (90 日で Hyperliquid 7.1%、Binance 3.9%) と比べると、少し下がった。
- **ステーキングとの比較の更新。** 発行分の利回りは年 2.49% (上の「供給とチェーンのいま」)。perp の買い持ちが払った funding は 90 日の年率で 2.6〜6.8%。「現物を持って預ける」と「perp で買い持ちする」の差は、場によって年 5〜9% ほど (12-06 は 6〜10%)。
- 上下限は Binance が `/fapi/v1/fundingInfo`、Bybit が `/v5/market/instruments-info` の `upperFundingRate`、OKX が `/api/v5/public/funding-rate` の `maxFundingRate`。90 日の実績は Binance が −0.0188〜+0.01%、OKX が −0.0192〜+0.01% で、どこも上下限から遠い。
- 場どうしの差が続くか、差を取りに行けるかは [[fundingの比較]]。
- 出典: Hyperliquid `fundingHistory`・`metaAndAssetCtxs`、Binance `/fapi/v1/fundingRate`・`/fundingInfo`、Bybit `/v5/market/funding/history`・`/instruments-info`、OKX `/api/v5/public/funding-rate-history`・`/funding-rate`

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

### 2026-12-15 追記

- **Binance 先物の刻み (12-06 に未確認だった分)。** ETHUSDT は価格 0.01 USDT、数量 0.001 ETH、最小の注文代金 20 USDT (公開 API `/fapi/v1/exchangeInfo`)。現物の最小 (5 USDT) より大きい。
- **時間帯で荒さが倍違う。** UTC 14〜15 時台 (日本時間 23〜25 時) の 1 時間の動きは、静かな時間の 2 倍以上 (直近 90 日)。損切りの幅や注文の間隔を一日中同じにしない。
- **funding の水準は場で違う。** 同じ 90 日で Hyperliquid は年 約 7%、OKX は約 3%。別の場の funding で代用しない。
- **ステーキングを使うなら出口の待ちを見込む。** 抜ける順番待ちは約 25 日分 (取得時)。待ちの長さは抜ける量で変わる。
- **ガス代はいまは安いが固定ではない。** 基本料は 0.1 gwei 前後でも、1 ブロックで最大 12.5% ずつ上がる。3.4 時間の中でも 0.056〜0.99 gwei と 17 倍の幅があった。混む日を前提に余裕を残す。
- **国内の板は場を選ぶ。** bitbank は幅 1 円、GMO コインは約 4bp、bitFlyer は約 11bp (1 回の取得)。売買の量は海外の数十分の 1。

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

### 2026-12-15 の追記の出典

二次情報 (2026-12-15 に確認。チェーンのデータから計算して公開しているもの):

- ultrasound.money の公開 API `https://ultrasound.money/api/v2/fees/` の `supply-over-time`・`burn-sums`・`gauge-rates`・`eth-supply-parts`・`validator-rewards`・`base-fee-per-gas` (総量、burn、発行、ステーキングの残高、利回り)
- DefiLlama `https://api.llama.fi/v2/chains`、`https://stablecoins.llama.fi/stablecoinchains`、`https://api.llama.fi/protocols`、`https://api.llama.fi/summary/fees/ethereum` (TVL、ステーブルコイン、流動性ステーキングの大手、手数料)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (総量の照合)

実測に使った公開 API (読み取りだけ、認証なし、2026-12-15 02:52〜02:56 UTC)。スクリプトは `scripts/coin_refresh_2026_12_15.py` (場・funding・値動き) と `scripts/chain_eth_sol_link.py` (チェーン):

- Ethereum の公開 RPC `https://ethereum-rpc.publicnode.com` (`eth_feeHistory`、`eth_getBlockByNumber`)、ビーコンの公開 API `https://ethereum-beacon-api.publicnode.com` (`/eth/v1/beacon/states/head/pending_deposits`、`/validators?status=active_exiting`、`/pending_partial_withdrawals`)
- Binance: 現物の日足 (2017-08-17 から全部) と 1 時間足 (直近 90 日)、`/api/v3/ticker/24hr`・`/depth`。先物の `/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/openInterest`・`/depth`・`/exchangeInfo`・`/fundingRate`・`/fundingInfo`
- OKX `https://www.okx.com/api/v5/market/ticker`・`/market/books`・`/public/open-interest`・`/public/instruments`・`/public/funding-rate`・`/public/funding-rate-history`
- Bybit `https://api.bybit.com/v5/market/tickers`・`/orderbook`・`/instruments-info`・`/funding/history`
- Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Coinbase `https://api.exchange.coinbase.com/products/ETH-USD`・`/stats`・`/ticker`・`/book?level=2`、Kraken `https://api.kraken.com/0/public/Ticker?pair=ETHUSD`
- 国内: bitbank `https://public.bitbank.cc/eth_jpy/ticker`、GMO コイン `https://api.coin.z.com/public/v1/ticker`、bitFlyer `https://api.bitflyer.com/v1/ticker?product_code=ETH_JPY`。為替 `https://api.frankfurter.app/latest`

## 検証

2026-12-15: 別の目で確認。書いた担当のスクリプトとは別に `scripts/coin_verify_2026_12_15.py` と Binance 日足の再計算 (2026-12-15 10:39 UTC ごろ取得、日足は 2026-12-14 まで) で確かめた。
- 合っていた: 最高値 4,956.78 USDT (2025-08-24) と 12-14 終値 1,384.60 (−72%)、365 日のボラ 61%・相関 0.90・ベータ 1.14・騰落率 −54.8%、Binance 現物 30 日の代金が BTC の約 4 割 (0.38)、年ごとの騰落率 (2018〜2026)、下げた日・上げた日の上位 (日中の安値も含む)、過去の値動きの表の ETH の騰落率 (2020-03-12 〜 2026-12-04)、ETH/BTC の最高 0.1132 (2018-02-01)・最低 0.0164 (2019-09-06)・年初の値・2025-07-01 の 0.0228、Hyperliquid funding 90 日 年率 +6.8%・マイナス 14%・金利分ちょうど 54%、Binance 90 日 +3.7%、Hyperliquid の最大レバレッジ 25 倍 (`meta`)、総量 約 1 億 2,230 万 ETH (CoinGecko)、ステーキングの残高 約 4,462 万 ETH (ultrasound.money `eth-supply-parts` の `beaconBalancesSum`)、The Merge 2022-09-15・London 2021-08-05 (ethereum.org の forks のページ)、WETH の 3 つのアドレス。
- 直した: 「Shanghai/Capella の日付は未確認」→ 2023-04-12 (ethereum.org: https://ethereum.org/en/ethereum-forks/)。
- 確かめていない (未確認のまま): 板の厚さ・出来高・建玉 (1 回の取得の値で取り直しても同じにならない)、burn と発行の量、出口の順番待ち、過去の値動きの「報じられた原因」の原文、DefiLlama の TVL・ステーブルコインの額。
