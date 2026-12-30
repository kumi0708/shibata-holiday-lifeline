# 新発田 年末年始ライフライン

**[Webアプリを開く](https://kumi0708.github.io/shibata-holiday-lifeline/)** ｜ [English](README.en.md)

新発田の年末年始、「今日、開いてる？」「次のごみ収集はいつ？」を一画面で確認するための非公式の生活情報アプリです。2026年末〜2027年始の公式資料をもとに制作しました。スマートフォンでもPCでも使える、EVA風の計器パネルをモチーフにした静的Webアプリです。

![公式資料から日付判定までの仕組み](docs/images/pipeline.svg)

## 実際の画面

![PC・スマートフォンの実際の公開画面](docs/images/browser-captures.svg)

ブラウザで320・390・1360pxの36項目を検証（全項目成功）。元日の診療予定・施設集計・年始の収集日も確認済み。

## できること

| 機能 | 収録内容 |
|---|---|
| 公共施設 | 59件の開館・休業予定。施設名・分類検索、日付変更、出典表示 |
| ごみ収集 | 全21収集区分、829件の収集予定。地区・ごみの種類の選択と日数カウントダウン |
| 休日診療・救急 | 新発田地区救急診療所、中条地区休日診療所、電話相談の公表予定と連絡先 |
| 交通 | 7件のバス・鉄道の年末年始案内、公式ダイヤ・最新情報へのリンク |
| 初詣 | 諏訪神社・菅谷不動尊の所在地と地図、例年の参拝者数（リアルタイム混雑情報ではない） |

## データの期間と出典

確認日：**2026年12月30日（JST）**。

- 公共施設：2026年12月28日〜2027年1月5日。[広報しばた 2026年12月1日号 p.8–9](https://www.city.shibata.lg.jp/_res/projects/default_project/_page_/001/033/081/20261201-all.pdf#page=5)
- ごみ：2026年12月1日〜2027年1月31日。[旧新発田地区](https://www.city.shibata.lg.jp/kurashi/gomi/gomi/nittei/1015349.html)、[豊浦・加治川・紫雲寺地区](https://www.city.shibata.lg.jp/kurashi/gomi/gomi/nittei/1015351.html) の公式カレンダー。自治会等で収集区分を確認してください。生ごみ分別収集・粗大ごみ・拠点回収等は対象外。
- 診療所：2026年12月26日〜2027年1月4日。[年末年始診療案内](https://www.kenkokaihatu.or.jp/file/pdf/senter/oshirase/shinryoujo_nenmatunenshi_R8.pdf#page=1)。[新潟県の年末年始医療案内](https://www.pref.niigata.lg.jp/sec/chiikiiryo/sinryo-nenmatsu8.html)（電話相談は12月29日〜1月3日）。
- バス：[広報しばた](https://www.city.shibata.lg.jp/_res/projects/default_project/_page_/001/033/081/20261201-all.pdf#page=5)、[新潟交通観光バス](https://www.niigata-kotsu.co.jp/~nk-kanko/nenshi.html)。鉄道は公式運行・時刻表案内を掲載。
- 初詣：[諏訪神社](https://niigata-kankou.or.jp/spot/detail_10166.html)、[菅谷不動尊](https://niigata-kankou.or.jp/spot/detail_5515.html)（新潟県観光協会の案内）。

**掲載日は予定であり、現在営業中・収集済み・診療可能であることを保証しません。** 公表資料にない日付は未確認と表示し、臨時変更は公式情報をご確認ください。緊急時は119番、受診前は電話確認をお願いします。原資料の権利・利用条件は各発行元に帰属します。

## 技術構成

- HTML / CSS / JavaScript（フレームワークやAPIキー不要）、GitHub Pages
- `Intl.DateTimeFormat` の Asia/Tokyo 指定で今日を決定。ISO日付をUTCの暦日として計算し、タイムゾーンによる日数ずれを防止。
- 施設は日付ごとに `open / closed / unknown` と根拠・営業時間を保存。営業時間や日付の記載がない場合は推測しない。
- ごみは公式PDFから収集区分・カテゴリ・日付を抽出し、明示された実施日だけで「次回」を計算。年末年始の休止期間を週次繰り返しで補完しない。
- 医療は診療内容・受付時間別の日付配列を照合。電話・外部リンクは公式情報に誘導。
- データは同梱JSON。閲覧時に自治体サイトへのスクレイピングは行わず、位置情報・個人情報も収集しない。

```text
index.html / style.css / app.js
data/2026-2027/
  facilities.json   # 施設別の日付・状態・出典
  waste.json        # 収集区分別の明示日程・出典
  services.json     # 医療・交通・初詣
tools/
  convert-waste.py  # 公式PDFからごみ日程を変換
  test-waste.py     # 収集日・休止日・区分の検証
  ui-smoke.html     # 320 / 390 / 1360 px 動作検証
```

## ローカル起動・年次更新

```sh
python -m http.server 8000
# http://localhost:8000/
python tools/test-waste.py
node --check app.js
# 変換には curl と Poppler の pdftotext が必要
python tools/convert-waste.py /tmp/shibata-waste-cache
```

新しい年の公式資料公開後に `data/YYYY-YYYY/` を作成し、変換スクリプトの対象年・出典を更新して検証します。次に `app.js` の SEASON・期間と画面の版表記を切り替えます。過去年のJSONは履歴として保存できます。未確認の情報はリンクのみとし、前年の予定をそのまま流用しません。
