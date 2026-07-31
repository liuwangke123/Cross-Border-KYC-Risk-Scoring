"""Generate English and Chinese Markdown/HTML reports from the decision output."""

from html import escape
from pathlib import Path
import re

import pandas as pd

try:
    import markdown as markdown_library
except ModuleNotFoundError:  # Allows validation in minimal Python runtimes.
    markdown_library = None


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = PROJECT_ROOT / "outputs" / "merchant_decision_output.xlsx"
REPORT_DIR = PROJECT_ROOT / "report"


def fallback_markdown_to_html(markdown_text: str) -> str:
    """Small fallback renderer for this report's headings, lists, paragraphs, and tables."""
    lines = markdown_text.splitlines()
    output: list[str] = []
    index = 0
    in_list = False
    in_ordered_list = False

    def inline_markup(value: str) -> str:
        rendered = escape(value)
        rendered = re.sub(r"`([^`]+)`", r"<code>\1</code>", rendered)
        rendered = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", rendered)
        return rendered
    while index < len(lines):
        line = lines[index].rstrip()
        if not line:
            if in_list:
                output.append("</ul>")
                in_list = False
            if in_ordered_list:
                output.append("</ol>")
                in_ordered_list = False
            index += 1
            continue

        if line.startswith("|") and index + 1 < len(lines) and set(lines[index + 1].replace("|", "").replace("-", "").replace(":", "").strip()) == set():
            headers = [inline_markup(cell.strip()) for cell in line.strip("|").split("|")]
            output.append("<table><thead><tr>" + "".join(f"<th>{cell}</th>" for cell in headers) + "</tr></thead><tbody>")
            index += 2
            while index < len(lines) and lines[index].startswith("|"):
                cells = [inline_markup(cell.strip()) for cell in lines[index].strip("|").split("|")]
                output.append("<tr>" + "".join(f"<td>{cell}</td>" for cell in cells) + "</tr>")
                index += 1
            output.append("</tbody></table>")
            continue

        if line.startswith("#"):
            if in_list:
                output.append("</ul>")
                in_list = False
            if in_ordered_list:
                output.append("</ol>")
                in_ordered_list = False
            level = min(len(line) - len(line.lstrip("#")), 6)
            output.append(f"<h{level}>{inline_markup(line[level:].strip())}</h{level}>")
        elif line.startswith("- "):
            if in_ordered_list:
                output.append("</ol>")
                in_ordered_list = False
            if not in_list:
                output.append("<ul>")
                in_list = True
            output.append(f"<li>{inline_markup(line[2:].strip())}</li>")
        elif re.match(r"^\d+\. ", line):
            if in_list:
                output.append("</ul>")
                in_list = False
            if not in_ordered_list:
                output.append("<ol>")
                in_ordered_list = True
            output.append(f"<li>{inline_markup(re.sub(r'^\d+\. ', '', line))}</li>")
        else:
            if in_list:
                output.append("</ul>")
                in_list = False
            if in_ordered_list:
                output.append("</ol>")
                in_ordered_list = False
            output.append(f"<p>{inline_markup(line)}</p>")
        index += 1
    if in_list:
        output.append("</ul>")
    if in_ordered_list:
        output.append("</ol>")
    return "\n".join(output)


def markdown_to_html(markdown_text: str) -> str:
    if markdown_library is not None:
        return markdown_library.markdown(
            markdown_text,
            extensions=["tables", "fenced_code", "toc"],
        )
    return fallback_markdown_to_html(markdown_text)


def build_metrics(decisions: pd.DataFrame) -> dict[str, object]:
    total = len(decisions)
    counts = decisions["decision_status"].value_counts()
    approved = int(counts.get("Approve", 0))
    conditional = int(counts.get("Conditional Approve", 0))
    manual = int(counts.get("Manual Review", 0))
    rejected = int(counts.get("Reject", 0))
    documentation_gap = int(
        (
            (decisions["business_license_provided"] == "No")
            | (decisions["ubo_identified"] == "No")
            | (decisions["director_id_verified"] == "No")
            | (decisions["bank_account_verified"] == "No")
            | (decisions["source_of_funds_verified"] == "No")
            | (decisions["business_purpose_clear"] == "No")
        ).sum()
    )
    screening_flag = int(
        (
            (decisions["sanctions_hit"] == "Yes")
            | (decisions["pep_flag"] == "Yes")
            | (decisions["adverse_media_flag"] == "Yes")
            | (decisions["high_risk_country_exposure"] == "Yes")
        ).sum()
    )
    high_priority = int(decisions["sla_priority"].isin(["High", "Urgent"]).sum())
    return {
        "total": total,
        "approved": approved,
        "conditional": conditional,
        "manual": manual,
        "rejected": rejected,
        "approval_rate": (approved + conditional) / total,
        "manual_rate": manual / total,
        "reject_rate": rejected / total,
        "average_score": float(decisions["merchant_risk_score"].mean()),
        "documentation_gap": documentation_gap,
        "screening_flag": screening_flag,
        "high_priority": high_priority,
    }


