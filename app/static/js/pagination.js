// 生成分页HTML
function generatePaginationHtml(pagination, onPageChange) {
    if (!pagination || pagination.total_pages <= 1) {
        return ''; // 如果只有一页或没有分页信息，则不显示分页控件
    }

    const currentPage = pagination.current_page;
    const totalPages = pagination.total_pages;
    const pageNeighbors = 2; // 显示当前页左右各2页

    let paginationHtml = '<div class="pagination">';
    paginationHtml += `<span>共 ${pagination.total_count} 条记录，第 ${currentPage} 页，共 ${totalPages} 页</span>`;

    // 上一页按钮
    if (currentPage > 1) {
        paginationHtml += `<button onclick="javascript:${onPageChange.toString().replace('function anonymous\\(\\) \\{\\s*return\\s*', '').replace('\\s*;\\s*\\}', '')}(${currentPage - 1})">上一页</button>`;
    } else {
        paginationHtml += `<button disabled>上一页</button>`;
    }

    // 生成页码按钮
    let startPage = Math.max(1, currentPage - pageNeighbors);
    let endPage = Math.min(totalPages, currentPage + pageNeighbors);

    // 如果页码不足，扩展范围
    if (endPage - startPage < pageNeighbors * 2) {
        const diff = pageNeighbors * 2 - (endPage - startPage);
        startPage = Math.max(1, startPage - diff);
        endPage = Math.min(totalPages, endPage + diff);
    }

    // 开始省略号
    if (startPage > 1) {
        paginationHtml += `<button onclick="javascript:${onPageChange.toString().replace('function anonymous\\(\\) \\{\\s*return\\s*', '').replace('\\s*;\\s*\\}', '')}(1)">1</button>`;
        if (startPage > 2) {
            paginationHtml += '<span>...</span>';
        }
    }

    // 页码按钮
    for (let i = startPage; i <= endPage; i++) {
        if (i === currentPage) {
            paginationHtml += `<button class="active">${i}</button>`;
        } else {
            paginationHtml += `<button onclick="javascript:${onPageChange.toString().replace('function anonymous\\(\\) \\{\\s*return\\s*', '').replace('\\s*;\\s*\\}', '')}(${i})">${i}</button>`;
        }
    }

    // 结束省略号
    if (endPage < totalPages) {
        if (endPage < totalPages - 1) {
            paginationHtml += '<span>...</span>';
        }
        paginationHtml += `<button onclick="javascript:${onPageChange.toString().replace('function anonymous\\(\\) \\{\\s*return\\s*', '').replace('\\s*;\\s*\\}', '')}(${totalPages})">${totalPages}</button>`;
    }

    // 下一页按钮
    if (currentPage < totalPages) {
        paginationHtml += `<button onclick="javascript:${onPageChange.toString().replace('function anonymous\\(\\) \\{\\s*return\\s*', '').replace('\\s*;\\s*\\}', '')}(${currentPage + 1})">下一页</button>`;
    } else {
        paginationHtml += `<button disabled>下一页</button>`;
    }

    paginationHtml += '</div>';
    return paginationHtml;
}