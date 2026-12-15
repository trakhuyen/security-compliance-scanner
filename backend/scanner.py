from rules import RULES, evaluate

WEIGHTS = {
  "HIGH": 5,
  "MEDIUM": 3,
  "LOW": 1
}

def scan(config: dict) -> dict:
  findings, unknowns = [], []
  passed = evaluated = 0

  for rule in RULES:
    result = evaluate(rule, config)
    if result == "UNKNOWN":
      unknowns.append(rule.id)
      continue

    evaluated += WEIGHTS[rule.severity]
    if result == "PASS":
      passed += WEIGHTS[rule.severity]
    else:
      findings.append({
        "id": rule.id,
        "severity": rule.severity,
        "remediation": rule.remediation
      })
  return {
    "score": round(passed / evaluated * 100) if evaluated > 0 else None,
    "coverage": f"{len(RULES)- len(unknowns)}/{len(RULES)}",
    "rules_evaluated": len(RULES) - len(unknowns),
    "rules_total": len(RULES),
    "findings": findings,
    "unknowns": unknowns
  }

