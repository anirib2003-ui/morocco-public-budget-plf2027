-- ============================================================================
-- PROJECT : MOROCCO PUBLIC BUDGET ANALYTICS (PLF 2027)
-- ENGINE  : GOOGLE BIGQUERY (STANDARD SQL)
-- DATASET : morocco_plf_2027
-- PURPOSE : Analytical Views for BI Dashboards (Looker Studio / Power BI)
-- ============================================================================

-- 1. VUE ANALYTIQUE : DYNAMIQUE DES RECETTES (LF 2026 vs PLF 2027)
-- Calcule la croissance annuelle (YoY %) et le poids relatif via Window Functions
CREATE OR REPLACE VIEW `morocco_plf_2027.vw_revenue_dynamics` AS
SELECT
  revenue_category,
  revenue_subcategory,
  revenue_code,
  amount_lf_2026_mmdh,
  amount_plf_2027_mmdh,
  ROUND(amount_plf_2027_mmdh - amount_lf_2026_mmdh, 2) AS variance_mmdh,
  ROUND(
    SAFE_DIVIDE(amount_plf_2027_mmdh - amount_lf_2026_mmdh, amount_lf_2026_mmdh) * 100,
    2
  ) AS yoy_growth_pct,
  ROUND(
    SAFE_DIVIDE(amount_plf_2027_mmdh, SUM(amount_plf_2027_mmdh) OVER()) * 100,
    2
  ) AS share_total_2027_pct,
  RANK() OVER(ORDER BY amount_plf_2027_mmdh DESC) AS revenue_rank_2027
FROM `morocco_plf_2027.general_budget_revenues`;


-- 2. VUE ANALYTIQUE : STRUCTURE ÉCONOMIQUE DES DÉPENSES (LF 2026 vs PLF 2027)
-- Compare Fonctionnement, Investissement et Service de la Dette
CREATE OR REPLACE VIEW `morocco_plf_2027.vw_expenditure_structure` AS
SELECT
  expenditure_category,
  expenditure_item,
  amount_lf_2026_mmdh,
  amount_plf_2027_mmdh,
  ROUND(amount_plf_2027_mmdh - amount_lf_2026_mmdh, 2) AS variance_mmdh,
  ROUND(
    SAFE_DIVIDE(amount_plf_2027_mmdh - amount_lf_2026_mmdh, amount_lf_2026_mmdh) * 100,
    2
  ) AS yoy_growth_pct,
  ROUND(
    SAFE_DIVIDE(amount_plf_2027_mmdh, SUM(amount_plf_2027_mmdh) OVER()) * 100,
    2
  ) AS share_budget_2027_pct
FROM `morocco_plf_2027.general_budget_expenditures`;


-- 3. VUE ANALYTIQUE : PERFORMANCE SECTORIELLE & EFFORT D'INVESTISSEMENT (2027)
-- Agrège les 38 entités par grand secteur et mesure la part dédiée au capital
CREATE OR REPLACE VIEW `morocco_plf_2027.vw_sectoral_allocations` AS
SELECT
  sector_group,
  COUNT(institution_name) AS entities_count,
  ROUND(SUM(personnel_mad) / 1e9, 2) AS personnel_mmdh,
  ROUND(SUM(materiel_divers_mad) / 1e9, 2) AS materiel_divers_mmdh,
  ROUND(SUM(investissement_mad) / 1e9, 2) AS investissement_mmdh,
  ROUND(SUM(total_budget_mad) / 1e9, 2) AS total_sector_mmdh,
  ROUND(
    SAFE_DIVIDE(SUM(investissement_mad), SUM(total_budget_mad)) * 100,
    2
  ) AS sector_investment_ratio_pct,
  ROUND(
    SAFE_DIVIDE(SUM(total_budget_mad), SUM(SUM(total_budget_mad)) OVER()) * 100,
    2
  ) AS share_of_ministries_pct
FROM `morocco_plf_2027.ministry_allocations_2027_enriched`
GROUP BY sector_group
ORDER BY total_sector_mmdh DESC;


-- 4. VUE ANALYTIQUE : TRAJECTOIRE DE LA DETTE PUBLIQUE (2024 - 2027)
-- Analyse la structure Intérieure/Extérieure et le service total de la dette
CREATE OR REPLACE VIEW `morocco_plf_2027.vw_debt_sustainability` AS
SELECT
  year,
  status,
  domestic_debt_stock_mmdh,
  external_debt_stock_mmdh,
  total_debt_stock_mmdh,
  debt_to_gdp_pct,
  ROUND(SAFE_DIVIDE(external_debt_stock_mmdh, total_debt_stock_mmdh) * 100, 2) AS external_debt_share_pct,
  debt_interest_mmdh,
  ROUND(domestic_amortization_mmdh + external_amortization_mmdh, 2) AS total_principal_amortization_mmdh,
  ROUND(debt_interest_mmdh + domestic_amortization_mmdh + external_amortization_mmdh, 2) AS total_debt_service_mmdh,
  ROUND(domestic_borrowing_mlt_mmdh + external_borrowing_mlt_mmdh, 2) AS total_mlt_borrowing_mmdh
FROM `morocco_plf_2027.treasury_debt_financing`
ORDER BY year ASC;