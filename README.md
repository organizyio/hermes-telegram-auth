# Organizy Open Source Template

A language-neutral starting point for Organizy community projects, with GitHub
community files, baseline CI, and pinned [Spec Kit](https://github.com/github/spec-kit)
support. This repository is a template, not an application.

## Start a project

1. Choose **Use this template → Create a new repository** on GitHub, or run:
   ```sh
   gh repo create organizyio/your-project --public --template organizyio/oss-template --clone
   cd your-project
   ```
2. Replace this README with the project's purpose, maturity, installation,
   first working example, compatibility, development commands, and license.
3. Review `LICENSE`, `SECURITY.md`, `CODEOWNERS`, and the project constitution.
4. Run `make check`. Add the language-specific checks your project needs.
5. Follow [the Spec Kit guide](docs/spec-kit.md) for substantial features.

The first pilot is [hermes-telegram-auth](https://github.com/organizyio/hermes-telegram-auth).
See [the project catalog](docs/projects.md) and [template adoption](docs/template-adoption.md).

## Development

Python 3.11+ and Make are sufficient for the baseline checks. Spec Kit also needs
[uv](https://docs.astral.sh/uv/). Start with:

```sh
make check
./scripts/speckit.sh version
```

CI runs repository checks; it does not execute an AI agent. Product repositories
must add their own build, lint, test, and release jobs before shipping software.

## License

MIT. Bundled Spec Kit assets retain their upstream attribution in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
