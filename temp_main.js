// 读取原文件并修复多余的 } 

const fs = require('fs');
const path = 'C:\\Users\\potato\\Desktop\\auto_platfrom\\app\\static\\js\\main.js';
const content = fs.readFileSync(path, 'utf8');

// 找到 deleteTestCase 函数结束处多余 } 的位置
const fixedContent = content.replace(/(function deleteTestCase\(id\) \{[\s\S]*?catch\(error => console\.error\('Error deleting test case:', error\)\);[\s\n\r]*?\}[\s\n\r]*?\}[\s\n\r]*?\}[\s\n\r]*?\/\/ 复制测试用例)/, 
function(match) {
    // 将匹配到的字符串中多余的 } 删除
    return match.replace(/\}\s*\}\s*\n\s*\/\/ 复制测试用例/, '}\n\n// 复制测试用例');
});

fs.writeFileSync(path, fixedContent);
console.log('Fixed the extra } in deleteTestCase function');