def build_english_report(
    decisions: pd.DataFrame,
    reason_summary: pd.DataFrame,
    metrics: dict[str, object],
) -> str:
    top_reasons = reason_summary.head(5)
    reason_rows = "\n".join(
        f"| {row.reason_code} | {int(row.case_count)} | {float(row.percentage_of_applications):.1%} |"
        for row in top_reasons.itertuples(index=False)
    )
    return f"""# Merchant Onboarding & KYC/KYB Risk Decision Workflow

## Project Summary

This portfolio project simulates merchant onboarding at a payment institution or fintech platform. It demonstrates how synthetic merchant applications can move from intake through KYB/KYC evidence checks, MCC and business-model assessment, screening red flags, payment-exposure review, explainable rule-based decisions, operational routing, and management reporting.

The workflow is illustrative only. It does not reproduce or claim to represent the internal systems, policies, or data of any named company.

## Synthetic Dataset

- {metrics['total']} reproducible synthetic merchant applications generated with a fixed NumPy random seed.
- Synthetic names follow the pattern `Merchant_0001 Ltd`; no real company names or website URLs are used.
- The dataset covers merchant identity, entity and country fields, MCC/business model, website checks, expected TPV and transaction exposure, KYB/KYC documentation, ownership, screening flags, and policy red flags.
- Application dates in the current run range from {decisions['application_date'].min():%Y-%m-%d} to {decisions['application_date'].max():%Y-%m-%d}.

## Merchant Onboarding Decision Workflow

1. **Merchant application intake** captures legal-entity, country, business category, MCC, business model, website, and expected payment information.
2. **KYB/KYC documentation checks** assess the business licence, UBO, director identity, settlement bank account, source of funds, and business purpose.
3. **MCC and business-model risk** identifies elevated, restricted, and prohibited activity.
4. **Screening red flags** cover synthetic sanctions, PEP, adverse-media, jurisdiction, and prior-processor indicators.
5. **Payment exposure indicators** assess TPV, cross-border/CNP activity, refund and chargeback proxies, and fulfillment delay.
6. **The rule-based decision engine** applies hard-stop rejects, mandatory review rules, conditional approval rules, and standard approval.
7. **Operational routing** assigns a review queue, SLA priority, recommended action, and reason-code trail.
8. **Dashboard reporting** summarises KPIs, decisions, risk bands, reasons, queues, documentation gaps, screening flags, and top-priority cases.

## Decision Outcomes and Key Results

| Decision Outcome | Applications | Rate |
|---|---:|---:|
| Approve | {metrics['approved']} | {metrics['approved'] / metrics['total']:.1%} |
| Conditional Approve | {metrics['conditional']} | {metrics['conditional'] / metrics['total']:.1%} |
| Manual Review | {metrics['manual']} | {metrics['manual_rate']:.1%} |
| Reject | {metrics['rejected']} | {metrics['reject_rate']:.1%} |

- Combined approval rate (Approve plus Conditional Approve): **{metrics['approval_rate']:.1%}**.
- Average auxiliary merchant risk score: **{metrics['average_score']:.1f} / 100**.
- Applications with at least one documentation gap: **{metrics['documentation_gap']}**.
- Applications with at least one core synthetic screening flag: **{metrics['screening_flag']}**.
- High or urgent SLA cases: **{metrics['high_priority']}**.

## Top Reason Codes

| Reason Code | Cases | Share of Applications |
|---|---:|---:|
{reason_rows}

Reason codes are non-exclusive: one application can contribute to multiple codes. `merchant_risk_score` is an auxiliary prioritisation indicator and is not the sole decision factor; policy overrides determine hard-stop and mandatory-review outcomes.

## Project Outputs

- `data/synthetic_merchant_applications.csv`
- `outputs/merchant_decision_output.xlsx`
- `outputs/merchant_onboarding_dashboard.xlsx`
- `docs/data_dictionary.md`
- `docs/decision_framework.md`
- English and Chinese Markdown/HTML reports in `report/`

## Limitations and Disclaimer

- Synthetic data only; no real merchant, customer, transaction, or payment data.
- Simplified manually designed rule-based workflow; no machine-learning model and no real-policy calibration.
- No real sanctions, PEP, adverse-media, company-registry, identity, bank-account, website-intelligence, or payment-data integration.
- Not a production risk engine, regulatory interpretation, or representation of any company's internal workflow.
"""


