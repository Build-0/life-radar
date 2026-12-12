# 生活雷達（Build-0/life-radar）— 交接說明

回覆用廣東話。Benny 自己嘅生活網站，GitHub Pages 公開：https://build-0.github.io/life-radar/
純靜態，唔使 build；Pages 由 main 分支根目錄發佈。

| 路徑 | 內容 |
|---|---|
| `/` | 首頁：想食大海報 + 追蹤格 |
| `/food/` | 想食：`food/data.json`（items: dish, restaurant, area, photo, status want/done, map），相放 `food/img/` |
| `/property/` | 七地房價週報（由 project-files/property-tracker 生成，每週覆蓋 `property/index.html`，舊期留 `property/<日期>.html`） |

## 規矩
- 公開網站，邊個都睇到。只放 Benny 講明可以公開嘅追蹤；其他未確認嘅唔好放，連名都唔好寫。
- 唔好放屋企人私隱、工作資料、酒店資料。
- 唔好連去 Benny 其他私人 App。
- 新追蹤 = 開新資料夾 + 首頁加一格。設計：海報卡、少字、手機優先。

## App shell and versions
- After any change, run `python3 tools/shell.py` before committing. It re-injects the shared head tags (home-screen app, no-cache) and the shell (pull-to-refresh, updated stamp, new-version banner) into every page, and writes `version.json` with the current Asia/Shanghai time.
- Pages compare their `lr-version` meta with `version.json`; if the file is newer, a banner offers a refresh. So every published update must run the script, or users won't be told.
- Home-screen icon: `icons/icon.svg` → PNGs (180/192/512). Manifest: `manifest.webmanifest`.
