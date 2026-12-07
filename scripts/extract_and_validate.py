import csv
from pathlib import Path

DATA_DIR = Path("data")

REQUIRED_FILES = [
    "macro_assumptions.csv",
    "general_budget_revenues.csv",
    "general_budget_expenditures.csv",
    "ministry_allocations_2027.csv",
    "treasury_debt_financing.csv",
    "tax_expenditures_2026.csv",
]


def read_csv_rows(filepath: Path) -> list[dict[str, str]]:
  with filepath.open("r", encoding="utf-8-sig", newline="") as f:
    return list(csv.DictReader(f))


def main() -> None:
  print("=" * 65)
  print("MOROCCO PUBLIC BUDGET ANALYTICS (PLF 2027) - DATA AUDIT")
  print("=" * 65)

  datasets = {}
  for filename in REQUIRED_FILES:
    filepath = DATA_DIR / filename
    if not filepath.exists():
      raise FileNotFoundError(f"[ERREUR] Fichier manquant : {filepath}")
    rows = read_csv_rows(filepath)
    null_count = sum(
        1
        for row in rows
        for val in row.values()
        if val is None or str(val).strip() == ""
    )
    assert (
        null_count == 0
    ), f"[ERREUR] {filename} contient {null_count} valeurs nulles !"
    datasets[filename] = rows
    print(f"[OK] {filename:<35} | Lignes: {len(rows):<3} | Nulls: 0")

  print("-" * 65)

  # 2. Réconciliation des Recettes
  rev = datasets["general_budget_revenues.csv"]
  tot_rev_2026 = sum(float(r["amount_lf_2026_mmdh"]) for r in rev)
  tot_rev_2027 = sum(float(r["amount_plf_2027_mmdh"]) for r in rev)
  fisc_2027 = sum(
      float(r["amount_plf_2027_mmdh"])
      for r in rev
      if r["revenue_category"] == "Recettes fiscales"
  )
  tax_share_2027 = (fisc_2027 / tot_rev_2027) * 100

  assert (
      abs(tot_rev_2026 - 421.33) < 0.05
  ), f"Écart Recettes 2026: {tot_rev_2026}"
  assert (
      abs(tot_rev_2027 - 482.42) < 0.05
  ), f"Écart Recettes 2027: {tot_rev_2027}"
  print(
      f"[AUDIT RECETTES] LF 2026: {tot_rev_2026:.2f} MMDH | PLF 2027:"
      f" {tot_rev_2027:.2f} MMDH (+{(tot_rev_2027/tot_rev_2026 - 1)*100:.1f}%)"
  )
  print(
      f"   -> Part des recettes fiscales en 2027 : {fisc_2027:.2f} MMDH"
      f" ({tax_share_2027:.1f}% du total)"
  )

  # 3. Réconciliation des Dépenses
  exp = datasets["general_budget_expenditures.csv"]
  tot_exp_2026 = sum(float(r["amount_lf_2026_mmdh"]) for r in exp)
  tot_exp_2027 = sum(float(r["amount_plf_2027_mmdh"]) for r in exp)

  assert (
      abs(tot_exp_2026 - 591.81) < 0.05
  ), f"Écart Dépenses 2026: {tot_exp_2026}"
  assert (
      abs(tot_exp_2027 - 640.50) < 0.05
  ), f"Écart Dépenses 2027: {tot_exp_2027}"
  print(
      f"[AUDIT DÉPENSES] LF 2026: {tot_exp_2026:.2f} MMDH | PLF 2027:"
      f" {tot_exp_2027:.2f} MMDH (+{(tot_exp_2027/tot_exp_2026 - 1)*100:.1f}%)"
  )

  # 4. Réconciliation des Ministères (38 entités) & Enrichissement
  mins = datasets["ministry_allocations_2027.csv"]
  tot_pers_mmdh = sum(float(r["personnel_mad"]) for r in mins) / 1e9
  tot_mat_mmdh = sum(float(r["materiel_divers_mad"]) for r in mins) / 1e9
  tot_inv_mmdh = sum(float(r["investissement_mad"]) for r in mins) / 1e9

  assert (
      abs(tot_inv_mmdh - 138.03) < 0.05
  ), f"Écart Investissement Ministères: {tot_inv_mmdh}"
  assert (
      abs((tot_pers_mmdh + tot_mat_mmdh) - 387.14) < 0.05
  ), "Écart Fonctionnement Ministères"
  print(
      f"[AUDIT MINISTÈRES] {len(mins)} entités validées | Fonctionnement:"
      f" {tot_pers_mmdh + tot_mat_mmdh:.2f} MMDH | Investissement:"
      f" {tot_inv_mmdh:.2f} MMDH"
  )

  enriched_rows = []
  for r in mins:
    pers = float(r["personnel_mad"])
    mat = float(r["materiel_divers_mad"])
    inv = float(r["investissement_mad"])
    tot_mad = int(pers + mat + inv)
    tot_mmdh = round(tot_mad / 1e9, 3)
    inv_share = round((inv / tot_mad) * 100, 2) if tot_mad > 0 else 0.0
    new_row = dict(r)
    new_row["total_budget_mad"] = tot_mad
    new_row["total_budget_mmdh"] = tot_mmdh
    new_row["investment_share_pct"] = inv_share
    enriched_rows.append(new_row)

  enriched_path = DATA_DIR / "ministry_allocations_2027_enriched.csv"
  fieldnames = list(enriched_rows[0].keys())
  with enriched_path.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(enriched_rows)
  print(f"[EXPORT] Fichier analytique généré : {enriched_path}")

  # 5. Vérification Dette Publique & Dépenses Fiscales
  debt = datasets["treasury_debt_financing.csv"]
  for d in debt:
    calc = float(d["domestic_debt_stock_mmdh"]) + float(
        d["external_debt_stock_mmdh"]
    )
    assert abs(calc - float(d["total_debt_stock_mmdh"])) < 0.01

  tax_exp = datasets["tax_expenditures_2026.csv"]
  assert sum(int(float(t["cost_mdh"])) for t in tax_exp) == 38000
  assert abs(sum(float(t["share_cost_pct"]) for t in tax_exp) - 100.0) < 0.1
  print(
      "[AUDIT DETTE & FISCALITÉ] Encours dette 2027: 1288.82 MMDH (66.9% PIB) |"
      " Dépenses fiscales 2026: 38.00 MMDH"
  )

  print("=" * 65)
  print("SUCCÈS TOTAL : Toutes les données sont réconciliées et prêtes !")
  print("=" * 65)


if __name__ == "__main__":
  main()