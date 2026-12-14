from dataclasses import dataclass
from typing import Any, Callable

@dataclass(frozen=True)
class Rule:
  id: str
  severity: str
  field: str
  passes: Callable[[Any], bool]
  remediation: str

SSH_ROOT_LOGIN = Rule(
  id="SSH-001",
  severity="HIGH",
  field="ssh_root_login",
  passes=lambda value: value is False,
  remediation="Disable root login via SSH."
)

FIREWALL_ENABLED = Rule(
  id= "FW-001",
  severity="HIGH",
  field="firewall_enabled",
  passes=lambda value: value is True,
  remediation="Enable the firewall."
)

PASSWORD_MIN_LENGTH = Rule(
  id="PWD-001",
  severity="MEDIUM",
  field="password_min_length",
  passes=lambda value: value >= 14,
  remediation="Set the minimum password length to at least 14 characters."
)

AUDIT_LOGGING_ENABLED = Rule(
  id="  LOG-001",
  severity="MEDIUM",
  field="audit_logging_enabled",
  passes=lambda value: value is True,
  remediation="Enable audit logging."
)

NTP_ENABLED = Rule(
  id="NTP-001",
  severity="LOW",
  field="ntp_enabled",
  passes=lambda value: value is True,
  remediation="Enable NTP."
)

def evaluate(rule: Rule, config: dict) -> str:
  value = config.get(rule.field)
  if value is None:
    return "UNKNOWN" 
  return "PASS" if rule.passes(value) else "FAIL"

RULES = [SSH_ROOT_LOGIN, FIREWALL_ENABLED, PASSWORD_MIN_LENGTH, AUDIT_LOGGING_ENABLED, NTP_ENABLED]