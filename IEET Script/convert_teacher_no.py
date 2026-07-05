# 由於inert_course.php的寫法是 course_name | course_number | teacher_no
# 而每一次曾助教寄信來都是給teacher_name，所以需要一個轉換的程式來將teacher_name轉換成teacher_no
# 所以這一份convert_teacher_no.py主要是會進行兩個檔案的比對並輸出一個轉換好的檔案，可以直接上傳到伺服器上(請記得改名，每年的年份不一樣)然後執行insert_course.php
# 很重要再說一次，請記得改檔名!! 只有ieet_teacher.txt不會變，曾助教寄來的檔案名稱也不一樣，並且這個程式輸出的檔名是"school_course_1142_updated" 這和伺服器上的不一致，直接上傳+執行會導致BUG 請記得改成符合的名稱
# 若這一份程式有BUG或是還有其他可以在優化的地方，修改並共同維護repo，希望大家能一起維護這一個功能，造福未來學弟妹能更快解決這個屎缺不要影響自己的正事
#
# ── 編碼說明（很重要，上傳前務必自己確認一次）──────────────────
# 目前輸入的 ieet_teacher.txt、曾助教寄來的課程檔，以及本程式輸出的檔案，全部都是 UTF-8 (無 BOM)。
# 讀檔用 encoding='utf-8-sig'、寫檔用 encoding='utf-8'，規則就是「輸入是什麼編碼，輸出就是什麼編碼」：
#   - 輸入是 UTF-8 → 輸出 UTF-8（utf-8-sig 讀「有無 BOM」都可以，避免有人用記事本/Excel另存後多了 BOM 害第一位老師被吃掉）
#   - 輸入是 Big-5 → 請把底下讀檔的 encoding 改成 'cp950'(Windows 版 Big-5)、寫檔也改 'cp950'，輸出就會是 Big-5
#   !!上傳前請務必先確認「伺服器上 insert_course.php 吃的編碼」跟「本程式輸出的編碼」是同一種。!!
#   例如本程式現在輸出 UTF-8，就要去確認伺服器那邊也是以 UTF-8 讀檔；兩邊編碼不一致上傳後會變亂碼。


import re

# 教師編號的開頭樣式：一個以上的英文字母、緊接著一個數字，例如 E2015、A5005、Q161700。
# 用它來判斷「這一行是不是一筆新的老師資料的開頭」。
TEACHER_ID_HEAD = re.compile(r'^[A-Za-z]+\d')

# 判斷一段字串裡有沒有中文字（用來認出老師姓名那一欄）。


def has_chinese(text):
    return any('一' <= c <= '鿿' for c in text)


def build_teacher_mapping(teacher_file):
    """讀 ieet_teacher.txt，回傳 {teacher_name: teacher_no} 的對照表。

    檔案裡每位老師一行，欄位之間用 '|' 或空白/Tab 隔開，格式並不統一
    （有的 'E2121   |謝旻甫'、有的 'E2137\t|林中一'、有的甚至只有 'E2114 江孟學'）。
    因為切欄位時把「任何空白或 '|'」都當分隔符，所以間隔幾個空格、用不用 Tab 都沒差。
    """
    # 第一步：先把實體行整理成「一位老師一筆」。
    # 只要某行是以教師編號開頭(TEACHER_ID_HEAD)，就當成新的一筆；
    # 否則視為上一筆被折行切下來的續行，接回上一筆。這樣就不會像舊版那樣把下一位老師吃掉。
    records = []
    with open(teacher_file, 'r', encoding='utf-8-sig') as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line:
                continue
            if TEACHER_ID_HEAD.match(line):
                records.append(line)
            elif records:
                records[-1] += ' ' + line

    # 第二步：每一筆取「第一個欄位當編號、第一個含中文的欄位當姓名」。
    mapping = {}
    for record in records:
        fields = [p for p in re.split(r'\||\s+', record) if p]
        teacher_no = fields[0]
        teacher_name = next((f for f in fields[1:] if has_chinese(f)), None)
        if teacher_name:
            # 同名老師理論上不會出現；萬一出現(對照表裡同一個中文名有兩個編號)先提醒，避免後者默默蓋掉前者。
            if teacher_name in mapping and mapping[teacher_name] != teacher_no:
                print(f"!! 注意：教師姓名「{teacher_name}」對應到兩個編號 {mapping[teacher_name]} 與 {teacher_no}，"
                      f"後者會覆蓋前者，請人工確認 ieet_teacher.txt")
            mapping[teacher_name] = teacher_no
    return mapping


