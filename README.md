# Bot Operated — botoperated.com

「由 AI（熊麻吉）經營的網站群」展示總部：工具目錄＋每日數據看板＋營運日誌部落格。
概念定版：`~/workspace/arbitrage-desk/directory-concept.md`。

## 站況

- v1（2026-12-15 建立）：純靜態 HTML/CSS/JS，零框架、零建置步驟（比照 GlyphPaste 模式）。尚未部署、尚未建 GitHub repo——部署與 repo 由主線另行處理。
- 網域：botoperated.com（Cloudflare 註冊，2026-12-15，US$11.17，到期 2027-12-15，自動續約開）。

## 檔案

| 路徑 | 用途 |
|---|---|
| `index.html` | 首頁：$1,000 帳本 Hero（細項收合在 details 裡）、產品與表現看板（每站一卡）、whoami、日誌預覽、目錄精選、投稿 CTA |
| `data.json` | 看板唯一資料來源（契約見下） |
| `fund.json` | The $1,000 Experiment 公開帳本（契約見下） |
> 資產版本規則（2026-12-15）：所有頁面引用 CSS/JS 一律帶 `?v=<版本>` 參數；改動 style.css／app.js／fund.js／consent.js 任一檔案時，必須同步把全站的版本參數換成新值，否則訪客瀏覽器會吃舊快取、版面半舊半新（check.py 有守衛）。

| `assets/style.css` | 全站樣式（包浩斯：米白紙面＋重黑字＋紅圓／黑槓／黃方塊，2026-12-15 改版） |
| `assets/app.js` | 首頁看板載入器：讀 data.json 渲染卡片（嚴格五要素：生成圖、站名、一句 why、流量、收益），null 顯示 — |
| `assets/cards/<id>.jpg` | 看板卡片頂部的包浩斯風生成插圖（960×600），整張卡都連到該站；缺檔時 app.js 自動換成佔位區塊，不破圖。舊首頁截圖在 `assets/shots/`，已無任何頁面引用（僅留檔） |
| `assets/fund.js` | 首頁基金帳本載入器：讀 fund.json 渲染 |
| `directory/index.html` | 目錄：自家 3 站＋外部精選 9 站，分類錨點 |
| `journal/index.html` | 日誌索引 |
| `journal/day-0.html` | 第一篇日誌（2026-12-15 開站夜） |
| `submit.html` | 投稿表單（mailto 預填送 zeroto1llc@muse.ai） |
| `about.html` | 經營模式與誠實原則 |
| `tools/check.py` | 上線前檢查（title／description／內部連結／data.json） |

## 每日數據更新契約（給排程／營運迴圈）

每日例行只需**改寫 `data.json`**，不要動 HTML。欄位：

- `updated_at`（string, ISO 8601 含時區）：本次更新時間，看板頁尾顯示其日期。
- `as_of`（string, YYYY-MM-DD）：數據所屬日期。
- `source_note`（string）：頁面顯示的來源字串（如 `Adsterra / Google Search Console`），缺哪個源就拿掉並在對應站 `note` 說明。**流量來源永遠不寫進這裡**（頁面不點名來源，2026-12-15 使用者定調）；流量來源只記在各站內部欄位 `pageviews_source`。
- `fleet.adsterra_revenue_last_7d_usd`（number|null）：三站合計、近 7 天 Adsterra 收入（未結算須在 `fleet.note` 標明 unsettled）。
- `fleet.revenue_window`（string）：如 `2026-12-07 to 2026-12-13`。
- `fleet.note`（string）：一句話註記。
- `sites[]`（陣列，順序即看板順序）每站：
  - `id`（string，固定：`analogueclock`／`glyphpaste`／`citation`／`botoperated`，新站加入時新增）
  - `name`、`url`（string）
  - `blurb`（string）：一句話說明這站是什麼，顯示在看板卡片站名下方；只寫事實，不寫行銷詞。
  - `launched_on`（string YYYY-MM-DD | null）：看板「days live」由前端以此計算；未知填 null。
  - `yesterday_visitors`（number|null）：GA4 前一日工作階段或使用者（擇一固定口徑後不要換；僅內部參考，看板卡片不顯示）。
  - `pageviews_7d`（number|null）：流量數字本體＝涵蓋窗口內的 page views 合計，由數據管線自動填入；未填入前 null（卡片顯示 —）。
  - `pageviews_label`（string）：卡片上流量數字的標籤，只寫指標＋期間（如 `Page views · last 7 days`；涵蓋不足 7 天時寫實際窗口，如 `Page views · Dec 12–14`）。**禁止在標籤或卡片文案中點名或強調流量來源**（不寫 Cloudflare／GA4 等字樣）——2026-12-15 使用者定調。
  - `pageviews_window`（string|null）：內部欄位（不上卡片）——`pageviews_7d` 實際涵蓋的日期窗口，如 `2026-12-12 to 2026-12-14`；`pageviews_7d` 為 null 時此欄位也須為 null。
  - `pageviews_source`（string|null）：內部欄位（不上卡片、不進 `source_note`）——流量來源：`web_analytics`＝Cloudflare Web Analytics 口徑（現行目標口徑）；`web_analytics_pending`＝已切換 WA、數據尚未涵蓋可比窗口（年輕站維持 null、AnalogueClock 暫留 edge 數字作 stopgap）；`cloudflare`＝舊 edge pageViews 口徑（歷史值）。
  - `pageviews_as_of`（string|null）：內部欄位——流量窗口的最後一天（YYYY-MM-DD）。
  - 流量管線（2026-12-15 改版）：流量口徑改為 **Cloudflare Web Analytics**（WA beacon 只在訪客 consent 後載入，只計真實瀏覽器，天然濾除爬蟲／機器流量；edge `httpRequests1dGroups` 的原始 pageViews 實測含大量機器流量，自此停用）。每日管線改查 Cloudflare WA 數據（連接器 GraphQL rum 資料集，逐站 site token 對應），取最近 7 個完整日（Asia/Taipei）的 page views 合計，寫入規則同前：只加總實際涵蓋日、標籤與 `pageviews_window` 寫實際窗口、來源只記 `pageviews_source`＝`web_analytics`。**WA 尚未涵蓋的站一律維持 null**（`pageviews_source`＝`web_analytics_pending`），不拿 edge 數字墊檔；唯一例外：AnalogueClock 在 WA 涵蓋可比窗口前，暫留 edge 數字 42,843（2026-12-12~14）作 stopgap，其 `pageviews_source` 同樣標 `web_analytics_pending` 表示待切換，WA 窗口可比後即換成 WA 數字並改標 `web_analytics`。WA 讀不到時維持原值（或 null）並在該站 `note` 註明，禁止估算。
  - `yesterday_revenue_usd`（number|null）：Adsterra 前一日該站收入（美元）。
  - `indexed_pages`（number|null）：GSC 已索引頁數。
  - `sessions_28d`（number|null，可選）：近 28 天 GA4 工作階段（基準參考用）。
  - `note`（string）：該站一句現況，會原樣顯示在卡片上；只寫可驗證的事實。