def build_chinese_report(
    decisions: pd.DataFrame,
    reason_summary: pd.DataFrame,
    metrics: dict[str, object],
) -> str:
    top_reasons = reason_summary.head(8)
    reason_rows = "\n".join(
        f"| {row.reason_code} | {int(row.case_count)} | {float(row.percentage_of_applications):.1%} |"
        for row in top_reasons.itertuples(index=False)
    )
    queue_counts = decisions.loc[
        decisions["decision_status"] == "Manual Review", "review_queue"
    ].value_counts()
    return f"""# 商户准入与 KYC/KYB 风险决策工作流项目报告

## 一、项目概述

本项目模拟支付机构或金融科技平台在商户准入阶段的风险决策流程，覆盖 merchant application intake、KYB/KYC 文件核验、UBO 与董事身份信息、MCC / business model risk、screening red flags、payment exposure indicators、规则型决策引擎、人工复核分流、reason code summary 与管理层 dashboard reporting。

项目仅用于作品集展示，不代表或声称复现任何特定支付机构、金融科技公司或金融机构的真实系统、政策、客户、商户或交易数据。

## 二、数据集与可复现性

- 使用固定 NumPy random seed 生成 {metrics['total']} 条 synthetic merchant applications。
- 商户名称统一使用 `Merchant_0001 Ltd` 格式，不使用真实公司名称。
- 不生成真实网站 URL，仅通过 `website_url_status` 和 `website_business_match` 表示网站状态及业务一致性。
- 本次运行的申请日期范围为 {decisions['application_date'].min():%Y-%m-%d} 至 {decisions['application_date'].max():%Y-%m-%d}。
- 数据、Excel 输出与 Markdown/HTML 报告均可通过四个 Python 脚本重新生成。

## 三、商户准入流程

### 1. Merchant application intake

采集商户申请编号、合成商户名称、法律实体类型、注册地和经营地、经营年限、业务类别、MCC、业务模式、网站状态及预期支付活动。

### 2. KYB/KYC documentation check

核验营业或注册证明、UBO 识别、董事身份证明、结算银行账户、资金来源与业务目的。核心 KYB 缺口（例如未识别 UBO 或缺少营业证明）会进入 Manual Review。

### 3. MCC / business model risk

将 MCC 简化划分为 Standard、Higher Risk、Restricted 与 Prohibited，并结合 high-risk product、TPV 及其他红旗决定是否条件准入、人工复核或拒绝。

### 4. Screening red flags

使用纯合成指标模拟 sanctions、PEP、adverse media、high-risk country exposure、previous processor termination、restricted business 与 prohibited business。系统不连接任何真实名单或数据库。

### 5. Payment exposure indicators

评估 expected monthly TPV、average ticket size、transaction count、cross-border / card-not-present、refund proxy、chargeback proxy 与 fulfillment delay。

## 四、规则型决策引擎

决策按优先级执行：

1. sanctions hit 或 prohibited business 触发 Reject。
2. restricted business 与额外重大红旗组合时 Reject；否则 Manual Review。
3. UBO 未识别、营业证明缺失、网站不可用或业务不一致、重要筛查红旗、高风险 MCC 加高 TPV、严重退款/拒付信号触发 Manual Review。
4. 可管理的单一文件缺口或支付风险信号可触发 Conditional Approve，并附带限额、监控、reserve 或补充材料建议。
5. 文件完整、无重大红旗的普通低风险商户进入 Approve。

`merchant_risk_score` 仅为 0–100 的辅助指标，用于排序、risk band 与管理监控，不是唯一决策因素；硬性政策规则优先于分数。

## 五、决策结果

| 决策结果 | 申请数 | 占比 |
|---|---:|---:|
| Approve | {metrics['approved']} | {metrics['approved'] / metrics['total']:.1%} |
| Conditional Approve | {metrics['conditional']} | {metrics['conditional'] / metrics['total']:.1%} |
| Manual Review | {metrics['manual']} | {metrics['manual_rate']:.1%} |
| Reject | {metrics['rejected']} | {metrics['reject_rate']:.1%} |

- 合并准入率（Approve + Conditional Approve）：**{metrics['approval_rate']:.1%}**。
- 平均辅助风险分数：**{metrics['average_score']:.1f} / 100**。
- 至少存在一项文件缺口的申请：**{metrics['documentation_gap']}**。
- 至少存在一项核心合成筛查信号的申请：**{metrics['screening_flag']}**。
- High 或 Urgent SLA 案件：**{metrics['high_priority']}**。

## 六、人工复核分流

| Review Queue | Manual Review Cases |
|---|---:|
| KYB Review | {int(queue_counts.get('KYB Review', 0))} |
| Financial Crime Review | {int(queue_counts.get('Financial Crime Review', 0))} |
| Payment Risk Review | {int(queue_counts.get('Payment Risk Review', 0))} |

复核队列用于展示运营分工：KYB Review 处理主体、UBO、文件与网站问题；Financial Crime Review 处理筛查与国家风险信号；Payment Risk Review 处理 MCC、TPV、拒付、退款与履约风险；拒绝案件进入 Senior Escalation 记录政策依据。

## 七、Reason Code Summary

| Reason Code | 案件数 | 占申请总数 |
|---|---:|---:|
{reason_rows}

Reason code 为非互斥统计，同一申请可能同时包含多个原因，便于审计、人工复核和管理层观察风险来源。

## 八、Dashboard Reporting

Excel Dashboard 提供 Total Applications、Approved、Conditional Approved、Manual Review、Rejected、Approval Rate、Manual Review Rate、Reject Rate、Average Risk Score 与 High Priority Cases 等 KPI，并展示：

- Decision Status Distribution
- Risk Band Distribution
- Top Reason Codes
- High-Risk MCC / Business Category
- Documentation Gap Summary
- Screening Red Flags Summary
- Manual Review Queue by Type
- Top Priority Review Cases

## 九、业务价值

该项目展示如何把商户准入政策概念转化为结构化字段、透明规则、可解释 reason codes、运营分流与管理监控。其价值在于可追溯、可复现、便于面试展示，并能支持对 onboarding operations、payment risk、financial crime risk、KYB/KYC 与 risk analytics 的讨论。

## 十、局限性与免责声明

- synthetic data only；不含任何真实商户、客户、交易或支付数据。
- simplified rule-based workflow；规则未经真实机构数据校准。
- 不连接真实 sanctions / PEP / adverse media、公司注册、身份、银行账户、网站情报或支付数据库。
- 不包含生产系统所需的权限、审计日志、案件管理、法规映射、质量控制或人工反馈闭环。
- not a production risk engine，不构成监管、合规、法律或业务建议，也不代表任何公司的内部政策或系统。
"""


