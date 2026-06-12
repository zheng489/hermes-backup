# Word Count Verification Reference

Use this script after generating a `python-docx` course internship manual to verify all sections meet their minimum character counts.

## Python Verification Script

```python
from docx import Document

path = r'C:\Users\郑\Desktop\信托作业\课程实习手册_郑力恒_3236304048.docx'
doc = Document(path)

total_chars = sum(len(p.text.strip()) for p in doc.paragraphs if p.text.strip())
print(f"总字符数: {total_chars}")

# Count by section
section_counts = {}
current_section = "封面"
for p in doc.paragraphs:
    text = p.text.strip()
    if not text:
        continue
    # Identify section headers
    if text.startswith('第') and '天' in text and len(text) < 10:
        current_section = text
    elif '实习日记' in text and len(text) < 20:
        current_section = '实习日记'
    elif '实习总结报告' in text and len(text) < 20:
        current_section = '实习总结报告'
    elif '集合资金信托' in text and len(text) < 30:
        current_section = '集合资金信托分析'
    elif '信托行业分析' in text and len(text) < 30:
        current_section = '信托行业分析'
    elif '融资租赁行业分析' in text and len(text) < 30:
        current_section = '融资租赁行业分析'
    elif '成绩评定表' in text and len(text) < 20:
        current_section = '成绩评定表'
    
    section_counts[current_section] = section_counts.get(current_section, 0) + len(text)

print("\n各章节字数:")
for sec, chars in section_counts.items():
    status = "✅" if (sec not in MINIMUMS or chars >= MINIMUMS.get(sec, 0)) else "❌ 不足"
    min_req = MINIMUMS.get(sec, 0)
    print(f"  {status} {sec}: {chars} 字 (需≥{min_req})" if min_req else f"     {sec}: {chars} 字")

# Diary count
from docx.shared import Pt
diary_days = [p.text.strip() for p in doc.paragraphs if p.text.strip().startswith('第') and '天' in p.text.strip()]
print(f"\n日记篇数: {len(diary_days)}/10 {'✅' if len(diary_days) >= 10 else '❌'}")
```

## Minimum Character Thresholds

| Section | Min Characters |
|---------|---------------|
| Each diary entry | 200字 |
| 实习总结报告 | 2000字 |
| 集合资金信托分析 | 1000字 |
| 信托行业分析 | 1000字 |
| 融资租赁行业分析 | 1000字 |

## Iteration Loop

1. Generate the document
2. Run verification script
3. If any section is under-length:
   - For diary entries: add more specific detail about the day's process and personal reflection
   - For analysis pieces: add more specific content from the provided lecture materials
   - For summary report: expand the reflection section
4. Regenerate and re-verify
5. Repeat until all sections pass
