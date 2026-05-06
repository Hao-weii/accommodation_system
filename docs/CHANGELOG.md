# 變更記錄 (Changelog)

## 2026-05-06 — 安全性與環境設定改善

本次更新聚焦於移除硬編碼的敏感資訊、補強生產環境安全標頭，並簡化首次啟動流程。

### 🔐 安全性修正

#### 1. 移除硬編碼的密鑰與密碼
- [`accommodation_system/settings.py`](../accommodation_system/settings.py)
  - `SECRET_KEY`：移除原始碼中的預設值，改由 `DJANGO_SECRET_KEY` 環境變數讀取，未設定時直接 `RuntimeError`。
  - `DB_PASSWORD`：原本硬編碼 `11246062`（出現在 default DB、classicmodels DB、test DB 三處），全部改由環境變數讀取。
  - `DB_USER` / `DB_HOST` / `DB_PORT` / `DB_NAME` / `TEST_DB_NAME`：一併參數化。

#### 2. DEBUG 與允許主機改用環境變數
- `DEBUG` → 由 `DJANGO_DEBUG` 控制，**預設 `False`**（原本寫死 `True`）。
- `ALLOWED_HOSTS` → 由 `DJANGO_ALLOWED_HOSTS`（逗號分隔）讀取；DEBUG 模式下若未設定會自動填入 `localhost,127.0.0.1`。

#### 3. CORS / CSRF 收緊
- `CORS_ALLOWED_ORIGINS` 從 `CORS_ALLOWED_ORIGINS` 環境變數讀取。
- 新增 `CSRF_TRUSTED_ORIGINS` 環境變數支援。

#### 4. 生產環境安全標頭（DEBUG=False 時自動啟用）
| 設定 | 值 |
| :--- | :--- |
| `SECURE_SSL_REDIRECT` | `True`（可由 env 覆蓋） |
| `SESSION_COOKIE_SECURE` | `True` |
| `CSRF_COOKIE_SECURE` | `True` |
| `SECURE_HSTS_SECONDS` | `31536000`（1 年，可由 env 覆蓋） |
| `SECURE_HSTS_INCLUDE_SUBDOMAINS` | `True` |
| `SECURE_HSTS_PRELOAD` | `True` |
| `SECURE_CONTENT_TYPE_NOSNIFF` | `True` |
| `SECURE_REFERRER_POLICY` | `same-origin` |
| `X_FRAME_OPTIONS` | `DENY` |
| `SECURE_PROXY_SSL_HEADER` | `('HTTP_X_FORWARDED_PROTO', 'https')` |

### 🛠 設定流程改善

#### 5. 支援 SQLite / MySQL 切換
- 新增 `DB_ENGINE` 環境變數（`sqlite` 或 `mysql`，**預設 `sqlite`**）。
- SQLite 模式不需要安裝 MySQL 服務，適合本機開發與快速啟動。
- MySQL 模式才會強制要求 `DB_PASSWORD`。

#### 6. `python-dotenv` 整合
- [`requirements.txt`](../requirements.txt) 新增 `python-dotenv==1.0.1`。
- `settings.py` 啟動時自動載入專案根目錄的 `.env`（套件未安裝時靜默略過，不會中斷）。

#### 7. `requirements.txt` 編碼修正
- 從 **UTF-16 LE + BOM + CRLF** 改為 **UTF-8 + LF**，避免 `pip install` 在某些環境下解析失敗。

### 📁 新增檔案

| 檔案 | 用途 |
| :--- | :--- |
| [`.env.example`](../.env.example) | 環境變數範本，含每個欄位說明與 `SECRET_KEY` 產生指令 |
| [`.gitignore`](../.gitignore) | 排除 `.env`、`venv/`、`__pycache__/`、`logs/`、`media/`、`db.sqlite3` 等 |
| [`docs/CHANGELOG.md`](CHANGELOG.md) | 本檔案 |
| [`properties/management/commands/ensure_placeholder_images.py`](../properties/management/commands/ensure_placeholder_images.py) | 首頁占位圖建立指令 |

