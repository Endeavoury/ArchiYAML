# Security policy

## Reporting a vulnerability

Use [GitHub private vulnerability reporting](https://github.com/Endeavoury/ArchiYAML/security/advisories/new) when available. Otherwise, contact a repository maintainer privately. Include the affected version, impact and a minimal example with sensitive data removed. Keep vulnerability details out of public issues.

## Dependency and code checks

- GitHub CodeQL scans Python, JavaScript, TypeScript and Actions workflows through the repository's default setup.
- [Dependabot](.github/dependabot.yml) checks Python and npm packages daily and Docker base images and GitHub Actions weekly. Review compatibility and CI results before merging updates.
- Pull requests run GitHub Dependency Review for newly introduced vulnerable packages.
- The [dependency audit](.github/workflows/security.yml) runs daily, on demand and through CI. Release publication requires a successful npm audit of the frontend lockfile and pip-audit of the resolved Python API and test environment. Investigate failures and update affected dependencies before publishing.

A passing audit covers known advisories for the versions checked at that time. Other platforms and later installations can resolve different Python versions. Use the latest patched release and review [security advisories](https://github.com/Endeavoury/ArchiYAML/security/advisories).

## Deployment

Restrict API access to trusted clients. The API has no built-in authentication. Mount models read-only. Uploaded YAML stays in request memory and is separate from the mounted workspace.
