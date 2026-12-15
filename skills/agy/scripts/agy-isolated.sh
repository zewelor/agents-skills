#!/usr/bin/env bash
# Review an approved directory with a fresh AGY profile on Linux.
set -euo pipefail

fail() { printf 'AGY review: %s\n' "$1" >&2; exit 2; }

[[ $# == 1 && -d $1 && ! -L $1 ]] || fail 'Usage: agy-isolated.sh <review-directory>'
token=.gemini/antigravity-cli/antigravity-oauth-token
[[ -f $HOME/$token && -r $HOME/$token && ! -L $HOME/$token ]] ||
  fail "Expected a readable OAuth file at $HOME/$token (no symlinks). Check agy login --status or use a separately authenticated runtime."

hash bwrap 2>/dev/null || fail 'Install Bubblewrap (bwrap) and add it to PATH.'
agy=$(type -P agy || true)
# A mise shim needs the host profile. Mount the selected CLI binary instead.
if [[ $agy -ef $(type -P mise || true) ]]; then
  agy=$(mise which agy)
fi
[[ -x $agy ]] || fail 'Install agy and add it to PATH.'

workspace=$(realpath -e -- "$1")
# Links would resolve against the sandbox, including its private profile.
link=$(find "$workspace" -type l -print -quit)
[[ -z $link ]] || fail 'Use a review directory without symlinks.'

runner=$(dirname "$(realpath -e -- "$0")")/agy-delegate.sh

exec bwrap --unshare-all --share-net --die-with-parent --new-session --clearenv \
  --setenv PATH /tools:/usr/bin --setenv HOME /profile --setenv USER review --setenv LANG C.UTF-8 \
  --ro-bind /usr/bin /usr/bin --ro-bind /usr/lib /usr/lib --ro-bind-try /usr/lib64 /usr/lib64 \
  --symlink usr/lib /lib --symlink usr/lib64 /lib64 --symlink usr/bin /bin \
  --ro-bind /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/ca-certificates.crt \
  --ro-bind /etc/resolv.conf /etc/resolv.conf \
  --ro-bind-data 3 /etc/passwd 3<<<"review:x:$UID:$(id -g):review:/profile:/bin/bash" \
  --dev /dev --proc /proc --tmpfs /tmp --tmpfs /profile \
  --ro-bind "$HOME/$token" "/profile/$token" \
  --ro-bind "$agy" /tools/agy --ro-bind "$runner" /runner \
  --ro-bind "$workspace" /workspace --chdir /workspace -- bash /runner review
