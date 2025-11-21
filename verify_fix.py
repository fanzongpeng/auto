# Read the main.js file
with open("app/static/js/main.js", "r", encoding="utf-8") as f:
    lines = f.readlines()

# Fix the last line that has the extra brace
if lines and lines[-1].strip() == "}}":
    # Replace the last line with just a single closing brace
    lines = lines[:-1] + ["}\n"]

# Write the fixed content back to the file
with open("app/static/js/main.js", "w", encoding="utf-8") as f:
    f.writelines(lines)

print("Fixed the extra closing brace in main.js")