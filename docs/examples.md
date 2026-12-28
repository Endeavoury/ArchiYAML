# Explore the example projects

Both examples use public sources and fictional scenarios. Each includes four architecture levels and 25 recommended views, plus diagrams specific to the scenario. Read the [disclaimer](../DISCLAIMER.md) before reusing a claim.

| Project | Decision | Elements | Relationships | Views |
| --- | --- | ---: | ---: | ---: |
| [Google](../example/google/README.md) | How can a bookstore change venues without sending duplicate notices? | 265 | 465 | 84 |
| [US Intelligence Cycle](../example/intelligence/README.md) | Can a ship enter a storm-damaged port and unload within 72 hours? | 204 | 333 | 70 |

Counts come from the [Google export](../example/google/exports/google.json) and [Intelligence export](../example/intelligence/exports/intelligence.json).

## Try a reader journey

1. Open the [Google reader journey](https://endeavoury.github.io/ArchiYAML/google/#view/overview). Follow the venue change into [Duplicate change rehearsal](https://endeavoury.github.io/ArchiYAML/google/#view/retry). Select **Check notice history** and follow a connection.
2. Use the project picker to switch to **US Intelligence**. In [Intelligence software](https://endeavoury.github.io/ArchiYAML/intelligence/#view/intelligence-tools), follow **Esri ArcGIS** to **Map berth access**. Inspect the sources and compare the evidence for entering the channel with the evidence for unloading.
3. Use **Other views** to inspect the same record in another diagram. Compare what changes with the viewpoint and what stays attached to the record.

## Run both locally

From the repository root with a Compose version supporting `!override`, run the following.

```sh
docker compose -f compose.yaml -f compose.examples.yaml up --build -d --wait
```

Open [Google](http://127.0.0.1:8080/?project=google.yaml) or [US Intelligence](http://127.0.0.1:8080/?project=intelligence.yaml). The override mounts both projects in one read-only directory. Use the same files to stop it.

```sh
docker compose -f compose.yaml -f compose.examples.yaml down
```

For changes, follow the [Google verification steps](../example/google/README.md#edit-and-verify) or the [Intelligence verification steps](../example/intelligence/README.md#edit-and-verify).
