import re
import json
import requests
from bs4 import BeautifulSoup
from tabulate import tabulate

def read_account_info(file_path="account.txt"):
    authen = {}

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if "：" in line:
                key, value = line.split("：", 1)
            elif ":" in line:
                key, value = line.split(":", 1)
            key = key.strip()
            value = value.strip()
            if key == "账号": authen["username"] = value
            elif key == "密码": authen["password"] = value
    return authen

authen = read_account_info("account.txt")

session = requests.Session()

headers = {
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 26_1_0 like Mac OS X) AppleWebKit/537.36 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.67.3000(0x2800433A) NetType/WIFI Language/zh_CN",
    "Referer": "https://app.buaa.edu.cn/"
}

def get_web(url):
    try:
        page =session.get(url, headers=headers, timeout=10)
        return page
    except requests.exceptions.Timeout:
        print("界面超时，请重试。")
        exit(0)

login_page = get_web("https://sso.buaa.edu.cn/login")
soup = BeautifulSoup(login_page.text, 'html.parser')
execution_input = soup.find('input', {'name': 'execution'})
execution_value = execution_input.get('value', '')
login_data = {
    'username': authen['username'],
    'password': authen['password'],
    'type': 'username_password',
    'submit': 'LOGIN',
    '_eventId': 'submit',
    'execution': execution_value
}

session.post("https://sso.buaa.edu.cn/login", data=login_data)
base_url = "https://app.buaa.edu.cn/buaascore/wap/default/index"
rep=session.post(base_url, headers=headers, timeout=10)

if  __name__ == "__main__":
    soup = BeautifulSoup(rep.text, "html.parser")
    options = soup.select("#names option")
    selected_index = 0
    terms = []
    for i, opt in enumerate(options):
        value = opt.get("value")
        text = opt.text.strip()
        if not value:
            continue
        year, xq = value.rsplit("-", 1)
        terms.append({
            "year": year,
            "xq": xq,
            "selected": opt.has_attr("selected")
        })
    for i, term in enumerate(terms):
        if term["selected"]:
            selected_index = i
            break
    terms_desc = terms[selected_index::-1]

    XFC = 0
    table_data = []

    for item in terms_desc:
        xueqi={
            'year':item['year'],
            'xq':item['xq'],
        }
        c = session.post(base_url, headers=headers, timeout=10, data=xueqi)

        pattern = r'list:\s*(\[.*?\]),'
        match = re.search(pattern, c.text, re.DOTALL)
        if match:
            json_str = match.group(1)

            try:
                grade_list = json.loads(json_str)

            except json.JSONDecodeError as e:
                print(f"JSON 解析失败: {e}")
                exit()

            if grade_list == []:
                continue
        else:
            print("未找到成绩数据列表。")
            exit()

        pa = r'gpa:\s*(\'.*?\')'
        gpa = ((re.search(pa, c.text, re.DOTALL)).group(1))[1:-1]
        for course in grade_list:
            XFC = XFC + float(course['xf'])
            xueqi=f"{course['year']}学年第{course['xq']}学期"
            if course['fslx'] == "百分制":
                jd = 4 - 3 * (100 - float(course['kccj'])) ** 2 / 1600
                table_data.append([xueqi,course['kcmc'], course['xf'], course['kccj'], f"{jd:.2f}"])
            else:
                table_data.append([xueqi,course['kcmc'], course['xf'], course['kccj']])

    session.close()

    head = ["学期", "课程名称", "学分", "成绩", "绩点"]
    print(tabulate(table_data, headers=head, tablefmt="fancy_grid"))
    print(f"已修学分：{XFC}")
    print(f"绩点：{gpa}")
