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
Use `mise exec -- android` for subsequent CLI commands. `latest` can resolve to
different versions across fresh installs. When the CLI version must match across
checkouts, pin the tested version or use the project's
[`mise.lock`](https://mise.jdx.dev/dev-tools/mise-lock.html).

## Debug APK quick reference

Locate `gradlew` and `settings.gradle(.kts)` at the Gradle root, which may be
under `android/`. Find the application module and its variants in the settings
and module `build.gradle(.kts)` files. Check the launcher in
`<module>/src/main/AndroidManifest.xml` and applicable variant manifests.
See the [Android build structure](https://developer.android.com/build/android-build-structure).

Run the project's fresh-checkout setup, including any required asset generation.
For host Gradle builds, use a JDK supported by Gradle and the Android Gradle
Plugin. Set `JAVA_HOME` for terminal builds as needed. Set `ANDROID_HOME` to the
SDK with the `compileSdk` platform and required SDK packages and licenses. Put
Platform Tools (`adb`) on `PATH` for device work. For containerized builds, use
the project's build image. See [JDK selection](https://developer.android.com/build/jdks)
and [SDK configuration](https://developer.android.com/tools/variables).

For a standard `:app` module without flavors, build from the Gradle root.

```sh
./gradlew :app:assembleDebug
```

After the build succeeds, list targets and launch the resulting APK. Replace
`SERIAL` with the intended device or emulator from `adb devices -l`.

```sh
adb devices -l
mise exec -- android run --device=SERIAL --apks=app/build/outputs/apk/debug/app-debug.apk
```

For other modules or flavors, find the actual build task with `./gradlew tasks --all`
and confirm the output under the module's `build/outputs/apk/`. For custom builds,
use the project's build command and APK path. See [command-line builds](https://developer.android.com/build/building-cmdline).

For quick iteration in a host Gradle project, build and launch in one step with
`mise exec -- android run --device=SERIAL :app@debug`, using the actual module
and variant. See [`android run`](https://developer.android.com/tools/agents/android-cli/commands/run).

## Document the local workflow

Document local Android development in the project's [README](project-docs.md#readmemd)
or link from there to the existing development guide. List the prerequisites
for a fresh checkout, the exact debug build command, the APK path, and the steps
to install and launch it. Use the project's chosen build tools and SDK.

Document the first user scenario and its expected result. Run it on the intended
device or emulator and report the result separately from the APK build.
