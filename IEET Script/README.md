# IEET Script — 電機系 IEET 問卷系統交接工具

這個資料夾放的是兩支「寒暑假處理 IEET 課程 / 學生資料」會用到的 Python 小工具，
交接給之後接手的助教（TA）。兩支都只用到 Python 標準庫，不需要額外安裝套件。
如果之後在工作的過程中，也可以直接在這個repo中新增其他自動化script來加速流程，希望未來每一屆都可以保持這個習慣，造福後人

| 檔案 | 一句話用途 |
|------|-----------|
| `convert_teacher_no.py` | 把課程檔裡的**教師姓名**轉成**教師編號 (teacher_no)**，產生能上傳伺服器給 `insert_course.php` 用的檔案 |
| `split_student_no.py` | 從曾助教寄來的名單裡**抽出所有學號**，自動產生一段設定密碼用的 SQL `UPDATE` 語法 |

---

## 環境需求

- Python 3.x（`py --version` 或 `python --version` 確認）
- 只用到標準庫 `re`，**不用 `pip install` 任何東西**
- 所有輸入 / 輸出檔預設都是 **UTF-8**

---

## 1. `convert_teacher_no.py` — 教師姓名 → 教師編號

### 為什麼需要它
`insert_course.php` 吃的格式是 `course_name | course_number | teacher_no`，
但曾助教每次寄來的課程檔給的是**教師姓名**，所以要先把姓名換成編號。

### 需要的輸入檔（放在**同一個資料夾**）
1. **`ieet_teacher.txt`** — 教師對照表（`教師編號 | 姓名 | 群組 | email`）。這份幾乎每年都一樣，通常不用動。
2. **`school_course_1142.txt`** — 曾助教寄來的課程檔，格式為每行 `課名<TAB>課號<TAB>老師`。
   `1142` 是學年期（114 學年第 2 學期），**每年檔名不一樣**。

### 執行
```bash
python convert_teacher_no.py
```

### 產出
- **`school_course_1142_updated.txt`**，每行格式 `課名 |課號 |教師編號`，可直接上傳伺服器執行 `insert_course.php`。
- 終端機會印出「成功處理 N 筆」；若有老師查不到編號，會另外列出清單提醒你人工確認。

### ⚠ 每年一定要改的地方
程式碼裡的檔名是**寫死的**。換學期時請打開 `convert_teacher_no.py`，把這兩個地方改成當年度的檔名：
```python
open('school_course_1142.txt', ...)          # ← 改成曾助教這次寄來的檔名
open('school_course_1142_updated.txt', ...)  # ← 輸出檔名，也要一起改
```
> 輸出檔名和伺服器上的檔名如果不一致，直接上傳 + 執行會出錯，記得改成伺服器要的名稱。

### ⚠ 編碼
輸出編碼 = 輸入編碼。目前輸入是 UTF-8，所以輸出也是 UTF-8。
**上傳前務必確認伺服器上 `insert_course.php` 讀檔的編碼也是 UTF-8**，兩邊不一致上傳後會變亂碼。
（若哪年改用 Big-5，把程式裡讀 / 寫檔的 `encoding` 改成 `cp950` 即可。）

### 查不到編號怎麼辦
代表 `ieet_teacher.txt` 裡漏了這位老師（可能是新進、外系或兼任）。
程式**不會擋下來**，該欄會保留中文名，並在最後把名字列出來，請人工補進 `ieet_teacher.txt` 後重跑一次。

---

## 2. `split_student_no.py` — 抽學號 → 產生設定密碼的 SQL

### 為什麼需要它
寒暑假曾助教會寄信來要求提供學生密碼，信裡是一堆「課名 / 課號 + 學號 / 姓名」。
這支程式把學號全部抓出來、去重，直接生成一段 `UPDATE` 語法，貼到 phpMyAdmin 就能改密碼。

### 使用步驟
1. 打開 `split_student_no.py`，把曾助教信裡的整段文字**貼到 `source_text = """ ... """` 中間**。
2. 執行：
   ```bash
   python split_student_no.py
   ```
3. 程式會印出：
   - 找到幾筆有效學號
   - 一段 `UPDATE student SET password = '您的新密碼' WHERE student_no IN (...)` 的 SQL。
4. 把 SQL 複製到 **phpMyAdmin** 執行。

### ⚠ 密碼要填「加密後」的
SQL 裡的 `'您的新密碼'` 請換成**加密後**的密碼。
（給曾助教的是加密前的明碼，寫進資料庫的要是加密後的，別填錯。）

### 學號辨識規則
目前用的正規式是 `^([A-Z][A-Z0-9]\d{7})\b`，也就是：
**第 1 碼英文 + 第 2 碼英文或數字 + 後接 7 碼數字，共 9 碼**（相容 `E24131005`、`NQ6121020`、`Q76121103` 等）。
> 若未來曾助教信件格式改變、學號規則不同，就要調整這行正規式。

---

## 交接注意事項

- **個資**：`split_student_no.py` 的 `source_text`、以及 `school_course_*.txt`、`ieet_teacher.txt` 都含有師生姓名 / 學號 / email。
  推上 GitHub 前請先確認 repo 為 **private**，或把這些真實資料清成範例，避免外洩。
- 兩支程式若有 bug 或可優化的地方，歡迎直接發 PR 一起維護，讓之後的學弟妹更快搞定這個雜務。
