#!/usr/bin/env bash
set -euo pipefail

context="$1"
output="$2"
definition=$(mktemp -d)
trap 'rm -rf -- "$definition"' EXIT

# Compare physical paths with trailing slashes to distinguish sibling directories.
context_dir=$(CDPATH='' cd -P -- "$context" >/dev/null && printf '%s/' "${PWD%/}")
definition_dir=$(CDPATH='' cd -P -- "$definition" >/dev/null && printf '%s/' "${PWD%/}")
if [[ $definition_dir == "$context_dir"* ]]; then
  echo 'Set TMPDIR to a directory outside the Docker build context.' >&2
  exit 1
fi

# Match the default Dockerfile's ignore-file name.
ignore_file="$context/Dockerfile.dockerignore"
if [[ -L "$ignore_file" ]]; then
  echo 'Use a regular file for Dockerfile.dockerignore.' >&2
  exit 1
elif [[ -f "$ignore_file" ]]; then
  cp -- "$ignore_file" "$definition/"
fi

# Use Docker's context filtering without pulling DHI images or running project code.
printf 'FROM scratch\nCOPY . /\n' > "$definition/Dockerfile"

DOCKER_BUILDKIT=1 docker build --build-arg SOURCE_DATE_EPOCH=0 \
  --file "$definition/Dockerfile" --output "$output" "$context"
