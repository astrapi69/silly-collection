#!/usr/bin/env bash
# Records the machine a measurement runs on, so that every time the book prints can name it:
# the runner and its image, the processor with its cores and threads, the memory, the operating
# system and the Java in use. Writes pit-machine.txt and prints it to the job log.
set -euo pipefail

{
  echo "== runner"
  echo "name: ${RUNNER_NAME:-unknown}"
  echo "os: ${RUNNER_OS:-unknown}"
  echo "arch: ${RUNNER_ARCH:-unknown}"
  echo "image: ${ImageOS:-unknown} ${ImageVersion:-unknown}"
  echo "== processors"
  echo "nproc: $(nproc)"
  LC_ALL=C lscpu
  echo "== memory"
  grep -E '^(MemTotal|SwapTotal):' /proc/meminfo
  echo "== operating system"
  grep -E '^PRETTY_NAME=' /etc/os-release
  uname -srm
  echo "== java"
  java -version 2>&1
} | tee pit-machine.txt
