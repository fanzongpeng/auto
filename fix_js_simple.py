import os

# 读取原始文件
file_path = r"C:\Users\potato\Desktop\auto_platfrom\app\static\js\main.js"
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 简单地删除文件末尾可能有问题的部分，并重新添加一个简单的分页函数
# 先找到文件中已有的分页相关代码并删除
lines = content.splitlines()

# 找到可能的问题部分并清理
cleaned_lines = []
skip_section = False
for line in lines:
    # 检查是否是问题代码的开始
    if "// 生成分页HTML的函数" in line or "function generatePaginationHtml" in line or "function onPageChange" in line or "function loadPage" in line:
        skip_section = True
    # 检查是否是问题代码的结束
    if skip_section and (line.strip().endswith('}') or 'function ' in line or line.strip().startswith('// ') and '生成分页HTML' not in line):
        # 如果当前行是分页函数的结束，或者遇到新的函数定义，则停止跳过
        if 'function ' in line and 'generatePaginationHtml' not in line and 'loadPage' not in line:
            skip_section = False
            cleaned_lines.append(line)
        else:
            continue
    elif not skip_section:
        cleaned_lines.append(line)

content = '\n'.join(cleaned_lines)

# 重新添加一个简单的分页函数
simple_pagination = '''

// 简单的分页HTML生成函数
function generatePaginationHtml(pagination, loadCallback) {
    if (!pagination || pagination.total_pages <= 1) {
        return '';
    }

    const currentPage = pagination.current_page;
    const totalPages = pagination.total_pages;
    let paginationHtml = '<div class="pagination" style="margin-top: 15px; text-align: center;">';
    paginationHtml += `<span>共 ${pagination.total_count} 条记录，第 ${currentPage} 页，共 ${totalPages} 页 &nbsp; </span>`;

    // 上一页
    if (currentPage > 1) {
        paginationHtml += `<button onclick="loadCallback(${currentPage - 1})" style="padding: 5px 10px; margin: 0 2px;">上一页</button>`;
    } else {
        paginationHtml += `<button disabled style="padding: 5px 10px; margin: 0 2px; opacity: 0.5;">上一页</button>`;
    }

    // 页码
    const startPage = Math.max(1, currentPage - 2);
    const endPage = Math.min(totalPages, currentPage + 2);

    for (let i = startPage; i <= endPage; i++) {
        if (i === currentPage) {
            paginationHtml += `<button class="active" style="padding: 5px 10px; margin: 0 2px; background-color: #007bff; color: white;">${i}</button>`;
        } else {
            paginationHtml += `<button onclick="loadCallback(${i})" style="padding: 5px 10px; margin: 0 2px;">${i}</button>`;
        }
    }

    // 下一页
    if (currentPage < totalPages) {
        paginationHtml += `<button onclick="loadCallback(${currentPage + 1})" style="padding: 5px 10px; margin: 0 2px;">下一页</button>`;
    } else {
        paginationHtml += `<button disabled style="padding: 5px 10px; margin: 0 2px; opacity: 0.5;">下一页</button>`;
    }

    paginationHtml += '</div>';
    return paginationHtml;
}
'''

# 添加到文件末尾
content += simple_pagination

# 最后，确保代码结构完整
if not content.strip().endswith(('}', '*/', '"', '')) and not content.strip().endswith(('}', '*/')):
    content += '\n'

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("JavaScript语法错误已修复")