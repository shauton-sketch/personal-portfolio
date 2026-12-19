# 個人作品集網站（Python + FastAPI + Jinja2）

溫暖清新雜誌風（Editorial）的雙語個人作品集與履歷網站。  
**免資料庫、免外部 API、內容全部由 JSON 管理**，可輕鬆推送至 GitHub 並部署到 Vercel。

## 專案結構

```text
.
├── api/
│   └── index.py            # Vercel Serverless 入口（匯出 FastAPI app）
├── app/
│   ├── main.py             # 路由、Jinja2 模板、SEO 與 404 處理
│   └── content.py          # 雙語 JSON 讀取與快取（本機改檔免重啟）
├── data/
│   ├── zh.json             # 繁體中文內容（姓名、作品、經歷、技能、社群）
│   └── en.json             # 英文內容（與 zh.json 結構對應）
├── public/
│   └── static/             # 靜態資源（Vercel 自動由 Edge CDN 派送）
│       ├── css/style.css
│       ├── js/main.js
│       └── images/favicon.svg
├── templates/              # Jinja2 HTML 模板
│   ├── base.html
│   ├── home.html
│   ├── project.html
│   ├── 404.html
│   └── _cover.html         # 作品集幾何封面 SVG Macro
├── main.py                 # 本機開發啟動入口
├── requirements.txt        # Python 套件相依清單
├── vercel.json             # Vercel 路由規則
├── .python-version         # 指定 Vercel Python 版本（3.12）
└── .gitignore
```

## 1. 本機啟動與預覽

```powershell
# 建立並啟用虛擬環境（Windows PowerShell）
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 安裝依賴
pip install -r requirements.txt

# 啟動開發伺服器
uvicorn main:app --reload
```

打開瀏覽器前往：
- 繁體中文：`http://127.0.0.1:8000/zh`
- 英文：`http://127.0.0.1:8000/en`
- 健康檢查：`http://127.0.0.1:8000/api/health`
- 網站地圖：`http://127.0.0.1:8000/sitemap.xml`

> 本機開發時修改 `data/zh.json` 或 `data/en.json` 後，直接重新整理瀏覽器就能看到最新內容。

## 2. 如何換成你自己的內容

只需要編輯兩個檔案（不用改 HTML 或 Python）：
- `data/zh.json`（繁體中文）
- `data/en.json`（英文）

重點欄位：
- `site.name` / `site.monogram` / `site.email`：名字、圓形徽章縮寫、聯絡信箱
- `projects`：作品陣列；兩語系請保留相同的 `slug`，切換語言才會留在同一件作品！
  - `cover_theme` 可選：`terracotta`、`sage`、`ochre`、`slate`
  - `cover_motif` 可選：`circles`、`arch`、`grid`、`lines`
- `experience` / `skills` / `contact.socials`：經歷、技能分組與社群連結

若想替換成真實照片，把圖片放進 `public/static/images/`，即可透過 `/static/images/檔名` 引用。

## 3. 上傳到 GitHub

```powershell
git init
git add .
git commit -m "Initial portfolio site with FastAPI and Jinja2"
git branch -M main
git remote add origin https://github.com/<你的帳號>/<你的repo名稱>.git
git push -u origin main
```

## 4. 部署到 Vercel

1. 登入 [Vercel](https://vercel.com/)。
2. 點擊 **Add New → Project**，選擇剛剛推送的 GitHub repository。
3. **Framework Preset** 維持自動偵測（或選擇 FastAPI / Other），不需填寫複雜的 build command。
4. 點擊 **Deploy** 即可完成上線！
5. 之後每次 `git push` 到 `main` 分支，Vercel 都會自動重新部署。

## 路由一覽

| 路徑 | 說明 |
| --- | --- |
| `/` | 自動導向 `/zh` |
| `/zh`、`/en` | 雙語單頁總覽 |
| `/zh/projects/{slug}`、`/en/projects/{slug}` | 專案獨立詳情頁 |
| `/api/health` | 健康檢查 JSON |
| `/robots.txt`、`/sitemap.xml` | 動態 SEO 設定檔 |
