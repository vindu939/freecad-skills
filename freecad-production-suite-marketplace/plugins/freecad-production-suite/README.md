# FreeCAD Production Suite

Sixteen coordinated skills provide a gated workflow from requirements to manufacturing release:

1. `freecad-production-workflow`
2. `freecad-parametric-modeling`
3. `freecad-component-sourcing`
4. `freecad-assembly-engineering`
5. `freecad-robotics-mechanism-engineering`
6. `freecad-robot-motion-dynamics-and-validation`
7. `freecad-engineering-analysis-and-optimization`
8. `freecad-tolerance-metrology-and-process-capability`
9. `freecad-additive-manufacturing-engineering`
10. `freecad-assembly-visualization-and-work-instructions`
11. `freecad-production-bom-and-configuration`
12. `freecad-dfm-review`
13. `freecad-manufacturing-planning-and-material-optimization`
14. `freecad-reliability-and-risk`
15. `freecad-cam-planning`
16. `freecad-release-validation`

The plugin contains both `.codex-plugin/plugin.json` and `.claude-plugin/plugin.json`. The skills, references, assets, scripts, and regression tests live entirely inside the plugin directory so installed copies do not depend on files outside the plugin cache.

“Production candidate” is an evidence level, not an automatic release. The skills preserve human design, manufacturing, quality, supplier, machine, and physical-build approval boundaries.

Version 1.3.0 adds fail-closed evidence states, adversarial validator coverage,
cross-domain semantic release validation, and source-lineage release manifests.
