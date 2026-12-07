# Minimal Non-Root Runtimes

- [Base selection](#base-selection)
- [Runtime data](#runtime-data)
- [Non-root users](#non-root-user-creation-when-distroless-is-not-viable)
- [Ruby and Bundler](#ruby--bundler)
- [Base image parity and version alignment](#base-image-parity-and-version-alignment)

## Base Selection

Use `scratch` with only the required files for file-only images, such as
bundles mounted as Kubernetes image volumes. For a runnable image, keep the
existing maintained base, including `scratch`, while it meets requirements.
Add a missing data file or writable directory in place when sufficient.

For a new runtime, start with `scratch` when a verified statically linked
executable and its required [runtime data](#runtime-data) are sufficient.
Otherwise choose the first eligible option below. Check the supported version,
target platforms, runtime dependencies,
[stage parity](#base-image-parity-and-version-alignment), and registry access
wherever a required image is pulled.

1. Public Google Distroless `nonroot`. Use a static variant for a static
   binary, a matching `base` or `cc` variant for a dynamically linked binary,
   or the matching language runtime for an interpreted application.
2. Docker Hardened Images (DHI Community). Require registry authentication.
   Prefer an eligible Alpine variant when all required stages pass on musl.
   Check Debian when Alpine is ineligible.
3. A maintained upstream `-slim` image or equivalent. Keep shells, package
   managers, compilers, and debug utilities out of production unless required.

Consult the [Distroless catalog](https://github.com/GoogleContainerTools/distroless)
and [DHI runtime guidance](https://docs.docker.com/dhi/how-to/use/) for
supported variants. Compare actual contents, update policy, and available SBOM
and provenance attestations when evaluating a replacement. Verify the final
image and track vulnerabilities in copied binaries and their dependencies
separately from vulnerabilities in the base image.

## Runtime Data

For a `scratch` runtime, verify static linking and use an exec-form
`ENTRYPOINT` with a numeric non-root `USER`. Copy only required runtime data
from the builder.

Provide CA roots where TLS is verified. Configure registry trust on the
pulling host or builder. Supply a CA bundle when the application verifies
TLS using system trust. For a `scratch` runtime, copy the bundle from a
trusted build stage to the path the application uses. A file-only bundle
needs no CA bundle merely to be pulled or mounted.

Include timezone data only for named-zone conversion or local-time behavior
that needs it. For Go, consider embedding standard `time/tzdata` instead of
copying zoneinfo files. Refresh copied CA or zoneinfo data through rebuilds.
Rebuild the binary to update embedded tzdata.

Validate the resulting image through realistic runtime scenarios covering the
application's actual needs: HTTPS trust, DNS resolution, nonroot permissions,
writable paths, and named timezones when used. Record the missing capability or
maintenance/provenance rationale before changing the base. Do not add a shell
solely to make production debugging easier.

In a multi-stage build, use the paths configured by the project and base image
for application files and installed dependencies. Check that the final stage
can find them and that development bind mounts leave required files accessible.

Default the image to its nonroot user (UID 65532 for Google Distroless `nonroot`)
or an explicit numeric UID/GID. Keep application code and dependencies
root-owned and readable/executable by that user; grant write ownership only
to paths the application must modify. Create or mount those paths with the
required permissions, including when using a read-only root filesystem.

Use external HTTP/TCP/gRPC probes where the orchestrator supports them, or
exec-form checks using an existing application healthcheck command. Docker
`HEALTHCHECK`, ECS container health checks, and Kubernetes exec probes run
inside the container and require the invoked executable there. Do not add a
shell or curl solely for a check; scratch and distroless can use an existing
application executable without a shell. Omit checks that do not fit the workload.

## Non-Root User Creation (when distroless is not viable)

Use the base image's suitable nonroot user when available. Otherwise set a
numeric UID/GID in the final stage. If the application looks up account or
group information by name or numeric ID, verify that lookup in the final image. Entries
created in an independent build stage stay in that stage. If the application
needs a home directory, provide it with the permissions it requires.

## Ruby + Bundler

Use the project's Ruby version and lockfile. Install the gem groups needed by
the target stage. If the runtime needs a specific Bundler version, verify that
its RubyGems installation and executable are available in the final image.
For native gems, keep build tools and headers in the build stage and include
the shared libraries the extensions load at runtime. Verify that the runtime
user can start the application with its locked gems.

## Base Image Parity and Version Alignment

Keep distribution-based `dev`, `test`, and `production` stages on the same OS
family and libc. When choosing a new family, use Debian across all three if
any requires glibc and Debian meets the requirements. Exclude `scratch` from
this comparison because it has no distribution. If a migration breaks
tooling, investigate fixes on the selected base. Before introducing a split
between distribution-based stages, explain why it is needed and obtain the
user's approval.

For dynamically linked binaries and native extensions, verify target
architecture, libc (glibc versus musl), loader, and library ABI compatibility.
Prefer matching Debian releases for Debian build/runtime stages to reduce ABI
mismatches; verify required libraries rather than assuming the suite alone
is sufficient.

Pin external base images by verified digest and refresh those pins deliberately.
Prefer the least specific published tag that tracks the required supported
release line and runtime variant, especially when digest refreshes are automated.
Include a patch version or distro release when required by the task, project
policy, or compatibility.

A build-only compiler stage can use a different distribution from the runtime
when its binary is truly static and has no external ABI dependencies. For Go,
use `CGO_ENABLED=0` when the application supports it. Validate the resulting
artifact and image.
