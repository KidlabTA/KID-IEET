# 在寒暑假曾助教會寄信來要求提供學生的密碼，信件內會有每一個課程名稱、課程號碼、學生姓名、學生學號
# 格式如下:(請注意若未來曾助教寄信的格式有改可能需要修改程式碼)
# course_namme course_number
# student_no student_name
# 而這一份split_student.py主要會直接把學生的學號都切出來，並且自動生成一段SQL UPDATE語法，就可以直接複製貼上到phpMyAdmin裡面執行，請記得填入加密後的密碼，給曾助教是加密前的密碼
# 若這一份程式有BUG或是還有其他可以在優化的地方，可以直接發PR，希望大家能一起維護這一個功能，造福未來學弟妹能更快解決這個屎缺不要影響自己的正事

"""
UPDATE `student`
SET `password` = '新密碼'
WHERE `student_no` IN ('id', 'id');
"""

import re

# 將曾助教提供的.txt內容完整貼在下方的 """ 之間
# 之後就只要把曾助教給的檔案複製並貼到source_text=""" .... """ 內即可
# 下面只是格式範例(非真實學生資料)，請整段覆蓋成曾助教這次寄來的內容再執行。
source_text = """
工程數學（一） E2206101(2)
E24131752 王小明
E24123159 陳大文

機率與統計 E2208002  (2)
E14124153 林某某
E24081072 張某某
"""


def generate_sql(text):
    # 1. 將文字切分成一行一行
    lines = text.splitlines()
    student_ids = []

    # 2. 逐行檢查
    # 新的萬用正規表示式：
    # ^           : 鎖定行首 (避開躲在課程名稱後面的代碼)
    # [A-Z]       : 第 1 碼必為英文
    # [A-Z0-9]    : 第 2 碼可是英文或數字 (相容 NQ... 和 Q7...)
    # \d{7}       : 後面緊接 7 個數字
    # \b          : 邊界 (確保後面沒有多餘字元，卡死總長度為 9)
    regex_pattern = r'^([A-Z][A-Z0-9]\d{7})\b'

    for line in lines:
        clean_line = line.strip()
        match = re.match(regex_pattern, clean_line)

        if match:
            student_ids.append(match.group(1))

    # 3. 去除重複並排序
    unique_ids = sorted(list(set(student_ids)))

    # 4. 統計與輸出
    print(f"處理完成！共發現 {len(unique_ids)} 筆有效學號。")
    print("-" * 30)

    if len(unique_ids) == 0:
        print("警告：沒有找到任何學號。")
        return

    # 5. 生成 SQL
    ids_string = ", ".join([f"'{sid}'" for sid in unique_ids])
    sql_query = f"UPDATE `student` \nSET `password` = '新密碼(請自行填寫，注意要填入SHA-1加密後的密文)' \nWHERE `student_no` IN (\n{ids_string}\n);"
    # 新密碼就是你自己要填入你要改的密碼，記得要先用SHA1加密，填入密文在資料庫系統，並且給曾助教的要用加密前的明文
    print("請複製下方的 SQL 指令：\n")
    print(sql_query)


if __name__ == "__main__":
    generate_sql(source_text)
