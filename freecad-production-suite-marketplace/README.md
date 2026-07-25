# FreeCAD Production Suite marketplace

This self-contained folder is a local plugin marketplace for both Codex and Claude Code. Both hosts load the same sixteen skills from `plugins/freecad-production-suite/skills/`.

## Install in Codex

```text
codex plugin marketplace add "/absolute/path/to/freecad-production-suite-marketplace"
codex plugin add freecad-production-suite@cad-skills
```

Start a new Codex task after installation so the skills are loaded. Invoke a skill by name, for example `$freecad-production-workflow`.

## Install in Claude Code

```text
claude plugin marketplace add "/absolute/path/to/freecad-production-suite-marketplace"
claude plugin install freecad-production-suite@cad-skills
```

Restart Claude Code after installation. Claude exposes plugin skills under the plugin namespace, for example:

```text
/freecad-production-suite:freecad-production-workflow
/freecad-production-suite:freecad-component-sourcing
/freecad-production-suite:freecad-assembly-engineering
/freecad-production-suite:freecad-robotics-mechanism-engineering
/freecad-production-suite:freecad-engineering-analysis-and-optimization
/freecad-production-suite:freecad-robot-motion-dynamics-and-validation
/freecad-production-suite:freecad-tolerance-metrology-and-process-capability
/freecad-production-suite:freecad-additive-manufacturing-engineering
/freecad-production-suite:freecad-assembly-visualization-and-work-instructions
/freecad-production-suite:freecad-production-bom-and-configuration
/freecad-production-suite:freecad-manufacturing-planning-and-material-optimization
/freecad-production-suite:freecad-reliability-and-risk
```

For one-session development testing without installing:

```text
claude --plugin-dir "/absolute/path/to/freecad-production-suite-marketplace/plugins/freecad-production-suite"
```

## One-command installer

From this marketplace folder:

```text
./install.sh --codex
./install.sh --claude
./install.sh --both
```

Add `--dry-run` to print commands without changing host configuration.

## Validate

```text
python3 scripts/validate_bundle.py
claude plugin validate . --strict
scripts/release_check.sh
```

The Codex manifest is also checked with Codex’s `plugin-creator` validator during release packaging.
Content-level release evidence is validated by the bundled owner validators and
`freecad-release-validation/scripts/suite_release_validate.py`; Claude's plugin
validator checks plugin structure and metadata, not mechanical truth.

## Runtime dependencies

- Python 3.10+ for bundled BOM, production-planning, robotics, dynamics, tolerance, additive, instructional-media, analysis, risk, component, assembly, CAM, semantic-gate, and lineage-manifest validators.
- FreeCAD 1.1.2 / `FreeCADCmd` for CAD recompute, geometry, FEM setup, parameter-sweep, and exchange-file checks.
- The selected, pinned FEA/multibody/controls solver and any required licensed standards/material allowables for controlled engineering analysis.
- FreeCAD Fasteners Workbench or KiCad StepUp only when the selected workflow explicitly requires those add-ons.

No MCP server, external authentication, hook, or background service is installed by this plugin.
