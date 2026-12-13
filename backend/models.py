from pydantic import BaseModel, ConfigDict, Field

class HostConfig(BaseModel):
  model_config = ConfigDict(extra="forbid", strict=True)
  ssh_root_login: bool | None = None
  password_min_length: int | None = Field(default=None, ge=0)
  firewall_enabled: bool | None = None
  audit_logging_enabled: bool | None = None
  ntp_enabled: bool | None = None