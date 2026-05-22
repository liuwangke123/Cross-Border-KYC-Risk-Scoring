from pathlib import Path
import markdown


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = PROJECT_ROOT / "report"


def convert_markdown_to_html(md_file: str, html_file: str, title: str):
    md_path = REPORT_DIR / md_file
    html_path = REPORT_DIR / html_file

    md_text = md_path.read_text(encoding="utf-8")

    html_body = markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "toc"]
    )

    html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, "PingFang SC", "Microsoft YaHei", sans-serif;
            max-width: 900px;
            margin: 40px auto;
            padding: 0 30px;
            line-height: 1.65;
            color: #222;
            background: #fff;
        }}
        h1 {{
            color: #1F4E78;
            border-bottom: 3px solid #1F4E78;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #1F4E78;
            margin-top: 32px;
            border-bottom: 1px solid #ddd;
            padding-bottom: 6px;
        }}
        h3 {{
            color: #333;
            margin-top: 24px;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 16px 0;
            font-size: 14px;
        }}
        th {{
            background-color: #D9EAF7;
            font-weight: bold;
        }}
        th, td {{
            border: 1px solid #999;
            padding: 8px 10px;
            text-align: left;
            vertical-align: top;
        }}
        code {{
            background: #f4f4f4;
            padding: 2px 5px;
            border-radius: 4px;
        }}
        pre {{
            background: #f4f4f4;
            padding: 12px;
            border-radius: 6px;
            overflow-x: auto;
        }}
        @media print {{
            body {{
                margin: 20px auto;
                max-width: 850px;
            }}
            h1, h2, h3 {{
                page-break-after: avoid;
            }}
            table {{
                page-break-inside: avoid;
            }}
        }}
    </style>
</head>
<body>
{html_body}
</body>
</html>
"""

    html_path.write_text(html, encoding="utf-8")
    print(f"Generated: {html_path}")


convert_markdown_to_html(
    "Project_Summary_EN.md",
    "Project_Summary_EN.html",
    "Cross-Border KYC AML Risk Scoring Project Summary"
)

convert_markdown_to_html(
    "Project_Report_CN.md",
    "Project_Report_CN.html",
    "跨境金融客户准入与 KYC AML 风险评分系统项目报告"
)

print("HTML reports generated successfully.")