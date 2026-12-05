# Pinned RISC-V toolchain for compiling, disassembling and running C functions.
# Model output is untrusted: run this image with --network none, as the non-root user,
# with time and memory limits. Exact versions are recorded in docs/toolchain.md.

# Debian 13 "trixie", pinned by digest
FROM debian:trixie-slim@sha256:8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0

# gcc-riscv64-linux-gnu is only a metapackage; gcc-14/cpp-14 pin the actual compiler.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      gcc-riscv64-linux-gnu=4:14.2.0-1 \
      gcc-14-riscv64-linux-gnu=14.2.0-19cross1 \
      cpp-14-riscv64-linux-gnu=14.2.0-19cross1 \
      binutils-riscv64-linux-gnu=2.44-3 \
      libc6-dev-riscv64-cross=2.41-11cross1 \
      qemu-user=1:10.0.13+ds-0+deb13u1 \
 && rm -rf /var/lib/apt/lists/*

RUN useradd -m -u 1000 builder
USER builder
WORKDIR /home/builder
