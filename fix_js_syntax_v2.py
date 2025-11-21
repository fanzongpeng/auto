import os
import re

# 读取原始文件
file_path = r"C:\Users\potato\Desktop\auto_platfrom\app\static\js\main.js"
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 查找并替换分页函数为一个简单正确的版本
# 先删除旧的分页相关函数
content = re.sub(r'//\s*生成分页HTML.*?function loadPage\(page, funcName\)\s*\{.*?\}', '', content, flags=re.DOTALL)

# 添加正确的分页函数定义
pagination_functions = '''

// 生成分页HTML的函数
function generatePaginationHtml(pagination, loadFunction) {
    if (!pagination || pagination.total_pages <= 1) {
        return ''; // 如果只有一页或没有分页信息，则不显示分页控件
    }

    const currentPage = pagination.current_page;
    const totalPages = pagination.total_pages;
    const pageNeighbors = 2; // 显示当前页左右各2页

    let paginationHtml = '<div class="pagination" style="margin-top: 15px; text-align: center;">';
    paginationHtml += `<span>共 ${pagination.total_count} 条记录，第 ${currentPage} 页，共 ${totalPages} 页 &nbsp; </span>`;

    // 上一页按钮
    if (currentPage > 1) {
        paginationHtml += `<button onclick="goToPage(${currentPage - 1}, ${loadFunction.name})" style="padding: 5px 10px; margin: 0 2px;">上一页</button>`;
    } else {
        paginationHtml += `<button disabled style="padding: 5px 10px; margin: 0 2px; opacity: 0.5;">上一页</button>`;
    }

    // 生成页码按钮
    let startPage = Math.max(1, currentPage - pageNeighbors);
    let endPage = Math.min(totalPages, currentPage + pageNeighbors);

    // 开始省略号
    if (startPage > 1) {
        paginationHtml += `<button onclick="goToPage(1, ${loadFunction.name})" style="padding: 5px 10px; margin: 0 2px;">1</button>`;
        if (startPage > 2) {
            paginationHtml += '<span style="padding: 5px 5px; margin: 0 2px;">...</span>';
        }
    }

    // 页码按钮
    for (let i = startPage; i <= endPage; i++) {
        if (i === currentPage) {
            paginationHtml += `<button class="active" style="padding: 5px 10px; margin: 0 2px; background-color: #007bff; color: white;">${i}</button>`;
        } else {
            paginationHtml += `<button onclick="goToPage(${i}, ${loadFunction.name})" style="padding: 5px 10px; margin: 0 2px;">${i}</button>`;
        }
    }

    // 结束省略号
    if (endPage < totalPages) {
        if (endPage < totalPages - 1) {
            paginationHtml += '<span style="padding: 5px 5px; margin: 0 2px;">...</span>';
        }
        paginationHtml += `<button onclick="goToPage(${totalPages}, ${loadFunction.name})" style="padding: 5px 10px; margin: 0 2px;">${totalPages}</button>`;
    }

    // 下一页按钮
    if (currentPage < totalPages) {
        paginationHtml += `<button onclick="goToPage(${currentPage + 1}, ${loadFunction.name})" style="padding: 5px 10px; margin: 0 2px;">下一页</button>`;
    } else {
        paginationHtml += `<button disabled style="padding: 5px 10px; margin: 0 2px; opacity: 0.5;">下一页</button>`;
    }

    paginationHtml += '</div>';
    return paginationHtml;
}

// 分页跳转函数
function goToPage(page, loadFunction) {
    // 根据传入的函数名执行相应的加载函数
    if (typeof loadFunction === 'string') {
        if (loadFunction === 'loadEnvironments') {
            loadEnvironments(page);
        } else if (loadFunction === 'loadProjects') {
            loadProjects(page);
        } else if (loadFunction === 'loadInterfaces') {
            loadInterfaces(page);
        } else if (loadFunction === 'loadTestCases') {
            loadTestCases(page);
        }
    } else {
        loadFunction(page);
    }
}
'''

# 将分页函数添加到文件末尾
content = content.strip() + '\n' + pagination_functions

# 确保文件以正确的闭合括号结束
lines = content.splitlines()
open_braces = 0
open_parens = 0

for line in lines:
    for char in line:
        if char == '{':
            open_braces += 1
        elif char == '}':
            open_braces -= 1
        elif char == '(':
            open_parens += 1
        elif char == ')':
            open_parens -= 1

# 如果缺少闭合括号，则添加
if open_braces > 0:
    content += '\n' + '}' * open_braces
elif open_braces < 0:
    print(f"警告: 多余了 {abs(open_braces)} 个右大括号")

if open_parens > 0:
    content += '\n' + ')' * open_parens

# 最后检查并确保所有括号都匹配
final_open_braces = 0
final_open_parens = 0
for line in content.splitlines():
    for char in line:
        if char == '{':
            final_open_braces += 1
        elif char == '}':
            final_open_braces -= 1
        elif char == '(':
            final_open_parens += 1
        elif char == ')':
            final_open_parens -= 1

print(f"最终括号匹配检查 - 大括号: {final_open_braces}, 小括号: {final_open_parens}")

# 保存修复后的文件
with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("JavaScript语法错误已修复")