### ♻️ 重構

#### 8. 首頁 view 移除副作用
- [`accommodation_system/urls.py`](../accommodation_system/urls.py) 的 `home` view 原本每次請求都會檢查並建立占位圖檔（含 `os.makedirs` + 寫入 5 個檔案）。
- 已將該邏輯抽出到 management command：
  ```bash
  python manage.py ensure_placeholder_images
  ```
- 此指令只需在首次部署或新環境執行一次即可。

### ⚠️ 破壞性變更

升級後**必須**做以下其中一項，否則 Django 啟動會失敗：

1. **建立 `.env`**：`Copy-Item .env.example .env`，填入 `DJANGO_SECRET_KEY`（必填）與資料庫設定。
2. **設定環境變數**：在 shell 或部署環境中匯出 `DJANGO_SECRET_KEY`，使用 MySQL 時還需 `DB_PASSWORD` 和 `DB_ENGINE=mysql`。

### 🔄 從舊版升級的步驟

```powershell
# 1. 拉新版
git pull

# 2. 升級依賴
pip install -r requirements.txt

# 3. 建立 .env
Copy-Item .env.example .env

# 4. 產生 SECRET_KEY
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
# 把輸出貼到 .env 的 DJANGO_SECRET_KEY

# 5. 啟動驗證
python manage.py check
python manage.py runserver
```

---

## 2026-05-06 — 首次啟動疑難排解 (Lessons Learned)

本次協助使用者首次啟動專案時遇到並解決的問題，紀錄於此供之後參考。

### A. Python 3.14 venv 卡住

**症狀**：`python -m venv venv` 卡住超過 1 分鐘無回應。

**根因**：使用者預設 Python 為 3.14.4（2025 年 10 月剛發佈），其 pip bootstrap 速度慢且許多套件（`mysqlclient`、`pandas` 等）尚無 cp314 預編譯 wheel。

**解法**：改用 Python 3.11 建立 venv：
```powershell
py -3.11 -m venv venv
```

### B. py launcher 顯示 3.12 但執行失敗

**症狀**：`py -3.12 --version` 報 "Unable to create process"。

**根因**：Python 3.12 已從磁碟刪除（`C:\Users\User\AppData\Local\Programs\Python\Python312\python.exe` 不存在），但 py launcher 註冊表項仍保留。

**解法**：直接改用實際存在的 Python 3.11；或重新安裝 3.12 修復註冊。

### C. 沒安裝 MySQL

**症狀**：`Get-Service MySQL*` 無輸出、`mysql` 指令找不到、3306 port 未被占用。

**解法**：本次採用 SQLite（在 `.env` 設 `DB_ENGINE=sqlite`），免裝資料庫服務即可開發。後續若需 MySQL 環境再裝 [MySQL Installer](https://dev.mysql.com/downloads/installer/)。

### D. `migrate` 失敗：`Dependency on app with no migrations: users`

**症狀**：
```
ValueError: Dependency on app with no migrations: users
```

**根因**：`AUTH_USER_MODEL = 'users.User'` 讓 Django 內建 `auth` migration 對 `users` 產生「外部依賴」，但 `users/migrations/` 只有 `__init__.py`，沒有實際 migration 檔。

**解法**：先跑 `makemigrations`，特別是 `users` 必須最先建（其他 app 的 FK 都指向它）：
```powershell
python manage.py makemigrations users
python manage.py makemigrations properties
python manage.py makemigrations
python manage.py migrate
```

### E. management command 找不到

**症狀**：`Unknown command: 'ensure_placeholder_images'`。

**根因**：command 檔放在 `accommodation_system/management/commands/`，但 project package 不在 `INSTALLED_APPS`，Django 不會掃描。

**解法**：搬到 `properties/management/commands/`（或任一已註冊的 app 底下）。
