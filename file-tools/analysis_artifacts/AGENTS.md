# analysis_artifacts

Read SKILL.yaml and the shared analysis artifact specification. Use an explicit,
trusted project root. Save producer results without their response envelope.
Only save_artifact may write. Do not enable overwrite implicitly. Keep metadata
and producer data separate. Check freshness before reuse where required.
Run the unittest suite in a temporary project and verify registry sync.
