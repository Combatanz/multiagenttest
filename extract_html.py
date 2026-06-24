import re

# 从原始文件中提取 HTML base64
with open('app_integrated.py', 'r', encoding='utf-8') as f:
    content = f.read()

match = re.search(r'_HTML_B64 = "([^"]+)"', content)
if match:
    b64_str = match.group(1)
    print(f"✅ 提取成功，长度：{len(b64_str)} 字符")
    
    # 保存到临时文件
    with open('html_b64.txt', 'w', encoding='utf-8') as out:
        out.write(b64_str)
    print("✅ 已保存到 html_b64.txt")
else:
    print("❌ 未找到 _HTML_B64")
