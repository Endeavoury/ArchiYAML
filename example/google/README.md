# Google products and services

> **Disclaimer** — This independent educational example uses publicly available Google documentation. Lantern Books, its data, workflows, integrations and deployment are fictional. The model does not describe Google’s internal architecture or imply endorsement.

Two days before an author reading, a leak closes Market Hall. Lantern Books has **48 bookings for 60 seats**. River Room can hold the same audience. By 16:00 the organizer must correct the venue, preserve every reservation and contact each guest once.

![Eight stages of the Lantern Books event journey and the capabilities supporting them](google.svg)

[Open the live Google demo](https://endeavoury.github.io/ArchiYAML/google/#view/overview) or [explore US Intelligence](https://endeavoury.github.io/ArchiYAML/intelligence/).

## Open the example

From the repository root, start both examples with Docker Compose. The override mounts their manifests and element directories read-only. It uses Compose’s `!override` tag.

```sh
docker compose -f compose.yaml -f compose.examples.yaml up --build -d --wait
```

Open [Google locally](http://127.0.0.1:8080/?project=google.yaml#view/overview) and follow the blue stages clockwise. Select an element for its **Sources**, **Other views** and **Connections**. Switch to [US Intelligence](http://127.0.0.1:8080/?project=intelligence.yaml#view/overview) with the project picker. Stop the viewer with `docker compose -f compose.yaml -f compose.examples.yaml down`.

Google is the default example. To load it alone, run `docker compose up --build -d --wait`. The [manifest](google.yaml) references the [google-elements](google-elements/) directory. The distinct folder name lets the two models share a read-only workspace without mixing their elements.

## Start with Google

[Google businesses](https://endeavoury.github.io/ArchiYAML/google/#view/google-businesses) and [Google Services and Google Cloud](https://endeavoury.github.io/ArchiYAML/google/#view/business-model) use [Alphabet’s 2025 Form 10-K](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm) for reporting context. The five groups below organize [public products](https://about.google/products/) around this exercise. They are teaching categories. The examples of roles, record fields and handoffs belong to the bookshop.

| Portfolio | Products and tools | Explore |
| --- | --- | --- |
| Discovery and local presence | Search, Maps, Business Profile, YouTube | [Roles](https://endeavoury.github.io/ArchiYAML/google/#view/discovery-roles) · [Records](https://endeavoury.github.io/ArchiYAML/google/#view/discovery-records) · [Services](https://endeavoury.github.io/ArchiYAML/google/#view/discovery-services) · [Data](https://endeavoury.github.io/ArchiYAML/google/#view/discovery-data) |
| Promotion and measurement | Ads, Tag Manager, Analytics, Search Console | [Roles](https://endeavoury.github.io/ArchiYAML/google/#view/growth-roles) · [Records](https://endeavoury.github.io/ArchiYAML/google/#view/growth-records) · [Services](https://endeavoury.github.io/ArchiYAML/google/#view/growth-services) · [Data](https://endeavoury.github.io/ArchiYAML/google/#view/growth-data) |
| Workspace collaboration | Sheets, Drive, Calendar, Gmail | [Roles](https://endeavoury.github.io/ArchiYAML/google/#view/workspace-roles) · [Records](https://endeavoury.github.io/ArchiYAML/google/#view/workspace-records) · [Services](https://endeavoury.github.io/ArchiYAML/google/#view/workspace-services) · [Data](https://endeavoury.github.io/ArchiYAML/google/#view/workspace-data) |
| Client experience and AI | Chrome DevTools, Android App Links, Play Console, Gemini API | [Roles](https://endeavoury.github.io/ArchiYAML/google/#view/experience-roles) · [Records](https://endeavoury.github.io/ArchiYAML/google/#view/experience-records) · [Services](https://endeavoury.github.io/ArchiYAML/google/#view/experience-services) · [Data](https://endeavoury.github.io/ArchiYAML/google/#view/experience-data) |
| Cloud and data | Cloud Run, Cloud SQL, Pub/Sub, BigQuery | [Roles](https://endeavoury.github.io/ArchiYAML/google/#view/cloud-roles) · [Records](https://endeavoury.github.io/ArchiYAML/google/#view/cloud-records) · [Services](https://endeavoury.github.io/ArchiYAML/google/#view/cloud-services) · [Data](https://endeavoury.github.io/ArchiYAML/google/#view/cloud-data) |

## Investigate the venue change

1. **Check the source of truth.** The [approved schedule](google-elements/rec-sheets.yaml) changes at 13:15. The page shows River Room at 13:30. Compare [the shop address and the event address](https://endeavoury.github.io/ArchiYAML/google/#view/channel-audit). The shop still trades at its usual location.
2. **Explain the stale result.** At 14:10 the reader sees Market Hall. Follow [Correct page, stale result](https://endeavoury.github.io/ArchiYAML/google/#view/search-lag) to the [inspection note](google-elements/rec-console.yaml). The observed crawl predates the update. Compare [the Search stages](https://endeavoury.github.io/ArchiYAML/google/#view/search-observations) with [Google’s description of crawling, indexing and serving](https://developers.google.com/search/docs/fundamentals/how-search-works).
3. **Test a second delivery.** Follow [Duplicate change rehearsal](https://endeavoury.github.io/ArchiYAML/google/#view/retry) from Pub/Sub to the worker. Compare the incoming event and revision with the booking key in notice history. The [dispatch receipt](google-elements/rec-gmail.yaml) records 47 successful submissions and one exception. Retry only the exception. Submission alone cannot establish that a guest received the email.
4. **Reconcile the counts.** Compare [48 bookings with 35 measured events](https://endeavoury.github.io/ArchiYAML/google/#view/outcomes). The ledger leaves 12 seats available. The 13-count difference cannot tell you who declined measurement. Follow [Optional analytics](https://endeavoury.github.io/ArchiYAML/google/#view/choice) to see where the two totals meet.
5. **Decide what to release.** The [Android check](google-elements/rec-android.yaml) still opens an old venue card. Keep the candidate app on its test track. Use [Roll back the site](https://endeavoury.github.io/ArchiYAML/google/#view/rollbacks) to distinguish a code rollback from reversing the venue approval.

![Change worker comparing revisions with the booking ledger and notice history](retry.svg)

## Compare architecture levels

All 265 elements appear in at least two of the 84 views. The 465 relationships use all 11 supported relationship types. To compare the two examples, search for any of the following shared viewpoints.

| Architecture level | Recommended view | ArchiMate viewpoint |
| --- | --- | --- |
| Enterprise | [Business strategy](https://endeavoury.github.io/ArchiYAML/google/#view/business-strategy) | Strategy |
| Enterprise | [Business capability map](https://endeavoury.github.io/ArchiYAML/google/#view/business-capability-map) | Capability Map |
| Enterprise | [Enterprise value streams](https://endeavoury.github.io/ArchiYAML/google/#view/enterprise-value-streams) | Value Stream |
| Enterprise | [Strategic objectives](https://endeavoury.github.io/ArchiYAML/google/#view/strategic-objectives) | Goal Realization |
| Enterprise | [Enterprise landscape](https://endeavoury.github.io/ArchiYAML/google/#view/enterprise-landscape) | Layered |
| Enterprise | [Transformation roadmap](https://endeavoury.github.io/ArchiYAML/google/#view/transformation-roadmap) | Implementation and Migration |
| Domain | [Domain capability map](https://endeavoury.github.io/ArchiYAML/google/#view/domain-capability-map) | Capability Map |
| Domain | [Domain business processes](https://endeavoury.github.io/ArchiYAML/google/#view/domain-business-processes) | Business Process Cooperation |
| Domain | [Domain application landscape](https://endeavoury.github.io/ArchiYAML/google/#view/domain-application-landscape) | Application Cooperation |
| Domain | [Domain information model](https://endeavoury.github.io/ArchiYAML/google/#view/domain-information-model) | Information Structure |
| Domain | [Domain services](https://endeavoury.github.io/ArchiYAML/google/#view/domain-services) | Service Realization |
| Domain | [Domain target architecture](https://endeavoury.github.io/ArchiYAML/google/#view/domain-target-architecture) | Layered |
| Solution | [Solution context](https://endeavoury.github.io/ArchiYAML/google/#view/solution-context) | Layered |
| Solution | [Requirements traceability](https://endeavoury.github.io/ArchiYAML/google/#view/requirements-traceability) | Requirement Realization |
| Solution | [Business-to-application mapping](https://endeavoury.github.io/ArchiYAML/google/#view/business-to-application-mapping) | Application Usage |
| Solution | [Application integration](https://endeavoury.github.io/ArchiYAML/google/#view/application-integration) | Application Cooperation |
| Solution | [Solution data model](https://endeavoury.github.io/ArchiYAML/google/#view/solution-data-model) | Information Structure |
| Solution | [Infrastructure dependencies](https://endeavoury.github.io/ArchiYAML/google/#view/infrastructure-dependencies) | Technology Usage |
| Solution | [Solution migration](https://endeavoury.github.io/ArchiYAML/google/#view/solution-migration) | Migration |
| System | [Internal component architecture](https://endeavoury.github.io/ArchiYAML/google/#view/internal-component-architecture) | Application Structure |
| System | [System interfaces](https://endeavoury.github.io/ArchiYAML/google/#view/system-interfaces) | Application Cooperation |
| System | [System data structure](https://endeavoury.github.io/ArchiYAML/google/#view/system-data-structure) | Information Structure |
| System | [Infrastructure architecture](https://endeavoury.github.io/ArchiYAML/google/#view/infrastructure-architecture) | Technology |
| System | [Deployment architecture](https://endeavoury.github.io/ArchiYAML/google/#view/deployment-architecture) | Implementation and Deployment |
| System | [Technical service dependencies](https://endeavoury.github.io/ArchiYAML/google/#view/technical-service-dependencies) | Technology Usage |

## Edit and verify

Use Python 3.11+, [Node.js 22.22.3+, 24.15.0+ or 26+](../../docs/compatibility.md#runtimes-and-delivery) and the repository root. The [pytest suite](test_google.py) follows the `test_*.py` convention. It checks sources, connectivity, record access, exports, shared viewpoints and individual view loading. The frontend test renders every diagram. The preview commands use the same renderer as the viewer.

```sh
python -m pip install . pytest
npm ci --prefix src/frontend
demo="$PWD/example/google"
archiyaml validate "$demo/google.yaml" --strict
archiyaml export "$demo/google.yaml" --strict --json > "$demo/exports/google.json"
archiyaml view "$demo/google.yaml" overview --json > "$demo/exports/overview.json"
python -m pytest -q "$demo"
ARCHIYAML_TEST_MODEL="$demo/exports/google.json" npm test --prefix src/frontend
npm run preview --prefix src/frontend -- "$demo/google.yaml" overview "$demo/google.svg"
npm run preview --prefix src/frontend -- "$demo/google.yaml" retry "$demo/retry.svg"
```

The [static viewer build](../../docs/viewer.md#github-pages) uses this project by default. Run `npm run pages --prefix src/frontend` from the repository root. Select the project name in the header to switch between Google and US Intelligence.
