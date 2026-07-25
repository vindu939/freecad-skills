#!/usr/bin/env bash
set -euo pipefail

marketplace_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
plugin_root="$marketplace_root/plugins/freecad-production-suite"
codex_skill_validator="${CODEX_SKILL_VALIDATOR:-$HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py}"
codex_plugin_validator="${CODEX_PLUGIN_VALIDATOR:-$HOME/.codex/skills/.system/plugin-creator/scripts/validate_plugin.py}"
validation_python="${VALIDATION_PYTHON:-$HOME/.mwvenvs/python3.11/bin/python3}"
if [[ ! -x "$validation_python" ]]; then
  validation_python=python3
fi

for skill in "$plugin_root"/skills/*; do
  "$validation_python" "$codex_skill_validator" "$skill"
done

"$validation_python" "$codex_plugin_validator" "$plugin_root"
"$validation_python" "$marketplace_root/scripts/validate_bundle.py"

while IFS= read -r test_file; do
  PYTHONDONTWRITEBYTECODE=1 "$validation_python" "$test_file"
done < <(find "$plugin_root/skills" -path '*/tests/run_*tests.py' -type f | sort)

claude plugin validate "$marketplace_root" --strict