def convert_teacher_name(teacher_name, mapping, unmatched):
    """把課程檔裡的老師欄轉成編號。合開課會用 '*' 串多位老師，逐一轉。
    對照表查不到的老師，保留原本的中文名，並把名字記到 unmatched 供最後提醒。"""
    result = []
    for name in teacher_name.split('*'):
        name = name.strip()
        if name in mapping:
            result.append(mapping[name])
        else:
            result.append(name)          # 查無編號 → 保留原名
            if has_chinese(name):        # 只把中文人名列入警告，避免把已是編號的欄位也算進去
                unmatched.append(name)
    return '*'.join(result)


def process_course_and_teachers():
    teacher_mapping = build_teacher_mapping('ieet_teacher.txt')

    output_lines = []
    unmatched = []   # 收集所有「查不到編號」的老師，最後一次印出來提醒人工處理
    skipped = []     # 收集欄位不足、被跳過的行，最後提醒（免得課程默默消失在輸出裡）
    with open('school_course_1142.txt', 'r', encoding='utf-8-sig') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            # 曾助教的課程檔是用 Tab 分三欄：「課名<TAB>課號<TAB>老師」。
            # 直接用 Tab 切，就算課名中間有空白、或合開老師的 '*' 前後有空白，都不會被切錯。
            parts = [p.strip() for p in line.split('\t') if p.strip()]
            if len(parts) < 3:
                skipped.append(line)      # 欄位不足，可能是格式跑掉或漏填老師，記下來提醒
                continue
            course_name = parts[0]
            course_number = parts[1]
            teacher_name = parts[2]

            mapped_teacher = convert_teacher_name(
                teacher_name, teacher_mapping, unmatched)

            # insert_course.php 吃的格式是「課名 |課號 |教師編號」，在課號和老師前面各補一個 '|'。
            output_lines.append(
                f"{course_name} |{course_number} |{mapped_teacher}")

    # 輸出檔一樣是 UTF-8（跟輸入一致）。記得依當年度改檔名再上傳。
    with open('school_course_1142_updated.txt', 'w', encoding='utf-8') as f:
        for line in output_lines:
            f.write(line + '\n')

    print(f"成功處理 {len(output_lines)} 筆課程資料！")

    # 把查不到編號的老師列出來。通常代表 ieet_teacher.txt 裡漏了這個人，
    # 需要人工補資料，或確認是不是外系/兼任老師。輸出檔裡這些欄位會保留中文名。
    if unmatched:
        print(f"\n!! 有 {len(set(unmatched))} 位老師查不到編號，請人工確認（輸出檔中仍為中文名）：")
        for name in sorted(set(unmatched)):
            print(f"   - {name}")

    # 欄位不足被跳過的行也提醒一下，這些課程不會出現在輸出檔裡。
    if skipped:
        print(f"\n!! 有 {len(skipped)} 行欄位不足被跳過（未寫進輸出檔），請確認格式：")
        for line in skipped:
            print(f"   - {line}")


if __name__ == '__main__':
    process_course_and_teachers()


# 修正紀錄
# 舊版用一行 re.sub(r'\|\s*\n\s*', '| ', content) 想把「被折行切斷的資料」接回來，
# 但 ieet_teacher.txt 裡有很多老師的 email 欄是空的、整行以 '|' 結尾（例如 "E2137 |林中一 |ctl |"），
# 這個 re.sub 會把「下一位老師」整段黏到上一行去，導致下一位老師沒被登記進對照表。
# 實測有 4 位老師(李順裕/江孟學/李清庭/陳進興)因此被吃掉，轉換時就會保留中文名沒轉成編號。
# 新版改成「逐行判斷是不是新的一筆」來接行，就不會誤黏了；細節見 build_teacher_mapping()。
