# FDUSD (First Digital USD)

確認日: 2026-12-16 (実測値は 2026-12-16 03:14〜03:40 UTC ごろに取得。日本時間では 12:14〜12:40。取得時の相場は BTC が 44,800 ドル前後で、24 時間の幅は 43,675〜46,185 ドル)。スクリプトは `scripts/usds_fdusd_pages.py`

## ひとことで

- 香港の FD121 Limited (First Digital) が出す、1 FDUSD = 1 米ドルを目指すステーブルコイン。**Binance が BUSD の後継として育て、いまは Binance が縮めている。** 流通は 2.55 億ドルで、最大だった 2024-04 (40.4 億) の 6% (DefiLlama、2026-12-16)。
- **平時から 1 ドルより少し安い。** 直近 90 日の Binance の日足終値は USDT 建てで平均 −0.24%、USDC で直すと平均 −0.33% (0.5% を超えて安かった日が 17 日)。2025-04 の騒ぎのあとは、日足終値の月平均が 1 を上回った月が無い (実測)。
- **2025-04-02 に Binance で 0.8726 まで下げた。** Justin Sun 氏が「First Digital Trust は支払えない」と書いたのがきっかけ。1 分足の終値は 15:33 に 0.99 を割り、16:11〜16:12 の 2 本だけ戻ったあと、翌日 02:02 まで約 10 時間半 0.99 未満が続いた。1 時間足の終値が 0.99 を超えたのも翌日 02:00 で、0.998 前後に戻るのに 5 日かかった (実測)。
- **Binance の FDUSD 建ては、もう主な場ではない。** 2026-01-29 に BTC/FDUSD などの taker 手数料 0 が終わり、BTC の現物の代金 (BTCFDUSD と BTCUSDT の合計) に占める FDUSD 建ての割合は 50% (2026-01) → 11% (2026-02) → 1〜2% (2026-07 以降) に落ちた (実測)。FDUSD 建ての現物は 197 組のうち取引中 29 組。
- 1:1 で換えられるのは First Digital の審査を通った機関だけ。発行者はアドレスを凍結でき、全体を止めることもできる (コントラクトに `freeze`・`pause` がある、実測)。

ほかのステーブルコインとの横並び (発行量の順位、規制、凍結の実績) は [[ステーブルコインの比較]]、1:1 のはずの組の板に深い指値を置く調べは [[実測結果]] の 31 節にある。ここでは FDUSD そのものを深掘りする。

## 何のための通貨か

