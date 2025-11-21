import re

# Read the main.js file
file_path = "app/static/js/main.js"
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Find and fix the extra closing brace in the pagination function
# The pattern looks for the return statement followed by a closing brace and an extra closing brace
pattern = r'(return paginationHtml;\n\s*}\s*\n)(\s*})'
replacement = r'\1'  # Just keep the first part without the extra brace

# Apply the fix
content = re.sub(pattern, replacement, content)

# Write the fixed content back to the file
with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed the extra closing brace in generatePaginationHtml function")