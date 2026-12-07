# 🇲🇦 Morocco Public Budget Analytics – PLF 2027

An end-to-end public finance data engineering and business intelligence portfolio project analyzing the **Kingdom of Morocco's 2027 Finance Bill (*Projet de Loi de Finances – PLF 2027*)** based on the official *Budget Citoyen* published by the Ministry of Economy and Finance.

![PLF 2027 Executive Dashboard](assets/plf_2027_dashboard.png)

---

## 📌 Project Overview & Key Findings

This pipeline extracts, normalizes, validates, and models official budgetary tables from the **PLF 2027 Citizen's Budget (`BC-PLF2027-Fr.pdf`)** into a cloud data warehouse (**Google BigQuery**) connected to an interactive executive dashboard (**Looker Studio**).

### Headline Fiscal Indicators (PLF 2027 vs. LF 2026)
| Indicator | LF 2026 | PLF 2027 | YoY Change | Key Takeaway |
| :--- | :---: | :---: | :---: | :--- |
| **Total General Budget Revenues** | 421.33 MMDH | **482.42 MMDH** | **+14.5%** | Tax revenues account for **>90.6%** of total resources |
| **Total General Budget Expenditures** | 591.96 MMDH | **640.50 MMDH** | **+8.2%** | Driven by social sectors, public investment, and debt service |
| **Public Investment Budget** | — | **138.03 MMDH** | — | Concentrated in infrastructure, energy, and productive sectors |
| **Treasury Debt-to-GDP Ratio** | 67.50% | **66.90%** | **-0.60 pts** | Gradual fiscal consolidation trajectory over 2024–2027 |
| **Tax Expenditures (*Dépenses Fiscales* 2026)** | — | **31.80 MMDH** | — | **55.0%** benefits households (*Ménages*) and **43.7%** enterprises |

---

## 🏗️ 4-Layer Data Pipeline Architecture

```text
[1. Raw Source]         raw/BC-PLF2027-Fr.pdf (Official MEF Citizen's Budget, 38 pages)
       │
       ▼
[2. Data & Audit]       data/*.csv (6 normalized tables) + scripts/extract_and_validate.py
       │
       ▼
[3. Cloud Warehouse]    Google BigQuery (morocco_plf_2027) + sql/budget_analytics_queries.sql
       │
       ▼
[4. BI & Reporting]     Looker Studio Interactive Dashboard + GitHub Portfolio Documentation