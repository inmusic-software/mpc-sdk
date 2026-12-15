# Contributing to the MPC SDK

Thank you for helping to improve the MPC SDK. We welcome corrections, clarifications, new
examples and suggestions for what to document next.

## inMusic is the authority on MPC

This SDK describes how Akai Professional MPC behaves. inMusic develops MPC, so inMusic decides
what the SDK says about it. We review every suggestion and are glad to receive them, but we may
change, defer or decline a contribution. This is most likely when it describes behaviour we cannot
confirm, behaviour we do not intend to support, or details of unreleased products.

Submitting a suggestion does not mean MPC will change to match it.

## How to contribute

- **Report a problem or ask a question.** Email
  [developerrelations@inmusicbrands.com](mailto:developerrelations@inmusicbrands.com), or open an
  issue. Tell us the file and section, what you expected, what you saw, the SDK version (see the
  [README](README.md)), and your MPC model and software version.
- **Suggest a change.** Open a pull request, or email us a description of the change. Keep each
  pull request to one topic.
- **Share test results.** Many details are marked `> **TODO:**` because they have not yet been
  confirmed on hardware. If you have tested one of them on a device, tell us what you saw and on
  which model and software version. This is one of the most useful contributions you can make.

## Writing guidelines

- **State only what you have verified.** Say how you verified it: the model, the MPC software
  version, and what you did. If something is not known, mark it `> **TODO:**` instead of guessing.
- **Only mark a TODO that matters.** If the page can give safe advice without the missing fact
  (keep names short, write strict JSON, the host decides), give the advice instead. Do not ask
  for first versions or exact menu paths; the SDK describes MPC 3.11.
- **Follow the existing layout.** New features copy [features/_template/](features/_template/)
  and go in `features/formats/`, `features/protocols/` or `features/code/`.
  Keep one topic per file in a feature's `docs/` folder.
- **Examples must work as they are.** Files in `examples/` should load in MPC without changes and
  pass the feature's validator, where it has one.
- **Use public product names**, as Akai Professional publishes them.
- **Present pages the same way.** A feature README opens with the status line from the
  [template](features/_template/README.md) and ends with **Next steps**. Use GitHub callouts
  (`> [!IMPORTANT]`, `> [!CAUTION]`, `> [!NOTE]`) for availability gotchas, silent failures and
  asides, but leave `> **TODO:**` notes as plain quotes. Draw flows and directions as Mermaid
  diagrams, with prose beside them that says the same thing, since agents read the text.
- **Use British English spelling** (colour, behaviour, licence), to match the existing documents.
- **Do not include** material you do not have the right to share, such as factory content,
  copyrighted samples or other people's code.

## Licence

By contributing, you agree that your contribution is licensed under the MIT License, as described
in [LICENSE](LICENSE), unless the file or folder you are changing states otherwise.
