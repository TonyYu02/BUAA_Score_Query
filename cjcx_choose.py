from cjcx import *

xueqi = {
        'xq': '2',
        'year': '2025-2026',
    }

#===============================以下不要修改===================================#

if __name__ == "__main__":

    c = session.post(base_url, headers=headers, timeout=10, data=xueqi)
    session.close()

    pattern = r'list:\s*(\[.*?\]),'
    match = re.search(pattern, c.text, re.DOTALL)
    if match:
        json_str = match.group(1)
        try:
            grade_list = json.loads(json_str)

        except json.JSONDecodeError as e:
            print(f"JSON 解析失败: {e}")
            exit()
    else:
        print("未找到成绩数据列表。")
        exit()

    pa = r'gpa:\s*(\'.*?\')'
    gpa = ((re.search(pa, c.text, re.DOTALL)).group(1))[1:-1]

    XFC = 0
    table_data = []
    for course in grade_list:
        XFC = XFC + float(course['xf'])
        xueqi = f"{course['year']}学年第{course['xq']}学期"
        if course['fslx'] == "百分制":
            jd = 4 - 3 * (100 - float(course['kccj'])) ** 2 / 1600
            table_data.append([xueqi, course['kcmc'], course['xf'], course['kccj'], f"{jd:.2f}"])
        else:
            table_data.append([xueqi, course['kcmc'], course['xf'], course['kccj']])
    head = ["学期", "课程名称", "学分", "成绩", "绩点"]
    print(tabulate(table_data, headers=head, tablefmt="fancy_grid"))
    print(f"本学期已修学分：{XFC}")