def html_document(body: str, title: str, language: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="{language}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape(title)}</title>
  <style>
    :root {{ --navy: #17365D; --blue: #4472C4; --light: #EAF2F8; --text: #24313F; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, "PingFang SC", "Microsoft YaHei", sans-serif; max-width: 960px; margin: 40px auto; padding: 0 32px 60px; line-height: 1.7; color: var(--text); background: #fff; }}
    h1 {{ color: var(--navy); border-bottom: 4px solid var(--blue); padding-bottom: 12px; line-height: 1.25; }}
    h2 {{ color: var(--navy); margin-top: 34px; border-bottom: 1px solid #C9D7E5; padding-bottom: 6px; }}
    h3 {{ color: #2F5597; margin-top: 24px; }}
    table {{ border-collapse: collapse; width: 100%; margin: 18px 0 24px; font-size: 14px; }}
    th {{ background: var(--blue); color: #fff; font-weight: 600; }}
    th, td {{ border: 1px solid #C7D1DD; padding: 9px 11px; text-align: left; vertical-align: top; }}
    tr:nth-child(even) td {{ background: #F7FAFD; }}
    code {{ background: #EEF3F8; padding: 2px 5px; border-radius: 4px; }}
    strong {{ color: var(--navy); }}
    @media print {{ body {{ max-width: none; margin: 12mm; padding: 0; }} h1, h2, h3 {{ page-break-after: avoid; }} table {{ page-break-inside: avoid; }} }}
  </style>
</head>
<body>
{body}
</body>
</html>
"""


def write_report(markdown_text: str, stem: str, title: str, language: str) -> None:
    md_path = REPORT_DIR / f"{stem}.md"
    html_path = REPORT_DIR / f"{stem}.html"
    md_path.write_text(markdown_text, encoding="utf-8")
    html_path.write_text(
        html_document(markdown_to_html(markdown_text), title, language),
        encoding="utf-8",
    )
    print(f"Generated: {md_path}")
    print(f"Generated: {html_path}")


def main() -> None:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Missing decision workbook: {INPUT_FILE}. Run notebooks/02_run_decision_engine.py first."
        )
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    decisions = pd.read_excel(INPUT_FILE, sheet_name="Decision Engine Output")
    decisions["application_date"] = pd.to_datetime(decisions["application_date"])
    reason_summary = pd.read_excel(INPUT_FILE, sheet_name="Reason Code Summary")
    metrics = build_metrics(decisions)

    write_report(
        build_english_report(decisions, reason_summary, metrics),
        "Project_Summary_EN",
        "Merchant Onboarding & KYC/KYB Risk Decision Workflow",
        "en",
    )
    write_report(
        build_chinese_report(decisions, reason_summary, metrics),
        "Project_Report_CN",
        "商户准入与 KYC/KYB 风险决策工作流项目报告",
        "zh-CN",
    )
    print("Markdown and HTML reports generated successfully.")


if __name__ == "__main__":
    main()
