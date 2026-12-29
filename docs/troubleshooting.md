# Troubleshooting ArchiYAML

Use the symptoms below to narrow a problem to the model, CLI, viewer or API and check the result after each change.

## Start with the failing layer

For a default Compose installation, compare the direct API and the web proxy.

```sh
docker compose ps
curl -fsS http://127.0.0.1:8000/api/health
curl -fsS http://127.0.0.1:8000/api/projects
curl -fsS http://127.0.0.1:8080/api/projects
```

If health fails, inspect `docker compose logs --tail 50 api`. If only the last request fails, inspect the web service and its [upstream setting](configuration.md#service-settings). Adjust the ports if you changed them.

## Common symptoms

| Symptom | Check | Correction |
| --- | --- | --- |
| Viewer lists no models | Inspect the directory mounted at `/models`. | Put the manifest directly in that directory with its sibling element folder. Use regular files. |
| Only Google appears | The default Compose file mounts one example. | Start with the [examples override](examples.md#run-both-locally). |
| Upload returns 400 or 413 | Check file paths, file count and total JSON request size. | Select a dedicated folder with at most 1,000 YAML files and an 8 MiB request. |
| Model returns 422 | Read the JSON error and run CLI validation. | Correct the first invalid field, missing element or duplicate ID and retry. |
| CLI passes while strict validation fails | Look for an unchecked relationship triple. | Check direction and [rule coverage](archimate-compliance.md). Document missing evidence before changing the rule table. |
| A link opens the wrong view | Compare the project, view and element IDs with the current model. | Restore stable IDs or copy a fresh link from the target view. |
| MCP cannot find an upload | Compare the mounted project listing with the browser selection. | Mount a reviewed project explicitly for agent access. |
| Static site shows old data | Check the published version and source link. | Rebuild the static export after editing YAML. Reloading alone cannot regenerate it. |

## Ask for help

Repeat the failing step with `tests/fixtures/orders.yaml` or a bundled example. Share a sanitized reproduction through [support](../SUPPORT.md). Keep sensitive reports private.
