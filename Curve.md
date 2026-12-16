# Curve

確認日: 2026-12-16 (数字はこの日に公式文書・公開 API・公開 RPC で確かめたもの。実測は 2026-12-16 03:12〜03:17 UTC。確かめられなかったものは「未確認」と書いてある)

## ひとことで

- オンチェーンの現物 DEX。板ではなく **AMM**。値段の近いもの同士 (ドル連動どうし、ETH と stETH など) の交換に強い **StableSwap** と、値段の動くもの同士の **CryptoSwap** (2 銘柄・3 銘柄の tricrypto) の 2 本立て。ほかに、借りる側の担保を少しずつ売り買いする **LLAMMA** を使った crvUSD と貸し借り (LlamaLend) がある。
- **預かり額はほぼ全部 Ethereum。** Curve の API で合計 約 9.18 億ドルのうち Ethereum が 約 8.82 億 (96%)。2 位の Base でも 約 800 万ドル。DefiLlama の Curve DEX は 約 8.58 億ドルで、2022-01 の最大 (約 243 億) の 4% ほど。
- **手数料はプールごとに違う。** ドル連動どうしは 0.01〜0.02% が多い。新しいプール (StableSwap-NG) は片寄ると手数料が上がる。CryptoSwap は片寄りに応じて mid_fee〜out_fee の間で動き、今回見た tricrypto の 1 つは 0.65% になっていた。手数料のうち運営 (admin) の取り分はふつう 50%、3pool だけ 100% (2025-02 のパラメータ投票 90 から)。集めた分は週 1 回の競売で crvUSD に換えて veCRV の保有者に配る。
- **大きな事故は 2023-07-30 の Vyper の不具合** (コンパイラの再入防止が効かず、4 つのプールから 約 6,170 万ドル)。ほかに Curve の仕組みをまねた・使ったよその仕組みの事故が多い (Saddle・Nerve・Conic・UwU Lend など)。2026-11 には手数料を換える旧 burner が 約 3.8 万ドル抜かれた。
- bot で読むなら、**プールの中の値段 (`get_dy`) は「その量を入れたらいくら返るか」で、市場の値段そのものではない。** 内部の基準値 (`price_scale`)・平均値 (`price_oracle`) は遅れて動く。片寄ったプールは見積もりが片側だけ悪い。
- funding は無い (現物の交換だけ)。清算は crvUSD と LlamaLend の側にあり、ふつうの「一点で清算」ではなく少しずつ売る形 (ソフト清算)。
- CRV の通貨としての話・veCRV・配った額は [[CRV]]。Convex 型の呼び出し報酬は [[実測結果]] の 13、競売式 burner で安く買えるかは [[実測結果]] の 15 にあり、このページでは繰り返さない。

## 仕組み

