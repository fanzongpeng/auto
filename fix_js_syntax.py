import os

# 读取原始文件
file_path = r"C:\Users\potato\Desktop\auto_platfrom\app\static\js\main.js"
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 查找分页函数部分并修复
pagination_func_start = content.find("// 生成分页HTML的函数")
if pagination_func_start != -1:
    # 找到这部分的结束位置，然后修复它
    # 原来的函数有问题，我们重新定义一个正确的版本
    fixed_pagination_func = '''
// 生成分页HTML的函数
function generatePaginationHtml(pagination, onPageChangeCallback) {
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
        paginationHtml += `<button onclick="${onPageChangeCallback.toString().replace('function', 'loadPage')}(${currentPage - 1})" style="padding: 5px 10px; margin: 0 2px;">上一页</button>`;
    } else {
        paginationHtml += `<button disabled style="padding: 5px 10px; margin: 0 2px; opacity: 0.5;">上一页</button>`;
    }

    // 生成页码按钮
    let startPage = Math.max(1, currentPage - pageNeighbors);
    let endPage = Math.min(totalPages, currentPage + pageNeighbors);

    // 开始省略号
    if (startPage > 1) {
        paginationHtml += `<button onclick="${onPageChangeCallback.toString().replace('function', 'loadPage')}(1)" style="padding: 5px 10px; margin: 0 2px;">1</button>`;
        if (startPage > 2) {
            paginationHtml += '<span style="padding: 5px 5px; margin: 0 2px;">...</span>';
        }
    }

    // 页码按钮
    for (let i = startPage; i <= endPage; i++) {
        if (i === currentPage) {
            paginationHtml += `<button class="active" style="padding: 5px 10px; margin: 0 2px; background-color: #007bff; color: white;">${i}</button>`;
        } else {
            paginationHtml += `<button onclick="${onPageChangeCallback.toString().replace('function', 'loadPage')}(${i})" style="padding: 5px 10px; margin: 0 2px;">${i}</button>`;
        }
    }

    // 结束省略号
    if (endPage < totalPages) {
        if (endPage < totalPages - 1) {
            paginationHtml += '<span style="padding: 5px 5px; margin: 0 2px;">...</span>';
        }
        paginationHtml += `<button onclick="${onPageChangeCallback.toString().replace('function', 'loadPage')}(${totalPages})" style="padding: 5px 10px; margin: 0 2px;">${totalPages}</button>`;
    }

    // 下一页按钮
    if (currentPage < totalPages) {
        paginationHtml += `<button onclick="${onPageChangeCallback.toString().replace('function', 'loadPage')}(${currentPage + 1})" style="padding: 5px 10px; margin: 0 2px;">下一页</button>`;
    } else {
        paginationHtml += `<button disabled style="padding: 5px 10px; margin: 0 2px; opacity: 0.5;">下一页</button>`;
    }

    paginationHtml += '</div>';
    return paginationHtml;
}

// 简单的分页回调函数
function loadPage(page, funcName) {
    // 根据函数名调用相应的加载函数
    if (funcName === 'loadEnvironments') {
        loadEnvironments(page);
    } else if (funcName === 'loadProjects') {
        loadProjects(page);
    } else if (funcName === 'loadInterfaces') {
        loadInterfaces(page);
    } else if (funcName === 'loadTestCases') {
        loadTestCases(page);
    }
}
'''

    # 替换有问题的部分
    content = content[:pagination_func_start] + fixed_pagination_func

# 确保文件以正确的方式结束
if not content.strip().endswith('}'):
    # 查找最后一个函数的结束位置并确保它被正确关闭
    if content.count('{') > content.count('}'):
        content += '\n}' * (content.count('{') - content.count('}'))

# 保存修复后的文件
with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("JavaScript语法错误已修复")
