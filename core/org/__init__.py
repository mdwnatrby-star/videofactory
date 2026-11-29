"""Production org chart, merged into the repo. Every role is either a real module (reads files, writes a machine-readable artifact) or a contract-only stub
that never touches an account. Three gates (lock, production, approval) need the director's sign-off, recorded in <project>/signoff.json. Contract: docs/ORG_CHART.md."""
from .roles import ROLES, PHASES, run_role
from .gates import GATES, gate, status
__all__ = ["ROLES", "PHASES", "GATES", "run_role", "gate", "status"]