全部オンチェーン。板も注文も無い。プールに流動性の提供者 (LP) が資金を置き、取る側はそのプールと交換する。プールは誰でも工場 (Factory) から作れる。公式文書は AMM を次のように分ける ([Curve AMM](https://docs.curve.finance/developer/amm/curve-amm-overview))。

| 種類 | 向いているもの | 中身 |
|---|---|---|
| StableSwap (旧型。3pool・stETH など) | 1:1 に近い組 | 「足し算で一定」と「掛け算で一定」の間の式。釣り合っている間はほぼ 1:1 で替わり、片寄るほど掛け算側に寄って値段が動く。寄り方は増幅係数 `A` で決まる (大きいほど 1:1 に張り付く) |
| StableSwap-NG | 同上。いまの標準 | 最大 8 銘柄。利息で値が増えるトークン (wstETH・sDAI のような率の参照つき、ERC-4626)、残高が勝手に増えるトークン (stETH) も扱える。価格と D の平均値 (オラクル) を内蔵。**片寄ると手数料が上がる** (下の「手数料」) |
| CryptoSwap / Twocrypto-NG | 値段の動く 2 銘柄 | 内部に基準値 `price_scale` を持ち、その周りに流動性を集める。基準値は、平均値 `price_oracle` に向かって、LP が損をしない範囲でだけ少しずつ動く (自分の利益の分で動かす)。運営の取り分は 50% に固定 |
| Tricrypto-NG | 値段の動く 3 銘柄 (USDT・WBTC・WETH など) | 同じ CryptoSwap の 3 銘柄版 |
| FXSwap | 値段が外で決まる 2 銘柄 (為替、BTC/USD など) | 新しい型。StableSwap の式を動く基準値の周りに置き、外から入れる「refuel (燃料)」で基準値の付け替えの費用を払う。公式文書は Ethereum のプールを載せている (数と預かり額は未確認) ([FXSwap](https://docs.curve.finance/developer/amm/fxswap/overview)) |

- **基底プールとメタプール:** 3pool (DAI/USDC/USDT) のような基底プールの LP トークンを片側に入れたプールがメタプール。1 回の交換で中の 3 銘柄にも替えられる。預かり額を合計するときは二重に数えないよう注意 (Curve の API には `usdTotalExcludingBasePool` がある)。
- **StableSwap-NG の平均値の不具合:** 2023-12-12 09:39 UTC より前に作られた一部の NG プールは、銘柄の桁数がそろっていない (USDe 18 桁と USDC 6 桁など) か、率の参照つきの銘柄 (外の換算率を使うもの) が入っていると、`price_oracle` が急に飛ぶことがある。交換や入出金には影響しない、と公式は書く ([Stableswap-NG Oracles](https://docs.curve.finance/developer/amm/stableswap-ng/pools/oracles))。
- 交換の窓口として、プールを最大 5 銘柄までつなぐ `CurveRouter-NG` がある。

### crvUSD と LLAMMA (ソフト清算)

- crvUSD は、暗号資産を担保に入れて借りると発行されるドル連動のトークン。**発行できるのは Ethereum だけ** ([Supported Chains](https://docs.curve.finance/user/cross-chain/supported-chains))。値を保つ PegKeeper や、ほかのステーブルコインとの比較は [[ステーブルコインの比較]]、発行量の数え方の違いは [[CRV]] の「crvUSD との関係」。
- **LLAMMA:** 市場ごとに 1 つ、担保と借りたトークンの 2 つが入った AMM がある。借りる人の担保は、決まった値段の帯 (band) に 4〜50 本に分けて置かれる。担保の値段が帯に入ると、**帯の中で担保が少しずつ crvUSD に替わる (ソフト清算)**。戻れば逆に担保に戻る (de-liquidation)。替えるのは外の裁定取引をする人で、LLAMMA は外より少し有利な値段を出して呼び込む ([LLAMMA Explainer](https://docs.curve.finance/developer/crvusd/llamma-explainer))。
- **ソフト清算はただではない。** 公式は「替えるたびに損が出て、戻っても損は戻らない。健全度が 0 を割れば普通の清算 (hard liquidation) になる」と書く ([LlamaLend v2](https://docs.curve.finance/developer/llamalend-v2/overview))。
- LLAMMA の値段 (`get_p`) は帯の残高と外のオラクル値段 (`p_oracle`) の両方で決まり、市場の値段とは一致しない。

### LlamaLend (貸し借り)

- crvUSD の仕組みを使った貸し借り。担保 1 種類・借りるもの 1 種類の **市場ごとに切り離された** 形。誰でも市場を作れる。BTC・ETH で最大 91%、値動きの小さいトークンで最大 98% まで借りられる、と公式は書く ([Llamalend](https://docs.curve.finance/user/llamalend/overview))。
- **v1 は crvUSD がどちらか片側に必要で、新しい v1 市場はもう作らない。** v2 はどの ERC-20 の組でもよく、2026-07-22 時点で Ethereum と Optimism にある (公式文書)。v2 は市場ごとに運営の取り分と受取人を設定できる ([LlamaLend v2](https://docs.curve.finance/developer/llamalend-v2/overview))。
- 不良債権が出ると、その市場の貸し手だけが負担し、全額は引き出せなくなることがある (公式 [Bad Debt](https://docs.curve.finance/user/llamalend/bad-debt))。
- DefiLlama の値 (2026-12-16 取得): LlamaLend v1 の預かり 約 8,260 万ドル (貸し出し中 約 3,080 万)、v2 約 2,330 万ドル (同 約 1,790 万)、crvUSD の発行市場 約 2,630 万ドル。

## 手数料

払うのは取る側だけ。maker / taker の区別は無い (LP が手数料をもらう側)。数字は 1e10 = 100% の整数で入っている。

| 種類 | 手数料の決まり方 |
|---|---|
| StableSwap (旧型) | プールごとの固定値 `fee()` |
| StableSwap-NG | `fee()` が基本。**片寄ると上がる**: 交換する 2 銘柄の残高を xp_i・xp_j として、手数料 = `offpeg_fee_multiplier × fee ÷ ((offpeg_fee_multiplier − 1) × 4·xp_i·xp_j / (xp_i + xp_j)² + 1)`。釣り合っていれば `fee` のまま、片寄りきると `fee × offpeg_fee_multiplier` に近づく ([Stableswap-NG](https://docs.curve.finance/developer/amm/stableswap-ng/overview)) |
| CryptoSwap (2・3 銘柄) | 残高が基準値に対して釣り合っていれば `mid_fee`、片寄るほど `out_fee` に近づく (`fee_gamma` で寄り方が決まる)。いまの値は `fee()` |

主なプールの実値 (Ethereum、`eth_call` で読んだ。2026-12-16 03:16 UTC):

| プール | 型 | fee (いま) | 片寄ったときの上限の目安 | 運営の取り分 |
|---|---|---|---|---|
| 3pool (DAI/USDC/USDT) | 旧 StableSwap | 0.015% | (固定) | **100%** |
| ETH/stETH | 旧 StableSwap | 0.01% | (固定) | 50% |
| pyUSD/crvUSD | NG | 0.01% | ×5 | 50% |
| RLUSD/USDC | NG | 0.02% | ×5 | 50% |
| DOLA/sUSDe | NG | 0.01% | ×20 | 50% |
| FRAX/USDe | NG | 0.01% | ×5 | 50% |
| crvUSD/USDC | crvUSD 用の旧工場 | 0.01% | (固定) | 50% |
| TricryptoUSDT (USDT/WBTC/WETH) | Tricrypto-NG | **0.651%** | mid 0.0021% 〜 out 0.693% | 50% (`admin_fee()` は無く、定数 `ADMIN_FEE()` が 5e9) |
| tricrypto2 (USDT/WBTC/WETH、旧) | 旧 CryptoSwap | 0.044% | mid 0.03% 〜 out 0.3% | 50% |
| Yield Basis 向けの crvUSD/BTC・ETH のプール | Twocrypto 系 | 1〜2% | — | 0% |

- **TricryptoUSDT はこの時点で大きく片寄っていて、手数料が上限近く (0.65%) だった。** 同じ組の旧 tricrypto2 は 0.044%。同じ銘柄でもプールごとに手数料が 10 倍以上違うことがある。
- Yield Basis 向けのプールは別の仕組み (Yield Basis という別の事業) のためのもので、手数料が 1〜2% と高い。中身はこのページでは調べていない (未確認)。
- 3pool の運営の取り分 100% はコントラクトの値 (`admin_fee()` と `future_admin_fee()` がどちらも 1e10)。**いつから:** チェーン上の記録で、2025-02-17 13:19 UTC に Curve の **パラメータ投票 (Aragon の voting-parameter `0xBCfF…0399`) の 90 番** が実行され、3pool に `commit_new_fee(fee 0.01%, admin_fee 100%)` が出た (tx `0x2ebd3ab0…391f`)。3 日後の 2025-02-20 13:38 UTC に `apply_new_fee` で効いた (tx `0xa90fcd49…6f91`)。それより前は 50% (適用の直前のブロックで `admin_fee()` を読んで確認)。fee はその後も変わり、いまの 0.015% は 2025-06-29 から。投票の提案文 (理由) はフォーラムが読めず未確認。LP の手数料収入は 0 になる (Curve の API の 3pool の日次の利回りも 0)。

### 運営の取り分の行き先

([Fee overview](https://docs.curve.finance/developer/fees/overview)。アドレスと設定値は `eth_call` で確認)

1. 各プールの運営の取り分 (と crvUSD 市場の利息) が、チェーンごとの **FeeCollector** に集まる。Ethereum は `0xa2Bcd1a4Efbd04B63cd03f5aFf2561106ebCCE00`。新しい仕組みの無いチェーンは、古い方法で換えてから Ethereum に送る。
2. 週 1 回、FeeCollector が **burner** に渡し、burner が crvUSD に換える。いまの burner は **値下がり式の競売 (DutchAuctionBurner、`0xc014A92C76709D6c7f7c7841823b7164D6D2AbD4`)** (FeeCollector の `burner()` の値)。換える先 (`target()`) は crvUSD。競売の時間割・始値と下限・買い手の実測は [[実測結果]] の 15。
3. crvUSD は Hooker を通って **FeeDistributor** (Ethereum だけ) に行き、veCRV の保有者に配られる。配った額は [[CRV]] の「手数料の配り方」。
4. 間に **FeeAllocator** を挟める作りで、最大 50% までをほかの受取人に回せる (公式文書)。いま有効か、何 % 回しているかは未確認。
5. **crvUSD の利息** は FeeSplitter (`0x2dFd89449faff8a532790667baB21cF733C064f2`) が分ける。読んだ値は 2 つの受取人に **50% ずつ**: scrvUSD の RewardsHandler (`0xe8d1…6f56`) と FeeCollector。[[CRV]] の「最大 50% が scrvUSD に」と合う。

- 週の時間割 (公式): 0〜4 日目は何もしない、4〜5 日目に集める (`collect`)、5〜6 日目に換える、6〜7 日目に送る (`forward`)。`collect` と `forward` は誰でも呼べ、呼んだ人に時間とともに増える報酬が出る。報酬の大きさの実測は [[プロトコル固有の取りこぼし]] と [[実測結果]] の 15。
- **2026-11-10 まで** の burner は CoW Protocol の注文で換える CowSwapBurner だった (2024-06 から)。下の「既知の障害・事故」。

## どのチェーンにあるか

- **DEX は多くのチェーンにあり、いまは誰でも新しいチェーンに置ける** (Curve Lite)。発行 (crvUSD のミント) は Ethereum だけ、LlamaLend は Ethereum と一部の L2。投票はすべて Ethereum で、結果が各チェーンに送られる ([Supported Chains](https://docs.curve.finance/user/cross-chain/supported-chains))。
- 公式のアドレス一覧 (`deployments.json`) には 29 のチェーンがある。DefiLlama は 32 のチェーンを数える。DefiLlama には Stellar 上の「Curve Stellar」(預かり 約 150 万ドル) も別に載っているが、公式との関係は未確認。

**チェーンごとの預かり額 (実測、2026-12-16 03:12 UTC)**

| チェーン | Curve の API (基底プールの二重計上を除く) | プールの数 | DefiLlama |
|---|---|---|---|
| Ethereum | 約 8.82 億ドル | 2,532 | 約 8.19 億ドル |
| Base | 約 809 万 | 1,185 | 約 299 万 |
| Fraxtal | 約 678 万 | 249 | 約 673 万 |
| Arbitrum | 約 660 万 | 689 | 約 405 万 |
| Fantom | 約 351 万 | 328 | 約 92 万 |
| Polygon | 約 327 万 | 1,659 | 約 416 万 |
| Avalanche | 約 270 万 | 180 | 約 188 万 |
| Gnosis | 約 152 万 | 169 | 約 152 万 |
| Optimism | 約 90 万 | 237 | 約 89 万 |
| 合計 | 約 9.18 億 | 8,096 | 約 8.58 億 (別に CRV のロック 約 1.03 億) |

- DefiLlama には Etherlink (約 679 万)・Monad (約 462 万)・Plasma (約 278 万) もあるが、Curve の API の `getPools/all` には出てこなかった。チェーンの数え方が両者で違う (理由は未確認)。
- **Ethereum 以外はどこも小さい。** プールの数は多いが、ほとんどが空に近い。
- 預かり額の推移 (DefiLlama の Curve DEX、日次): 2022-01-05 に最大 約 243 億 → 2023-01 約 36 億 → 2024-01 約 16.5 億 → 2025-01 約 22.3 億 → 2026-01 約 20.6 億 → 2026-06 約 16.1 億 → 2026-12-01 約 9.9 億 → いま 約 8.6 億。暗号資産の値下がり (ETH 約 1,400 ドル、BTC 約 4.48 万ドル) の分も入っている。
- 出来高: Curve の API の Ethereum の 1 日分 (`getVolumes`) は 約 9,470 万ドル (ドル連動どうし 6,890 万、値動きのある組 2,580 万)。DefiLlama の全チェーンの 24 時間 約 9,300 万、30 日 約 42.8 億ドル。手数料は DefiLlama で 24 時間 約 16.7 万、30 日 約 567 万ドル。

## 主なプール (実測)

Ethereum の預かり額の上位から選んだもの (Curve の API、2026-12-16 03:12 UTC。上位 15 のうち Yield Basis tBTC 約 2,180 万・apyUSD/apxUSD 約 1,440 万・YB cbBTC 約 1,320 万は省き、比べるために下位の 3 つを足した):

| プール | 型 | 預かり額 | 中身 |
|---|---|---|---|
| 3pool (DAI/USDC/USDT) `0xbEbc…1C7` | 旧 StableSwap | 約 1.60 億ドル | **USDT 1.14 億**・USDC 2,323 万・DAI 2,290 万 |
| Yield Basis cbBTC | Twocrypto 系 | 約 5,500 万 | crvUSD 1,331 万・cbBTC 932 |
| ETH/stETH `0xDC24…022` | 旧 StableSwap | 約 5,180 万 | **stETH 2.75 万**・ETH 9,587 |
| pyUSD/crvUSD | NG | 約 4,440 万 | **crvUSD 3,804 万**・PYUSD 649 万 |
| Yield Basis WBTC | Twocrypto 系 | 約 3,490 万 | crvUSD 919 万・WBTC 574 |
| RLUSD/USDC | NG | 約 3,220 万 | USDC 1,801 万・RLUSD 1,423 万 |
| OETH/WETH | NG | 約 2,840 万 | OETH 1.27 万・WETH 7,645 |
| DOLA/sUSDe | NG | 約 2,750 万 | DOLA 2,342 万・sUSDe 333 万 |
| FRAX/USDe | NG | 約 2,600 万 | FRAX 1,970 万・USDe 649 万 |
| Yield Basis WETH | Twocrypto 系 | 約 2,570 万 | crvUSD 1,295 万・WETH 9,196 |
| USDtb/USDC | NG | 約 2,010 万 | USDC 1,082 万・USDtb 925 万 |
| USDG/USDC | NG | 約 2,010 万 | USDC 1,191 万・USDG 814 万 |
| TricryptoUSDT | Tricrypto-NG | 約 848 万 | USDT 285 万・WBTC 63・WETH 2,025 |
| crvUSD/USDC | crvUSD 用 | 約 809 万 | crvUSD 689 万・USDC 123 万 |
| tricrypto2 (USD-BTC-ETH) | 旧 CryptoSwap | 約 715 万 | USDT 239 万・WBTC 53・WETH 1,698 |

- **多くのプールが片寄っている。** 3pool は USDT が 7 割、stETH は stETH が 7 割強、pyUSD/crvUSD は crvUSD が 9 割弱。片寄りは「市場でその銘柄が少し安い」ことの表れで、プールの見積もりはだいたい市場に合っていた (下の表)。
- 1 日の交換の件数 (直近 7,200 ブロック ≒ 24 時間の `TokenExchange`): 3pool 108、stETH 280、pyUSD/crvUSD 168、TricryptoUSDT 1,142。各プールの直近 15 件は、すべてプールを直接呼ばず、ルーターやアグリゲーターを通していた。
- USDe の入ったプールの細かい話は [[USDe]]。

### 見積もり (`get_dy`) と市場の比較

`get_dy` は「この量を入れたらいくら返るか」を答える読み取り関数。プールの手数料と滑りは入っている。ガス代は入っていない。1 回だけの観測 (2026-12-16 03:13〜03:17 UTC)。

| プール | 入れるもの | 量 | 返る量 (1 枚あたり) | 同じ時刻の市場 |
|---|---|---|---|---|
| 3pool | USDT → USDC | 1 万 / 100 万 / 1,000 万 | 0.99870 / 0.99865 / 0.99780 | Binance USDCUSDT 1.00128〜1.00129 (USDT 1 枚 ≒ 0.99872 USDC) |
| 3pool | USDC → USDT | 1 万 / 100 万 / 1,000 万 | 1.00100 / 1.00095 / 1.00063 | 同上 |
| ETH/stETH | stETH → ETH | 1 / 100 / 1,000 | 0.99815 / 0.99813 / 0.99791 | DefiLlama の価格比 0.9971 |
| ETH/stETH | ETH → stETH | 1 / 100 / 1,000 | 1.00165 / 1.00163 / 1.00146 | 同上 |
| TricryptoUSDT | WETH → USDT | 1 / 10 | 1,383.9 / 1,382.6 | ETH 約 1,399.5〜1,400.0 ドル (DefiLlama) |
| tricrypto2 | WETH → USDT | 1 / 10 | 1,400.2 / 1,397.9 | 同上 |

- 3pool の USDT → USDC の 1 万の見積もり (0.99870) は Binance の値 (0.99872) とほぼ同じ。**片寄りは市場の値段を映しているだけで、差は残っていなかった。** 1,000 万でも滑りは約 0.1%。
- **TricryptoUSDT は 1 WETH を売ると約 1.1% 安く返る** (手数料 0.65% と、基準値の遅れ)。このときプールの基準値 `price_scale` は 1,388.96、平均値 `price_oracle` は 1,392.70 で、市場 (約 1,400) より下にあった。同じ時刻の tricrypto2 は基準値 1,397.5 で、ほぼ市場どおり。
- 片寄った側に入れる (多い銘柄をさらに入れる) と悪く、少ない側を入れると良い。上の 3pool・stETH はその形。

## 最小注文単位と刻み

- 最小注文は無い。実質の下限はガス代。
- 値段の刻みも無い (Uniswap V3 の tick のような段は無い。LLAMMA の帯は借りる側の仕組みで、交換の刻みではない)。
- ガス代 (Ethereum): 2026-12-16 03:16 UTC の `eth_gasPrice` は 約 0.10 gwei。直近の交換の tx 全体の `gasUsed` の中央値は stETH 約 19.5 万、3pool 約 32 万、TricryptoUSDT 約 69 万、pyUSD/crvUSD 約 114 万 (どれもアグリゲーター経由で、ほかの交換も含む tx。プール単体の交換のガス量は測っていない)。0.1 gwei・ETH 1,400 ドルなら 20 万ガスで 約 0.03 ドル、100 万ガスで 約 0.14 ドル (計算)。ガス代は混むと何十倍にもなる。

## API のレート制限

- Curve の公開 API (`api.curve.finance/v1/...`) は鍵なしで読める。レート制限の数字は見つからなかった (未確認)。`getPools/all` は 1 回で約 15 MB あり、全プール (8,096 個) が返る。
- `getTVL` は `getPools/all` に転送された (2026-12-16)。
- 値段は API の値ではなく、ブロックごとに RPC で読むのが確か (API の値は少し遅れる。遅れの長さは未確認)。公開 RPC の制限は [[Uniswap-V3]] の「API のレート制限」と同じ事情。

## funding

無い (現物の交換だけ)。

## 清算

- DEX には清算は無い。
- crvUSD と LlamaLend は LLAMMA で少しずつ売る (ソフト清算)。健全度が 0 を割ると、誰でも呼べる `liquidate` で普通の清算になる。仕組みは上の「crvUSD と LLAMMA」。
- 創業者の CRV の借入と 2024-06 の清算 (LlamaLend の持ち高を含む) は [[CRV]] の「過去の大きな出来事」。

## 既知の障害・事故

### Curve 本体

| 日付 (UTC) | 何が起きたか | 額 | 出典 |
|---|---|---|---|
| 2022-08-09 | **画面の乗っ取り (DNS)。** DNS の業者が乗っ取られ、偽の画面がトークンの使用許可を出させた。コントラクトは無事 | 約 57.5 万ドル (報道は 53〜57 万。DefiLlama の記録は戻った額も同じ 57.5 万としているが、実際の回収は未確認) | DefiLlama の hacks |
| 2022-10〜11 | 古い工場の管理用コントラクトに誰でも呼べる関数があり、古いメタプールの **運営の取り分** の受取人を書き換えられた。見つけた人がそのまま抜いた | 約 1.8 万ドル (DAO の手数料。利用者の資金は無事) | Curve の開示 (2022-11-20) |
| **2023-07-30** | **Vyper の不具合。** プールを書く言語 Vyper の 0.2.15・0.2.16・0.3.0 で、再入防止のロックが関数ごとに別のロックになっていて効かなかった。ETH をそのまま扱う 4 プールが抜かれた (下の表)。WETH の組のプールは無事 | 約 6,170 万ドル (DefiLlama。報道は 5,200 万〜7,000 万で幅) | LlamaRisk の事後報告、Vyper の事後報告 |
| 2025-05-05 / 05-12〜13 | X (旧 Twitter) のアカウントの乗っ取り、続いて curve.fi の DNS の乗っ取り。公式は curve.finance に移った | 利用者の資金の被害は無いと公式 (報道) | The Block、Cointelegraph |
| 2026-03-02 | **LlamaLend の sDOLA/crvUSD 市場 (sDOLA-long2)。** 担保の値段を sDOLA の金庫の換算値 (`convertToAssets`) からそのまま取っていた。フラッシュローンの大金で、まず LLAMMA で大きく交換して全員をソフト清算の帯に入れ、次に金庫へ DOLA を入れて換算値を 1.189 → 1.353 に動かし、30 人中 27 人 (借入 約 1,090 万 crvUSD) を普通の清算にした | 攻撃者の利益 約 24 万ドル。借り手の損 約 82.2 万 crvUSD | LlamaRisk の事後報告 (2026-03-13)、DefiLlama の hacks |
| 2026-10-16 | 報酬の配り口 (gauge) の管理者が、極端に大きい報酬を入れると引き出しを止められる穴。使われる前に報告され、管理者を DAO に移して塞いだ | 0 | Curve の開示 (2026-10-16) |
| 2026-11-10 | **手数料を換える旧 burner (CowSwapBurner)。** 署名の確認で、確かめた注文と実際に約定する注文が同じかを見ていなかった。売れ残っていた小さい手数料の残高を、攻撃者が自分あての注文で売った。同じ日 (13:59 UTC) に緊急 DAO が止め、投票 1524 で値下がり式の競売に替えた (いまの FeeCollector の `burner()` が開示の書く後継のアドレスであることを 2026-12-16 に `eth_call` で確認) | 約 3.82 万ドル (DAO の手数料。利用者の資金は無事) | Curve の開示 (2026-11-10)。競売の実測は [[実測結果]] の 15 |

**2023-07-30 のプールごとの内訳** (LlamaRisk の事後報告。ドルは当時の値):

| プール | 時刻 (UTC) | 抜かれた量 | 戻った量 |
|---|---|---|---|
| pETH/ETH (JPEG'd) | 13:10 | 6,106.65 WETH (約 1,100 万ドル) | 報告時点で無し |
| msETH/ETH (Metronome) | 14:50 | 866.55 WETH + 959.71 msETH (約 340 万) | ホワイトハット (c0ffeebabe.eth) が保有し返還の協議中 (報告時点) |
| alETH/ETH (Alchemix) | 15:34 | 7,258.70 WETH + 4,821.55 alETH (約 2,260 万) | 報告時点で無し |
| CRV/ETH | 19:08 と 22:00 | 7,193,401.77 CRV + 7,680.49 WETH (約 1,930 万) + 2,879.65 ETH (約 540 万) | 2,879.65 ETH は Curve に返還 |

- DefiLlama は「のちに約 68% が戻った」と書く。どこからどれだけ戻ったかの一次資料は読んでいない (未確認)。
- **[[CRV]] の「Curve のプールから 3,200 万 CRV (2,200 万ドル超)」(Cointelegraph) とは数字が合わない。チェーン上の記録では LlamaRisk の 約 719 万 CRV が正しい。** CRV/ETH プール (`0x8301…C511`) を抜いた tx (`0x2e7dc8b2…477c`、ブロック 17,807,830、2023-07-30 19:08:23 UTC) の CRV の出入りを足すと、プールから攻撃者のコントラクトへ差し引き 7,193,401.78 CRV が出ている (2026-12-16 に receipt を読んで確認)。Cointelegraph の 3,200 万は、創業者が Telegram で言った数字を引いたもので、チェーン上の裏付けは見つからなかった。CRV/ETH の被害の合計 (約 2,470 万ドル。CRV・WETH・ETH の合計) を当時の CRV の値段で CRV に直した数か、プールの CRV 側の全体の数ではないか、というのは推測 (未確認)。
- CRV の値動きへの影響と、創業者の借入の話は [[CRV]] の「過去の大きな出来事」。

### Curve をまねた・使ったよその仕組みの事故

Curve のコードを写した (フォーク・作り直し) 仕組みや、Curve のプールの値段を担保の評価に使った仕組みの事故が多い。Curve 本体のプールが壊れたわけではない。DefiLlama の hacks の記録から拾った分 (全部ではない)。

| 日付 (UTC) | どこ | 何が起きたか | 額 (DefiLlama) |
|---|---|---|---|
| 2020-10-26 | Harvest Finance | Curve の y プールの残高を大金で片寄らせ、その値段を使う金庫から抜いた | 約 2,400 万ドル |
| 2020-11-14 | Value DeFi | 同じく Curve の値段を使う仕組みを操作 | 約 740 万 |
| 2021-10-27 | CREAM | yUSD の値段を操作 (Curve の LP を含む) | 約 1.3 億 |
| 2021-11〜12 | Nerve (BSC) | Saddle 系のメタプールの計算の食い違い | 約 54 万 |
| 2021-12-05 | Pizza DeFi (EOS) | Curve 型の eCurve の桁あふれ | 約 500 万 |
| 2022-04-30 | **Saddle Finance** | Curve のメタプールを Solidity で書き直したときの誤り。Nerve と同じ穴 | 約 1,100 万 |
| 2022-10〜2023-02 | QuickSwap Market・dForce など | **読み取りだけの再入 (read-only reentrancy)**: Curve のプールから資金を引き出す途中で、LP の値段 (`get_virtual_price`) がずれた状態を読ませた | 22 万・365 万 など |
| 2023-03-25 | Swerve (止まった Curve のまね) | 投票の乗っ取りの試み (未遂) | 130 万を狙った |
| 2023-07-21 | Conic Finance | 読み取りだけの再入 | 約 330 万 + 30 万 |
| 2024-06-10・13 | UwU Lend | Curve のプールを大金で動かし、USDe の値段の元を狂わせた | 約 2,000 万 + 370 万 |
| 2025-06-25 | Resupply | crvUSD の LlamaLend の金庫の持ち分を使った新しい市場で、寄付で換算値を狂わせた | 約 960 万 |
| 2025-11-30 | Yearn yETH | Curve に似た StableSwap 型のプールの会計の誤り | 約 900 万 |
| 2026-01-20 | Makina | Curve のその時点の値段を平均せずに使った | 約 420 万 (うち 341 万は戻った) |
| 2026-02-01 | CrossCurve | ブリッジのメッセージの検証漏れ (Curve 本体ではない) | 約 300 万 |
| 2026-09-16 | Flamincome | Curve の `get_virtual_price` をその時点の値で使った | 約 60 万 |

- 形は 2 つ。(1) Curve の式を **写し間違えた** (Saddle・Nerve・Pizza・yETH)。(2) Curve のプールの **その時点の値段を担保の評価に使い**、大金で一瞬動かされた (Harvest・UwU・Makina・読み取り再入)。
- 個別の事故の細かい数字は DefiLlama の記録の値で、各社の事後報告とは照らしていない (未確認)。

## bot で使うときの注意

- **どの値段を読むか。** プールには値段が 3 つある。
  - `get_dy` (や `get_dx`): 実際にその量で交換したら返る量。手数料・滑り込み。**約定の見積もりはこれ**。
  - `price_oracle`: 平均値 (EMA)。一瞬の操作に強いが遅れる。CryptoSwap ではプールの基準値を動かす元。
  - `price_scale` (CryptoSwap): 流動性を集めている中心。平均値よりさらに遅れて、少しずつしか動かない。今回の TricryptoUSDT では市場より約 0.8% 下にあった。
  「プールの値段」として `price_scale` や `price_oracle` をそのまま市場の値段と比べると、遅れを「差」と読み違える。
- **その時点の値段・`get_virtual_price` を担保の評価に使わない。** 上の事故の表の (2) の形。大金で 1 tx の中で動かせる。
- **片寄ったプールは片側だけ悪い。** 多い銘柄を入れる向きは手数料 (NG は上がる) と滑りが重なる。3pool・stETH・pyUSD/crvUSD は大きく片寄っていた。ただし今回の 3pool では、片寄りは市場の値段どおりで、差にはなっていなかった。
- **同じ組でもプールで手数料と厚みが違う。** USDT/WBTC/WETH は TricryptoUSDT (0.65%) と tricrypto2 (0.044%) で 10 倍以上違った。決め打ちせず、複数のプールの `get_dy` を比べる。
- **手数料は動く。** NG と CryptoSwap は交換の前後で手数料が変わる。見積もりはそのブロックの時点の値で、先に誰かが交換すれば変わる。発注するなら受け取りの下限 (`min_dy`) を必ず付ける。
- **ガス代。** いまの Ethereum は 0.1 gwei 前後で安いが、混むと何十倍にもなる。小さい額の交換はガス代で消える。Ethereum 以外のチェーンは安いが、どこもプールが小さい。
- **交換の多くはアグリゲーター経由。** 今回見た直近の交換は全部ルーターを通っていた。プール単体の値段の差は、アグリゲーターや裁定の bot が先に埋めている前提で考える。
- **残高が勝手に増えるトークン (stETH など) と、率の参照つきのトークン (wstETH・sDAI など)** は、プールの内部の換算 (`stored_rates`) を通る。率の参照先がおかしくなると値段もおかしくなる。
- **古い NG プールの平均値の不具合** (2023-12-12 より前に作られた、桁数の違う銘柄のプール)。`price_oracle` を使うなら作られた日を確かめる。
- **LLAMMA の値段は外の値段とずらしてある** (裁定を呼ぶため)。帯に入った市場の LLAMMA には、外より少し良い値段が出る。ここを取りに行く裁定の人は多い (何人いるかは未確認)。
- **アドレスはチェーンごとに確かめる。** 公式の `deployments.json` に全チェーンの一覧がある。
- **使用許可は必要な分だけ。** DNS の乗っ取り (2022・2025) は、偽の画面で使用許可を出させる形だった。bot は画面を通さないが、許可を無制限にしない。
- エッジがあるかどうか (burner・呼び出し報酬・LP の値段の取りこぼし) は [[実測結果]] の 13・15、[[プロトコル固有の取りこぼし]]、[[DEXの違い]]。このページは仕様だけ。

## 未確認のまま残したこと

- 3pool の運営の取り分を 100% にした投票 (パラメータ投票 90) の提案文と理由
- Yield Basis のプールの手数料の仕組み (運営の取り分 0%、Twocrypto-NG の「50% 固定」とは別の作り)
- FeeAllocator がいま有効か、何 % をどこに回しているか
- FXSwap のプールの数と預かり額
- Curve の公開 API のレート制限と、値の遅れ
- Curve の API と DefiLlama でチェーンの一覧と額が違う理由 (Etherlink・Monad・Plasma など)
- 「Curve Stellar」と公式の関係
- 2023-07 の事故で最終的に戻った額 (DefiLlama の「約 68%」の一次資料)。[[CRV]] の「3,200 万 CRV」がどこから来た数か
- プール単体の交換のガス量 (tx 全体の値しか見ていない)
- LLAMMA の裁定をしている人の数と取り分

## 出典

すべて確認日 2026-12-16。

Curve (公式文書。各ページは末尾に `.md` を付けると本文が取れる)
- [Curve AMM](https://docs.curve.finance/developer/amm/curve-amm-overview) / [Stableswap-NG](https://docs.curve.finance/developer/amm/stableswap-ng/overview) / [Stableswap-NG Oracles](https://docs.curve.finance/developer/amm/stableswap-ng/pools/oracles) / [FXSwap](https://docs.curve.finance/developer/amm/fxswap/overview)
- [LLAMMA](https://docs.curve.finance/developer/crvusd/amm) / [LLAMMA Explainer](https://docs.curve.finance/developer/crvusd/llamma-explainer) / [Llamalend](https://docs.curve.finance/user/llamalend/overview) / [Llamalend v2](https://docs.curve.finance/developer/llamalend-v2/overview) / [Bad Debt](https://docs.curve.finance/user/llamalend/bad-debt)
- [Fee overview](https://docs.curve.finance/developer/fees/overview) / [DutchAuctionBurner](https://docs.curve.finance/developer/fees/dutch-auction-burner) / [FeeAllocator](https://docs.curve.finance/developer/fees/fee-allocator)
- [Supported Chains & Assets](https://docs.curve.finance/user/cross-chain/supported-chains) / [deployments.json](https://docs.curve.finance/deployments.json) / [llms.txt (文書の一覧)](https://docs.curve.finance/llms.txt)
- 開示: [security-incident-reports](https://github.com/curvefi/security-incident-reports) の `disclosures/2026-11-10.md`・`2026-10-16.md`・`pool_owner_proxy_bug.md`
- フォーラム: [FeeAllocator を有効にして収益の 10% を回す提案](https://gov.curve.finance/t/activate-the-fee-allocator-and-redirect-10-of-revenue-to-community-fund/10676) (題だけ確認。本文と結果は未確認)

事故
- 2023-07-30: [LlamaRisk の事後報告](https://hackmd.io/@LlamaRisk/BJzSKHNjn) / [Vyper の事後報告](https://hackmd.io/@vyperlang/HJUgNMhs2) / [Cointelegraph のまとめ](https://cointelegraph.com/news/curve-vyper-exploit-whole-story-so-far) (3,200 万 CRV の出どころ) / CRV/ETH を抜いた tx `0x2e7dc8b2fb7e25fd00ed9565dcc0ad4546363171d5e00f196d48103983ae477c` (公開 RPC で receipt を読んだ)
- 2026-03-02: [LlamaRisk の事後報告 (sDOLA-long2)](https://www.llamarisk.com/research/llamalend-sdola-long2-post-mortem)
- 3pool の取り分 100%: パラメータ投票 90 の実行 tx `0x2ebd3ab0275c0b79da9018fb5bcefbb20fb0c8139a2f3d0a89d36b62b548391f`・適用 tx `0xa90fcd49ba4e67ecb2eea5e5c88221eb7975cd9628deb24fd0afc882e0b06f91` (公開 RPC。投票のアドレスは公式の `deployments.json` の `voting-parameter`)
- 2025-05: [The Block (DNS)](https://www.theblock.co/post/354067/curve-finances-front-end-targeted-in-dns-attack-on-website) / [Cointelegraph](https://cointelegraph.com/news/curve-finance-warns-dns-hijacked-again)
- Saddle: [Immunefi の分析](https://immunefi.com/blog/bug-fix-reviews/hack-analysis-saddle-finance-april-2022/) / [The Block](https://www.theblock.co/news/regulation/2022-04-30-stablecoin-dex-saddle-finance-hacked-for-10-million-144491)
- そのほかの日付と額: DefiLlama の hacks (`https://api.llama.fi/hacks`、`https://api.llama.fi/protocol/curve-dex` の `hacks`)

実測 (公開 API・公開 RPC、読み取りだけ、鍵なし。2026-12-16 03:12〜03:17 UTC。ETH 約 1,400 ドル・BTC 約 4.48 万ドル、ステーブルコインはわずかに 1 ドル割れ (USDT 0.9986、crvUSD 0.9968。DefiLlama)。2026-12 初めの急落のあとの安い相場)
- Curve: `https://api.curve.finance/v1/getPools/all`・`/v1/getPlatforms`・`/v1/getVolumes/ethereum`
- DefiLlama: `https://api.llama.fi/protocol/curve-dex`・`/protocols`・`/summary/fees/curve-dex`・`/summary/dexs/curve-dex`・`https://coins.llama.fi/prices/current/...`
- Binance: `https://data-api.binance.vision/api/v3/ticker/bookTicker?symbol=USDCUSDT`
- Ethereum の公開 RPC (`ethereum-rpc.publicnode.com`) に `eth_call` (プールの `fee`・`admin_fee`・`offpeg_fee_multiplier`・`mid_fee`・`out_fee`・`A`・`get_dy`・`price_oracle`・`price_scale`、FeeCollector の `burner`・`target`、FeeSplitter の `receivers`)、`eth_getLogs` (`TokenExchange`)、receipt、`eth_gasPrice`
- スクリプト: `scripts/curve_pools.py` (預かり額・手数料・見積もりを読む。標準ライブラリだけ、鍵不要、読み取りだけ)

## 検証

検証日: 2026-12-16。書いた担当とは別の担当が、出典の URL を開き直し、`scripts/curve_pools.py` を流し直し (03:25 UTC。数字は 10 分前の値とほぼ同じ)、公開 API・公開 RPC を取り直して照合した。照合したのは 約 75 件 (チェーンごと・プールごとの預かり額と中身、手数料と運営の取り分、`get_dy`・`price_oracle`・`price_scale`、FeeCollector の `burner`・`target`・FeeSplitter の配分、DefiLlama の預かり額の推移・LlamaLend・出来高・手数料、`deployments.json` のチェーン数、公式文書の数字と日付、事故の表の日付と額、Curve の開示 3 本、LlamaRisk・Vyper の事後報告)。

直したところ:
- 2023-07-30 の CRV/ETH の額。チェーン上の tx で 7,193,401.78 CRV を確かめ、LlamaRisk の数字が正しく、[[CRV]] の「3,200 万 CRV」(創業者の発言を引いた報道) は裏付けが無いと注記した ([[CRV]] は直していない)。
- 3pool の運営の取り分 100% の根拠を、チェーン上のパラメータ投票 90 (2025-02-17 実行、02-20 適用) で埋めた。
- TricryptoUSDT の運営の取り分を「未確認」から 50% (定数 `ADMIN_FEE()`) に直した。
- 2026-03 の LlamaLend の事故に LlamaRisk の事後報告を足し、額を「攻撃者の利益 約 24 万ドル・借り手の損 約 82.2 万 crvUSD」に分けた。
- 2026-11-10 の旧 burner の件は Curve の開示の本文と合っていた。替わった先の競売がいまの `burner()` であることを確かめた。
- NG の平均値の不具合の条件に「率の参照つきの銘柄」を足した。主なプールの表が上位そのままではないことを書いた。Makina の戻った額を足した。

残った未確認: 上の「未確認のまま残したこと」のとおり。2022-08 と 2025-05 の DNS の件の報道の数字、「Curve をまねた・使ったよその仕組みの事故」の各社の事後報告は読んでいない (DefiLlama の値とは全件合っていた)。
