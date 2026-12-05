# Project agent instructions

## Project setup

Replace this section with the project purpose, supported runtimes, and exact
commands for build, local tests, and validation in an isolated environment.

## Project standards

- Read [general standards](docs/standards/general.md) before changing code.
  Read each applicable [area standard](docs/standards/README.md) as well.
- Cite the rule ID in review findings. Obtain explicit human approval before
  deviating from a MUST rule. Record the authority and rationale as DA-###.
- For product changes, write testable acceptance criteria. A missing or failed
  mandatory criterion blocks delivery. Open critical findings also block.
- Use disposable environments and synthetic test data. Keep production
  credentials, customer data and raw transcripts out of repository artifacts.
- Keep technical artifacts in controlled English. Keep human approval and
  merge outside the agent execution path.

## Framework versions

The legacy Claude Code configuration is unchanged. To install opt-in v2
assets, follow [the portable onboarding guide](docs/ai-dev-v2.md). Generated
profiles are read-only and are not an unattended execution service.
