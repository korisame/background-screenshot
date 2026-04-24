# Contributing

Thanks for your interest. A few ground rules:

## Bug reports

Use the Bug Report issue template. Include the output of:
```bash
bash scripts/capture.sh --list
```
and the exact error message or symptom.

## Pull requests

- Keep PRs focused — one fix or feature per PR
- Test on macOS 12+ before submitting
- Do not break the Quartz fallback path (the CDP engine is optional)
- Follow the existing code style (no external Python dependencies beyond `pyobjc-framework-Quartz`)

## New features

Open an issue first to discuss before writing code. The goal of this project is
to stay small and dependency-free.

## Skill compatibility

If you modify `SKILL.md`, `hermes-skill/SKILL.md`, or `openclaw-skill/SKILL.md`,
test that the skill still loads correctly in the target agent before submitting.
