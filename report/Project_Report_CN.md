# 商户准入与 KYC/KYB 风险决策工作流项目报告

## 一、项目概述

本项目模拟支付机构或金融科技平台在商户准入阶段的风险决策流程，覆盖 merchant application intake、KYB/KYC 文件核验、UBO 与董事身份信息、MCC / business model risk、screening red flags、payment exposure indicators、规则型决策引擎、人工复核分流、reason code summary 与管理层 dashboard reporting。

项目仅用于作品集展示，不代表或声称复现任何特定支付机构、金融科技公司或金融机构的真实系统、政策、客户、商户或交易数据。

## 二、数据集与可复现性

- 使用固定 NumPy random seed 生成 500 条 synthetic merchant applications。
- 商户名称统一使用 `Merchant_0001 Ltd` 格式，不使用真实公司名称。
- 不生成真实网站 URL，仅通过 `website_url_status` 和 `website_business_match` 表示网站状态及业务一致性。
- 本次运行的申请日期范围为 2025-01-01 至 2026-06-28。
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
| Approve | 140 | 28.0% |
| Conditional Approve | 151 | 30.2% |
| Manual Review | 199 | 39.8% |
| Reject | 10 | 2.0% |

- 合并准入率（Approve + Conditional Approve）：**58.2%**。
- 平均辅助风险分数：**18.5 / 100**。
- 至少存在一项文件缺口的申请：**185**。
- 至少存在一项核心合成筛查信号的申请：**62**。
- High 或 Urgent SLA 案件：**209**。

## 六、人工复核分流

| Review Queue | Manual Review Cases |
|---|---:|
| KYB Review | 104 |
| Financial Crime Review | 72 |
| Payment Risk Review | 23 |

复核队列用于展示运营分工：KYB Review 处理主体、UBO、文件与网站问题；Financial Crime Review 处理筛查与国家风险信号；Payment Risk Review 处理 MCC、TPV、拒付、退款与履约风险；拒绝案件进入 Senior Escalation 记录政策依据。

## 七、Reason Code Summary

| Reason Code | 案件数 | 占申请总数 |
|---|---:|---:|
| DOC_MISSING | 153 | 30.6% |
| CLEAN_LOW_RISK | 140 | 28.0% |
| HIGH_CHARGEBACK_PROXY | 79 | 15.8% |
| HIGH_RISK_MCC | 70 | 14.0% |
| WEBSITE_MISMATCH | 67 | 13.4% |
| HIGH_REFUND_PROXY | 53 | 10.6% |
| UBO_NOT_IDENTIFIED | 46 | 9.2% |
| HIGH_RISK_COUNTRY | 37 | 7.4% |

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
