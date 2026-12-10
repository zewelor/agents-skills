# Android project setup

Select Google's official [`android-cli` skill](https://developer.android.com/agents/skills/devtools/android-cli/skill)
from `android/skills` through the [project-local skills workflow](automation.md#select-repository-local-skills).

For local development, add this entry to the project's `mise.toml`. Reuse an
existing version selection when present.

```toml
[tools]
android-cli = "latest"
```

Install with `mise install android-cli` and verify with `mise exec -- android --version`.
Use `mise exec -- android` for subsequent CLI commands.

Document how to build a debug APK with the project's chosen build tools and SDK.
Verify the first user scenario on the intended device or emulator and report that
result separately from the APK build.
