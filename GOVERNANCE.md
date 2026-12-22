# Project governance

ArchiYAML is maintained in the [Endeavoury repository](https://github.com/Endeavoury/ArchiYAML). This guide describes how to propose, review and record changes. The [license](LICENSE.md) defines contribution and usage terms.

## From proposal to release

1. **Describe the problem.** Explain who encounters it and how to reproduce it. Use [private reporting](SECURITY.md) for vulnerabilities.
2. **Discuss the trade-offs.** For a format or API change, identify affected clients, compatibility concerns and migration steps. Record long-lived decisions in the [decision log](docs/architecture-decisions.md).
3. **Submit a focused change.** Follow the [contributing guide](docs/CONTRIBUTING.md). Include tests, examples and a note on user-visible effects.
4. **Review the evidence.** Contributors can review proposals. Maintainers with repository permissions decide what to merge and publish. Document unresolved concerns and the reasons for the decision in the issue or pull request.
5. **Publish a release.** Follow the [release procedure](docs/releases.md#publish-a-release) and update the [changelog](CHANGELOG.md) and [security record](SECURITY.md#security-status-by-release).

## Disagreements

Use a small example to compare the options against the same criteria. If a disagreement remains, request a maintainer decision and record what evidence could change it. Follow the [code of conduct](CODE_OF_CONDUCT.md).
