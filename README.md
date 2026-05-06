# 共享住宿訂房管理系統

![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)
![Django](https://img.shields.io/badge/Django-5.2-green.svg)
![Django REST Framework](https://img.shields.io/badge/DRF-3.16-red.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

共享住宿訂房管理系統是一個以 Django 開發的住宿服務平台，提供房東與旅客之間的房源瀏覽、預訂管理、評價互動與支付相關功能。

## 專案簡介
本專案為課程實作專案，主題為共享住宿訂房管理系統，目標是練習從需求分析、資料庫設計到系統開發的完整流程。  
專案以 Django 為核心，整合前後端功能與資料庫應用，實作住宿平台中常見的房源管理、訂房流程與使用者互動功能。  
透過此專案，我實際累積了 Web 系統開發、模組整合與資料庫設計的基礎實作經驗。

## 我在專案中的內容
本專案為課程小組實作，我主要負責 Django 系統開發與功能整合，另一位組員負責 GCP 部署。  
在開發過程中，我實作了使用者、房源與訂房相關模組，並累積前後端整合與資料庫應用的基礎開發經驗。

## 主要功能

- **用戶系統**
  - 多角色支援 (房客 / 房東)
  - 個人資料管理與 Cropper.js 整合的頭像裁切上傳
  - E-mail 及手機號碼驗證機制
  - 安全的密碼雜湊與重設流程
  - 基於 Session 與 Token 的身份驗證

- **房源管理 (房東)**
  - 房源的建立、讀取、更新、刪除 (CRUD)
  - 多圖片上傳與管理
  - 價格與可用性日曆設定

- **預訂與互動 (房客)**
  - 依據日期、地點、人數搜尋房源
  - 完整的預訂流程與狀態追蹤
  - 針對住宿體驗留下評價與評分
  - 收藏喜愛的房源

## 使用技術

| 類別 | 技術 |
| :--- | :--- |
| **後端** | Django 5.2, Django REST Framework 3.16 |
| **資料庫** | MySQL (utf8mb4) |
| **前端** | HTML5, CSS3, JavaScript, Bootstrap 5, jQuery |
| **API 與文件** | RESTful API, drf-spectacular |
| **設定管理** | python-dotenv（透過 `.env` 載入環境變數） |
| **其他工具** | Cropper.js, SweetAlert2, Font Awesome |

## 專案結構

```
accommodation_system/
├── accommodation_system/  # Django 專案主設定
├── users/                 # 用戶管理 App
├── properties/            # 房源管理 App
├── bookings/              # 預訂管理 App
├── reviews/               # 評價系統 App
├── payments/              # 支付處理 App
├── favorites/             # 收藏功能 App
├── static/                # 靜態檔案 (CSS, JS, Images)
├── media/                 # 用戶上傳的媒體檔案
├── templates/             # 全域 HTML 模板
└── manage.py
```

## 安裝與設定 (Installation & Setup)

請遵循以下步驟來設定您的本地開發環境。

### 1. 前置需求

- [Python 3.12+](https://www.python.org/)
- [Git](https://git-scm.com/)
- [MySQL](https://www.mysql.com/) 或 MariaDB 資料庫服務

### 2. 下載專案

```bash
git clone https://github.com/Hao-weii/accommodation_system.git
cd accommodation_system
```

### 3. 設定虛擬環境

強烈建議在虛擬環境中安裝依賴，以避免套件版本衝突。

```bash
# 建立虛擬環境
python -m venv venv

# 啟用虛擬環境
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 4. 安裝依賴套件

```bash
pip install -r requirements.txt
```

### 5. 設定環境變數

本專案使用環境變數來管理敏感資訊，啟動時若 `DJANGO_SECRET_KEY` 或 `DB_PASSWORD` 未設定將直接拋出錯誤，請務必填寫。

```bash
# 複製範例檔案
cp .env.example .env
```

開啟 `.env` 並至少填入以下欄位：

| 變數 | 說明 |
| :--- | :--- |
| `DJANGO_SECRET_KEY` | **必填**。可用以下指令產生：`python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"` |
| `DJANGO_DEBUG` | 開發 `True`，正式環境 `False` |
| `DJANGO_ALLOWED_HOSTS` | 以逗號分隔，例如 `localhost,127.0.0.1,example.com` |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` / `DB_HOST` / `DB_PORT` | MySQL 連線資訊，**`DB_PASSWORD` 必填** |
| `CORS_ALLOWED_ORIGINS` / `CSRF_TRUSTED_ORIGINS` | 正式環境部署時填入前端網域 |

> 當 `DJANGO_DEBUG=False` 時，會自動啟用 HTTPS 重導、HSTS、Secure Cookie、`X-Frame-Options=DENY` 等安全標頭，請確認反向代理已正確設定 HTTPS。

### 6. 建立資料庫

登入您的 MySQL / MariaDB，並建立一個新的資料庫。

```sql
CREATE DATABASE accommodation_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```
> **注意**: 此處的資料庫名稱 `accommodation_system` 必須與 `accommodation_system/settings.py` 中的設定一致。

### 7. 執行資料庫遷移

Django 將會根據 models 在您的資料庫中建立所有必要的資料表。

```bash
python manage.py migrate
```

### 8. (可選) 匯入初始資料

如果您有提供資料備份檔 (例如 `database_dump.yaml`)，可使用以下指令匯入：

```bash
python manage.py loaddata database_dump.yaml
```

### 9. 建立超級使用者

此帳號將用於登入 Django 管理後台。

```bash
python manage.py createsuperuser
```

### 10. (首次啟動) 建立首頁占位圖

首頁所需的占位圖片只需建立一次，請執行：

```bash
python manage.py ensure_placeholder_images
```

### 11. 啟動開發伺服器

```bash
python manage.py runserver
```

恭喜！現在您可以開啟瀏覽器，並訪問 `http://127.0.0.1:8000` 來查看您的應用程式。

## API 文件

本專案使用 `drf-spectacular` 自動產生 API 文件。啟動伺服器後，您可以訪問以下路徑查看：

- **Swagger UI**: `http://127.0.0.1:8000/api/docs/`
- **ReDoc**: `http://127.0.0.1:8000/api/redoc/`
- **OpenAPI Schema**: `http://127.0.0.1:8000/api/schema/`

## 常見問題 (Troubleshooting)

### Q1. `python -m venv venv` 卡住超過 1 分鐘
通常是 Python 版本太新（如 3.14）導致 pip bootstrap 緩慢、套件無 wheel。改用 Python 3.11/3.12：
```powershell
py -3.11 -m venv venv
```

### Q2. 啟動時 `RuntimeError: DJANGO_SECRET_KEY environment variable is not set`
表示沒有 `.env` 或未填入 SECRET_KEY。執行：
```powershell
Copy-Item .env.example .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```
把產生的字串填到 `.env` 的 `DJANGO_SECRET_KEY=`。

### Q3. `migrate` 報錯 `Dependency on app with no migrations: users`
表示 migration 檔還沒產生。`users` 必須最先建（其他 app 的 FK 都指向它）：
```powershell
python manage.py makemigrations users
python manage.py makemigrations properties
python manage.py makemigrations
python manage.py migrate
```

### Q4. 沒安裝 MySQL 也想啟動
在 `.env` 設定：
```
DB_ENGINE=sqlite
```
專案會自動建立 `db.sqlite3` 於專案根目錄，免裝任何資料庫服務。

### Q5. `mysqlclient` 安裝失敗
若出現 `Microsoft Visual C++ 14.0 or greater is required`，表示沒有對應的預編譯 wheel。請確認使用 Python 3.11 / 3.12，或安裝 [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)。

### Q6. Custom management command 找不到
管理指令必須放在 **已註冊於 `INSTALLED_APPS` 的 app** 底下（例如 `properties/management/commands/`），而不是 project package 本身。

> 更詳細的變更記錄請見 [`docs/CHANGELOG.md`](docs/CHANGELOG.md)。

## 授權 (License)

本專案採用 [MIT License](https://opensource.org/licenses/MIT) 授權。
