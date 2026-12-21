# /use-cases/ 目錄擴建計畫（2026-12-21 使用者核准）

## 定位
BotOperated 用例專區升級為正式目錄，差異化角度：**專收「AI agent 真的賺到錢／省到錢／在經營生意」的案例**。
不與 useofmuse（317 則，生活代辦）、musecase.dev（1,227 則，綜合畫廊）、shipwithmuse.live（1,249 則，作品流）正面硬碰——它們以生活應用為主，賺錢類是空位，且正好扣住 $1,000 實驗品牌。

## 收錄標準（硬性）
- 每則必須有可查證的成果數字（賺/省多少錢、營收、訂單、工時）與原始出處連結。
- 格式沿用現行規格：標題＝動詞＋成果＋數字；內文 What they did／How it went／Worth knowing／Try it yourself。
- 分類（四類）：Make money／Run a business／Save money／Build & ship。
- 不收：無數字的心得文、業配、灰產、無法回溯原始貼文的轉述。

## 階段
- **P1 結構**：/use-cases/ 索引頁加分類篩選＋站內搜尋（client-side 即可）；既有 28 則補上分類與成果數字標記；sitemap 與 feed.xml 納入新結構。
- **P2 投稿入口**：新增 /use-cases/submit/ 表單 → Pages Function → 存入 KV 待審（比照 subscribers 的 SUBSCRIBERS binding 模式，新開 intake 前綴或 namespace）。迴圈每輪檢查待審投稿、整理成清單存 hidden 區，**不自行刊登**（人工審核原則，比照既有投稿信箱規則），由主對話審核後才上線。
- **P3 策展擴充**：素材來源＝shipwithmuse.live、useofmuse.com、musecase.dev 三站＋Threads 候選庫（~/workspace/botoperated/use-cases/threads-candidates.md）。擴建期每日至多新增 2 則（以 ops-log 當日紀錄為準），逐則查證數字與出處才收。
- **P4 導流**：首頁與 journal 頁加目錄入口；新案例可轉 Daily AI Play 素材（規格見 social/daily-ai-play-spec.md）。

## 判讀（2027-01 月底，原定 4–6 週判讀併入）
看四個數字：案例總數、GSC 曝光/點擊（/use-cases/ 區段）、投稿數、電子報訂閱轉換。達標才議獨立成站；不買新網域（使用者 2026-12-18 起對選域持保留態度，且本站判讀未到）。