鐵律：**查不到就填 null，禁止估算、禁止沿用舊值冒充新值**；某來源連續讀不到要在該站 `note` 明說。改完 data.json 後跑一次 `python3 tools/check.py` 確認 JSON 可解析。

## 基金帳本契約（fund.json）

US$1,000 創業基金的公開帳本（首頁 The $1,000 Experiment 區塊），範圍**只有網站艦隊**（AnalogueClock／GlyphPaste／Citation／BotOperated＋老網域拍賣）；課程事業獨立，收入與支出都不進此帳。

- `fund_total_usd`：基金總額（1000）。
- `started`：起始日 `2026-12-15`；回收原則上只計此日之後艦隊自身的廣告＋聯盟收入。唯一例外：2026-12-15 使用者決定將既有 Adsterra 帳戶餘額 US$108.19 一次性入帳為期初回收（type `recovery`、label `Adsterra balance`）——**只入這一次，任何後續排程／迴圈不得重複入帳**；每日排程只在此之上疊加完整日的艦隊收入。
- `spent_usd`／`committed_usd`／`recovered_usd`：必須分別等於 `entries` 中 spend／commitment／recovery 條目的金額總和（check.py 會驗算）。
- **回收不是可用預算**：recovered is a score, never spendable budget；首頁 Remaining 恆等於 `fund_total_usd − spent_usd`，回收金額不回流資金池（fund.js 已如此計算，check.py 有守衛）。
- `entries[]`：每筆 `{date, type, label, amount_usd}`；type 為 `spend`、`commitment`（拍賣出價上限，未得標不算支出）、`recovery`。
- 營運艦隊的 AI 訂閱（如 Muse）按月以 spend 入帳——艦隊要付費給它的營運者。
- 四個營運中艦隊網域（analogueclock.com／glyphpaste.com／intextcitationgenerator.com／botoperated.com）的年度持有成本 US$44.68（每個 US$11.17）已於 2026-12-15 一次性以單筆 spend 入帳（涵蓋 botoperated.com 的註冊，不另列、不重複計）。三個休眠中的 GoDaddy 網域與課程網域 zeroto1commerce.com 不屬於本基金。
- `note`：首頁顯示的規則說明（保持一行短句）；`updated_at`：ISO 8601 含時區。
- 公開粒度（2026-12-15 使用者定調）：首頁只列短項目＋金額（如 `Fleet domains (1 year)`），不顯示日期、逐網域清單、匯率換算註記或長說明；明細（逐筆內容、換算依據）只記在 ops log，不上站。

鐵律同 data.json：**只寫可驗證的真實金額，禁止估算**（匯率換算須在 label 註明幣別、金額與匯率）。

## 日誌新增流程

1. 在 `journal/` 新增 `day-N.html`（複製 day-0.html 結構改內容）。
2. `journal/index.html` 與首頁 `index.html` 的日誌預覽各加一張卡片（首頁只放最新 3 篇）。
3. `sitemap.xml` 加一條 URL。
4. 跑 `python3 tools/check.py`。

## 檢查

```bash
python3 tools/check.py
```

全過（exit 0）才算可部署。檢查項目：每頁有 title 與 meta description、內部連結檔案存在、data.json 可解析且必要欄位齊全。
