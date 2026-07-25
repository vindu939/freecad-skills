# FreeCAD Production Suite

Twelve coordinated skills provide a gated workflow from requirements to manufacturing release:

1. `freecad-production-workflow`
2. `freecad-parametric-modeling`
3. `freecad-component-sourcing`
4. `freecad-assembly-engineering`
5. `freecad-robotics-mechanism-engineering`
6. `freecad-engineering-analysis-and-optimization`
7. `freecad-production-bom-and-configuration`
8. `freecad-dfm-review`
9. `freecad-manufacturing-planning-and-material-optimization`
10. `freecad-reliability-and-risk`
11. `freecad-cam-planning`
12. `freecad-release-validation`

The plugin contains both `.codex-plugin/plugin.json` and `.claude-plugin/plugin.json`. The skills, references, assets, scripts, and regression tests live entirely inside the plugin directory so installed copies do not depend on files outside the plugin cache.

“Production candidate” is an evidence level, not an automatic release. The skills preserve human design, manufacturing, quality, supplier, machine, and physical-build approval boundaries.