- **発行体:** FD121 Limited。Binance の告知は「FDUSD の発行体の FD121 Limited が依頼した保証報告」と書く。[Binance (2025-04-02)](https://www.binance.com/en/support/announcement/a43abc2076b14f768669703ee5f93574) First Digital の公式ページ (`firstdigitallabs.com/fdusd`) は自動の取得で 403 になり読めなかった (**未確認**)。
- **生まれと Binance:** Binance に 2023-07-26 に上場 (FDUSDUSDT の最初の足)。BUSD (Paxos) の新規発行が 2023-02 に止まったあと、Binance は FDUSD を BUSD の代わりに置き、2024-01-05 に利用者の BUSD 残高を FDUSD に換えた ([[ステーブルコインの比較]] の出典の Binance 告知)。
- **裏付け:** 2025-03-01 時点の保証報告 (Prescient Assurance) で準備金 20.5 億ドル、中身は「米国債と翌日物の定期預金」(Binance の告知)。内訳の金額はその告知に無い。[[ステーブルコインの比較]] には「国債とレポ (2025-04 の報告。報道)」とある。最新の報告と内訳は **未確認** (公式ページが読めない)。
- **償還:** 直接の発行と償還は First Digital Labs の客 (機関) だけ。個人は取引所で売る。手数料は「発行より償還が多くならない限り 0」と公式ページの抜粋にあるが (検索の抜粋。[[ステーブルコインの比較]] と同じく原文は **未確認**)、S&P は「償還の最小額・手数料・処理時間は開示されていない」と書く (検索の抜粋)。
- **チェーン:** Ethereum 1.48 億・BSC 0.54 億・Sui 0.43 億ドル (DefiLlama、2026-12-16)。Ethereum のコントラクトの `totalSupply` は 1.484 億で、DefiLlama の Ethereum 分と合う (公開 RPC、2026-12-16)。

### 凍結と止める権限 (コントラクトを読んだ)

Ethereum の FDUSD (`0xc5f0f7b66764F6ec8C8Dff7BA683102295E16409`) は差し替えのできる形 (proxy) で、いまの中身 (`0xa6b2…6d50`、Sourcify で公開) には次の関数がある。

| できること | 関数 | いまの状態 |
|---|---|---|
| アドレスを凍結・解除 | `freeze(address)`・`unfreeze(address)` | 凍結の実績は **未確認** |
| 全体の送金を止める | `pause()`・`unpause()` | `paused()` は false |
| 発行・焼却 | `mint`・`burn` | — |
| 持ち主の交代 | `transferOwnership`・`acceptOwnership` | 持ち主はコントラクト (`0xfa77…6a66`、171 バイト。コードが `masterCopy()` を持つ Safe (複数署名の財布) の proxy の形。何人の署名が要るかは **未確認**) |
| 中身の差し替え | proxy の管理者 (`0xbb81…5957`、コントラクト) | — |

- BSC と Sui のコントラクトは読んでいない (**未確認**)。

## 流通量の動き

DefiLlama の日次 (2026-12-16 取得、億ドル)。

| 時点 | 流通 |
|---|---|
| 最大 (2024-04-27) | 40.42 |
| 2 年前 (2024-12) | 17.16 |
| 1 年前 (2025-12) | 3.16 |
| 90 日前 | 3.26 |
| 30 日前 | 2.82 |
| 2026-12-16 | **2.55** |

- 2025-04 の騒ぎのころの準備金は 20.5 億ドル (上)。それから 1 年 8 か月で 8 分の 1 になった。直近 30 日でも −10%。
- [[ステーブルコインの比較]] の 2.6 億 (2026-12-12)・2.5 億 (12-15) と合う。

## 過去のずれ (Binance の足、実測)

Binance の FDUSDUSDT の全期間の 1 時間足 (2023-07-26〜2026-12-16、29,728 本) で、安値が 0.98 を割ったか、終値が 1% を超えてずれた日。

| 日付 (UTC) | 何が起きたか | Binance FDUSDUSDT の安値 | 戻り |
|---|---|---|---|
| 2024-03-05 (火) | BTC が 69,000 から 59,005 まで下げた日 (同じ 19:00 台の 1 時間)。FDUSD 自体の話は見つけていない | **0.9200** (19:57 の 1 分足、その 1 分の代金 約 520 万ドル) | 終値が 0.99 未満の 1 分足は 19:57〜20:43 に 8 本だけ |
| 2025-04-02 (水) | Justin Sun 氏の指摘 (下) | **0.8726** (15:53) | 下の表 |
| 2025-09-24 (水) | BTC は静か (112,000 ドル前後)。理由は見つけていない (**未確認**) | **0.9642** (02:50。その 1 分の代金 約 4,000 万ドル) | 終値が 0.99 未満は 02:50〜02:54 の 5 本 |
| 2026-12-03〜05 | BTC が −10%・−14% の日 ([[USDC]]) | 0.9890 (12-03 01:15)。USDC 建ての FDUSDUSDC は **0.9719** (同じ分) | 1 時間足の終値の最小は 0.9905 (12-05 01:00) |

- FDUSD 建ての日足終値の月平均は、2023〜2024 年は 0.999〜1.0007 で 1 ドル前後、2025-04 以降は 0.996〜0.9998 で **ずっと 1 未満**。2026-11 は 0.9968、2026-12 (16 日まで) は 0.9960 で、上場以来もっとも安い月平均になっている (2025-04 を除く)。

### 2025-04-02 に Binance で何が起きたか

- **きっかけ:** TrueUSD (TUSD) の準備金を巡る争いで、Justin Sun 氏が 2025-04-02 に「First Digital Trust (FDT) は実質的に支払えない」と投稿した。First Digital は「争いは TUSD の話で FDUSD とは関係ない。支払い能力はある」と否定し、法的措置を取ると発表した。[The Block](https://www.theblock.co/post/349289/fdusd-stablecoin-depegs-9-after-justin-sun-raises-concerns-over-first-digital-solvency)、[Cointelegraph](https://cointelegraph.com/news/fdusd-depegs-following-claims-justin-sun)
- **Binance の対応:** 同じ日に「2025-03-01 時点の保証報告で準備金 20.5 億ドル、流通を上回る」と告知した。[Binance](https://www.binance.com/en/support/announcement/a43abc2076b14f768669703ee5f93574)
- **償還:** マーケットメイカーの Wintermute が、ずれた直後に Binance から 3,100 万 FDUSD 超を受け取り、1 日のうちに 7,500 万 FDUSD 超を First Digital Labs に送った (Lookonchain の観察として報道。償還だったかは記事も確かめていない)。First Digital は 04-03 に「償還は滞りなく進んでいる」と書いた。[Cointelegraph](https://cointelegraph.com/news/wintermute-fdusd-depeg-market-makers-arbitrage)、[Cointelegraph (2,600 万ドルの償還)](https://cointelegraph.com/news/first-digital-redeems-26m-fdusd-after-stablecoin-depeg)

**Binance の値段の動き (実測、UTC)**

| 時刻 | FDUSDUSDT | 説明 |
|---|---|---|
| 04-01 まで | 日足終値 0.998 前後 | 平常 |
| 04-02 15:33 | 1 分足の終値が初めて 0.99 割れ | |
| 04-02 15:50 | FDUSDUSDC の安値 **0.765** | USDC 建ての板はさらに薄く、深く下げた |
| 04-02 15:53 | 安値 **0.8726** | この 1 分、BTC は FDUSD 建てで USDT 建てより **13.6% 高く** 付いた (BTCFDUSD ÷ BTCUSDT の 1 分足終値 1.1358) |
| 04-02 16:11〜16:12 | 1 分足の終値が 0.99 以上 (0.992) | 戻ったのはこの 2 本だけ。16:13 からまた 0.99 未満 |
| 04-02 15:00〜18:00 の 1 時間足 | 終値 0.9650 → 0.9741 → 0.9783 | 1 時間の終値は 0.97〜0.98 台が続いた。安値は 17:00 台でも 0.9503 |
| 04-03 02:03 | 1 分足の終値が 0.99 以上に戻り、02:06 以降は続けて 0.99 以上 | 15:33 から約 10 時間半 |
| 04-03 02:00 | 1 時間足の終値 0.9947 | 終値で初めて 0.99 を超えた |
| 04-03〜04-06 | 日足終値 0.9944〜0.9959 | 0.5% 安いまま 4 日 |
| 04-07〜 | 日足終値 0.998 前後 | 元の水準 |

- **[[ステーブルコインの比較]] との食い違い:** 比較の「約 40 分で 1% 内 (1 分足で 16:11)」は、16:11〜16:12 の 2 本だけの戻りを数えたもの。1 分足の終値で見ても、そのあと 04-03 02:02 まで 0.99 未満が続いた (検証で Binance の 1 分足を取り直して確認、2026-12-16)。比較の同じ行にある「1 時間足の終値では 04-03 02:00」はここと合う。
- **量は大きかった。** 04-02 の日足の代金は約 17.9 億ドル (前日は 3.7 億)。15:30〜17:00 の FDUSDUSDT だけで約 8.9 億ドル、FDUSDUSDC で約 0.9 億ドル。[[実測結果]] の 31 節にある「5% 下で 1.6 億ドル超、10% 下で 4,600 万ドル超」の約定もこの時間。
- **ほかの場:** Gate の FDUSD_USDT の日足は 04-02 の安値 0.8799、代金 約 4,640 万ドル (Binance の 40 分の 1)。報道の安値は 0.87〜0.95 と記事でばらつく (場と時刻の違い)。

## Binance の FDUSD 建てペアの扱いの変化

| 時期 | 何が変わったか | 出典 |
|---|---|---|
| 2023-07〜09 | FDUSD 上場。BTC/FDUSD を手数料 0 (maker・taker とも) で始めた | [The Block](https://www.theblock.co/post/241443/binance-lists-fdusd)、[Cointelegraph](https://cointelegraph.com/news/binance-starts-btc-fdusd-and-eth-fdusd-trading-pairs-with-zero-fees) |
| 2024-01-05 | 利用者の BUSD 残高を FDUSD に換えた | [[ステーブルコインの比較]] の出典 |
| 2024-04-25 06:00 | 一般と VIP 1 の利用者は、BTC/ETH/BNB/SOL/XRP/DOGE/LINK の FDUSD 建て (現物・マージン) で taker 0.1% に。maker は 0 のまま。VIP 2〜9 は両方 0 のまま | [Binance](https://www.binance.com/en-AE/support/announcement/binance-updates-the-fdusd-zero-trading-fee-promotion-for-regular-and-vip-1-users-3d8514bbc817423eba52fb23483bcbed) |
| 2025-12〜2026-01-06 | マージンの FDUSD 建て 7 組 (BCH・TAO・AVAX・LTC・SUI・ADA・LINK) を終了 | [[ステーブルコインの比較]] の出典、[crypto.news](https://crypto.news/binance-to-delist-fdusd-pairs-for-bch-avax-ltc-sui-ada-link-and-tao/) |
| 2026-01-29 00:00 | 2024-04-25 と同じ 7 組 (BTC/ETH/BNB/SOL/XRP/DOGE/LINK の FDUSD 建て、現物・マージン) で、**すべての利用者** に通常の taker 手数料。maker の扱いは告知に書いていない (**未確認**) | 同じ Binance の告知 (2026-01-15 に更新) |
| 2026-01〜 | 現物の FDUSD 建てを、定期の見直しで少しずつ外す (ARKM・FLOKI・WIF・UNI・XLM・BONK・JUP・LDO など、報道) | [crypto.news](https://crypto.news/binance-axes-23-spot-pairs-on-jan-9-in-market-quality-liquidity-cleanup)、[OneKey](https://onekey.so/blog/ecosystem/binance-to-remove-atomfdusd-axsbtc-celobtc-gasbtc-and-more-spot-trading-pairs-20260512165419/) |

**BTC の月の代金のうち FDUSD 建ての割合 (BTCFDUSD と BTCUSDT の月足の代金、実測)**

| 月 | FDUSD 建て (億ドル) | USDT 建て (億ドル) | FDUSD の割合 |
|---|---|---|---|
| 2023-09 | 106 | 213 | 33% |
| 2024-03 | 2,126 | 1,149 | **65%** |
| 2024-05 (taker 有料のあと) | 1,166 | 611 | 66% |
| 2025-04 (騒ぎの月) | 437 | 673 | 39% |
| 2025-10 | 1,032 | 819 | 56% |
| 2026-01 | 444 | 441 | 50% |
| 2026-02 (taker 0 が終わった翌月) | 72 | 578 | **11%** |
| 2026-07〜11 | 7〜9 | 316〜412 | 2% |

- **一般の利用者の taker 有料化 (2024-04) では割合は落ちず、全員の taker 有料化 (2026-01-29) で一気に落ちた。** 量を作っていたのは手数料 0 の大口 (VIP 2 以上とマーケットメイカー) だったと読める (推測)。
- **いまの姿 (exchangeInfo、2026-12-16):** FDUSD 建ての現物は 197 組が載っていて、取引中は 29 組 (BTC・ETH・BNB・SOL・XRP・DOGE・SUI・FIL・LTC・ADA・AVAX・BCH・DOT・LINK・WLD・SHIB・INJ・ETC・APT・PEPE・ENA・TAO・ZRO・POL・EIGEN・TRUMP・ERA・FF・GRAM)、残り 168 組は止まっている。FDUSD を売る側は FDUSDUSDT・FDUSDUSDC・FDUSDTRY が取引中 (FDUSDBUSD は停止)。
  - [[ステーブルコインの比較]] の出典の crypto.news「2026-01 のペア廃止」(BCH・AVAX・LTC・SUI・ADA・LINK・TAO) は **マージン** の話で、この 7 組の現物はいまも取引中。

## 流動性と主な取引の場 (実測)

取得は 2026-12-16 03:14〜03:20 UTC。

| 場 | ペア | 24h の代金 | 最良気配 | 板の厚さ (中値から ±0.1% / ±1%) |
|---|---|---|---|---|
| Binance | FDUSDUSDT | 約 1,517 万ドル | 0.9970 / 0.9971 | 買い 73 万・売り 321 万 / 買い 205 万・売り 920 万ドル |
| Binance | FDUSDUSDC | 約 600 万ドル | 0.9957 / 0.9958 | 買い 27 万・売り 11 万 / 買い 36 万・売り 16 万ドル |
| Binance | FDUSDTRY | 約 1,505 万 (トルコリラ建て。CoinGecko の換算で約 29 万ドル) | — | — |
| Binance | BTCFDUSD | 約 2,629 万ドル | — | — |
| Gate | FDUSD_USDT | 約 1,490 万ドル | 0.9970 / 0.9971 | — |
| MEXC | FDUSDUSDT | 約 11 万ドル | 0.9970 / 0.9971 | — |
| Bybit・OKX | — | 組が無い (API が「無い銘柄」と返す) | | |

- **買いの板が薄い。** Binance の FDUSDUSDT は中値から 1% 下までの買いが 205 万ドルで、売りの 4 分の 1。FDUSD を売りたい人のほうが多い形。比べると USDCUSDT は 1% 内の買いが 5,055 万ドル。
- 刻みは価格 0.0001 (1bp)・数量 1 FDUSD・最小 5 USDT (exchangeInfo)。
- CoinGecko の一覧には Hotcoin・BTCC・Toobit などの FDUSD/USDT もあるが、量の中身は確かめていない。
- **[[実測結果]] の 31 節は「FDUSD は Bybit・OKX に組が無い」と書いていて、これは正しい。** ただ Gate と MEXC には FDUSD/USDT がある。Gate は 2025-04-02 に 0.8799 まで下げていて (上)、「ほかの場も一緒に下げたか」を見る比べ先には Gate が使える。Gate の 1 分足は最近の 1 万本までしか取れないので、2025-04 は日足でしか見ていない。

## 値動きの癖

### 直近 90 日 (2026-09-17〜12-16)

| 測り方 | 平均 | 最も安い | 0.5% を超えて安い |
|---|---|---|---|
| Binance FDUSDUSDT 日足終値 | −0.24% | −0.77% | 4 日 |
| Binance FDUSDUSDT 1 時間足終値 | −0.24% | −0.95% | 107 本 |
| Binance FDUSDUSDC 日足終値 | −0.33% | −0.88% | 17 日 |
| FDUSDUSDT ÷ USDCUSDT (1 時間足終値) | −0.32% | −1.08% | 333 本 |
| CoinGecko (米ドル、1 時間ごと) | −0.32% | 0.9892 (12-05 02:00) | 322 点 |
| DefiLlama (米ドル、日次) | −0.33% | −0.88% | 17 日 |
| Gate FDUSD_USDT 4 時間足終値 | −0.24% | −0.87% | — |

- **USDT 建てで見ると浅く見える。** USDT 自体がこの期間 USDC より 0.08% 安い ([[USDC]])。米ドルに近いのは USDC 建てか CoinGecko・DefiLlama の値で、平均 −0.32〜−0.33%。
- [[ステーブルコインの比較]] の数字 (DefiLlama 平均 −0.32%・最小 −0.88%・0.5% 超 17 日、Binance 1 時間足終値 平均 −0.23%・最小 −0.95%) と、時点差の範囲で合った。
- ずれは BTC が大きく動く日に深くなる (2024-03-05、2026-12-03)。発行量が減っているぶん、売りの圧力を受け止める板と償還の量が足りない形 (推測)。

## 先物の資金調達率 (funding)

- FDUSD そのものの無期限先物は主な場に無い。該当しない。
- Binance の先物の証拠金に FDUSD が使えるかは **未確認** (Multi-Assets Mode の対象一覧を見ていない)。

## bot で扱うときの注意

- **FDUSD 建ての値段は USDT 建てと同じではない。** 平時でも 0.2〜0.4% ずれ、2025-04-02 には BTC が FDUSD 建てで 13.6% 高く付いた。FDUSD 建ての板を値段の元にするなら、FDUSDUSDT で直す。
- **FDUSD を残高として持たない。** ずれ (平均 −0.3%) と出口 (Binance がペアを外していて、買い板は 1% 内で 200 万ドル) の両方を負う。[[ステーブルコインの比較]] の「縮んでいる銘柄は避ける」と同じ。
- **手数料の前提が 2026-01-29 に変わった。** それより前の BTC/FDUSD の量や板の厚さは、手数料 0 の大口が作っていたと見られる (推測、上)。古い期間の FDUSD 建ての約定データでバックテストすると、いまより厚い板を前提にしてしまう。
- **ずれの監視には USDC 建ても見る。** FDUSDUSDC は板が薄く、FDUSDUSDT より深く下げる (2025-04-02 に 0.765、2026-12-03 に 0.9719)。
- **[[実測結果]] の 31 節の FDUSD の約定は、量のほとんどが手数料 0 の時代の Binance の板。** 2026-02 以降の板の厚さで同じ量が取れるかは確かめていない。
- **日本と EU:** 国内の取引所での取り扱いと、EU (MiCA) での扱いは **未確認** ([[ステーブルコインの比較]] でも「見つからず」)。

## 出典

一次情報 (2026-12-16 に確認):

- https://www.binance.com/en/support/announcement/a43abc2076b14f768669703ee5f93574 (2025-04-02、FD121 Limited、Prescient Assurance、準備金 20.5 億ドル)
- https://www.binance.com/en-AE/support/announcement/binance-updates-the-fdusd-zero-trading-fee-promotion-for-regular-and-vip-1-users-3d8514bbc817423eba52fb23483bcbed (2024-04-25 と 2026-01-29 の手数料の変更)
- Sourcify `https://sourcify.dev/server/v2/contract/1/0xa6b2c3d2910246fb0adb02e5f6b39e29026e6d50` (FDUSD の中身の関数の一覧)
- Ethereum の公開 RPC `https://ethereum-rpc.publicnode.com` (`totalSupply`・`paused`・`owner`・proxy のスロット)
- https://firstdigitallabs.com/fdusd (403 で読めず)

二次情報 (報道、2026-12-16 に確認):

- https://www.theblock.co/post/349289/fdusd-stablecoin-depegs-9-after-justin-sun-raises-concerns-over-first-digital-solvency
- https://cointelegraph.com/news/fdusd-depegs-following-claims-justin-sun
- https://cointelegraph.com/news/wintermute-fdusd-depeg-market-makers-arbitrage (2025-04-03)
- https://cointelegraph.com/news/first-digital-redeems-26m-fdusd-after-stablecoin-depeg
- https://www.theblock.co/post/241443/binance-lists-fdusd、https://cointelegraph.com/news/binance-starts-btc-fdusd-and-eth-fdusd-trading-pairs-with-zero-fees
- https://en.coin-turk.com/binance-waves-goodbye-to-zero-trading-fees-on-select-pairs/ (2026-01-15、2026-01-29 の変更)
- https://crypto.news/binance-to-delist-fdusd-pairs-for-bch-avax-ltc-sui-ada-link-and-tao/ (マージンの 7 組)
- https://crypto.news/binance-axes-23-spot-pairs-on-jan-9-in-market-quality-liquidity-cleanup、https://onekey.so/blog/ecosystem/binance-to-remove-atomfdusd-axsbtc-celobtc-gasbtc-and-more-spot-trading-pairs-20260512165419/ (現物の FDUSD 建ての廃止)
- S&P の評価と First Digital の償還の条件は検索結果の抜粋だけ (原文は **未確認**)

実測に使った公開 API (読み取りだけ、認証なし、2026-12-16 03:14〜03:40 UTC。`scripts/usds_fdusd_pages.py`):

- Binance `https://data-api.binance.vision/api/v3/klines` (FDUSDUSDT・FDUSDUSDC・USDCUSDT の 90 日の日足と 1 時間足、FDUSDUSDT の全期間の 1 時間足と日足、2024-03-05・2025-04-02・2025-09-24・2026-12-02〜05 の 1 分足、BTCFDUSD と BTCUSDT の月足と 2025-04-02 の 1 分足)、`/depth` (5,000 段)、`/exchangeInfo`、`/ticker/24hr`
- CoinGecko `https://api.coingecko.com/api/v3/coins/first-digital-usd/market_chart?vs_currency=usd&days=90`・`/tickers`
- DefiLlama `https://stablecoins.llama.fi/stablecoincharts/all?stablecoin=119`・`/stablecoins`・`/stablecoinprices`
- Gate `https://api.gateio.ws/api/v4/spot/tickers`・`/candlesticks` (FDUSD_USDT)、MEXC `/api/v3/ticker/24hr`、Bybit `/v5/market/tickers`、OKX `/api/v5/market/ticker`

## 検証

2026-12-16 (別の担当が数字・日付・記述をコントラクト・出典・公開 API で照合。約 90 件。取得は 2026-12-16 03:40〜04:10 UTC ごろ)

- コントラクト: 関数の選択子を keccak256 で自分で計算し直し、公開 RPC で読み直した。`totalSupply` 1.484 億、`paused()` = false、`owner` (`0xfa77…6a66`、171 バイト)、proxy の中身 (`0xa6b2…6d50`) と管理者 (`0xbb81…5957`) が一致。Sourcify の ABI に `freeze`・`unfreeze`・`pause`・`unpause`・`mint`・`burn`・`transferOwnership`・`acceptOwnership` があることを確かめた。
- 出典: Binance の 2025-04-02 の告知 (FD121 Limited、Prescient Assurance、2025-03-01 時点で 20.51 億ドル、「U.S. Treasuries and overnight fixed deposits」)、2024-04-25 の手数料の告知 (2026-01-15 の更新を含む)、The Block (Justin Sun 氏の投稿と First Digital の否定・法的措置)、Cointelegraph (Wintermute が 3,100 万超を受け取り 7,500 万を First Digital Labs に送った。Lookonchain の観察、2025-04-03) が一致。
- 公開 API: DefiLlama の流通 (2.55 億、最大 2024-04-27 の 40.42 億、2 年前〜30 日前、チェーン別)、Binance の足で 2025-04-02 (1 分足の安値 0.8726 は 15:53、15:33 の 0.99 割れ、FDUSDUSDC の 0.765 は 15:50、BTCFDUSD ÷ BTCUSDT = 1.1358、1 時間足の終値 0.9650・0.9741・0.9783・04-03 02:00 の 0.9947、日足終値と代金 17.94 億・前日 3.67 億、15:30〜17:00 の 8.92 億)、2024-03-05 (0.9200、19:57〜20:43 に 8 本)、2025-09-24 (0.9642、5 本)、2026-12-03 (0.9890・FDUSDUSDC 0.9719・1 時間足終値の最小 0.9905)、1 時間足の全本数 29,728、月平均 (2025-05 以降は 1 以上の月が無い、2026-12 が最小)、BTC の月の代金の割合の表の全行、90 日のずれの表 (Binance の日足・1 時間足・USDC 建て、CoinGecko、DefiLlama)、exchangeInfo (197 組・取引中 29 組の銘柄、FDUSD を売る側の組、刻み)、24h の代金、Gate (2025-04-02 の安値 0.8799・代金 4,640 万)、MEXC、Bybit・OKX に組が無いこと、が一致。板の厚さは取得時刻の差で少し違う (FDUSDUSDT の 0.1% 内の買い 93 万・売り 303 万ドル) が、形 (買いが薄い) は同じ。
- 直したもの:
  - 2025-04-02 の戻り。「1 分足の終値で約 40 分で戻った」は、16:11〜16:12 の 2 本だけの戻りだった。そのあと 04-03 02:02 まで約 10 時間半、0.99 未満が続いた。ひとことと表を直した。
  - 2026-01-29 の手数料の変更の対象。「上の 7 組」はマージンの 7 組 (BCH など) ではなく、2024-04-25 と同じ BTC/ETH/BNB/SOL/XRP/DOGE/LINK の現物・マージン。「maker の 0 は残る」は告知に無いので **未確認** にした。
  - BTC の代金の割合は BTCUSDT との合計に占める割合であることを書いた。
  - 持ち主のコントラクトは、コードが Safe の proxy の形 (推測を外した)。
  - 「手数料 0 の大口が作っていた」を推測と書いた。
- 既存ページとの照合: [[ステーブルコインの比較]] の発行量 (2.6 億・チェーン別)、90 日のずれ、2025-04-02 の安値と 1 時間足の戻りは合う。**比較の「約 40 分で 1% 内」は誤り** (上の注記)。[[実測結果]] の 31 節の「Bybit・OKX に組が無い」は正しい。
- 残った未確認: 最新の保証報告と内訳 (公式ページが 403)、償還の手数料と最小額、凍結の実績、BSC・Sui のコントラクト、Safe の署名の数、2025-09-24 の下げの理由、2026-01-29 以降の maker 手数料、Binance の先物の証拠金での扱い、日本・EU での扱い。
