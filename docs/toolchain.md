# Toolchain

All compilation, disassembly and execution happens inside the Docker image built from
`docker/Dockerfile`. Model output is untrusted C, so it is never compiled or run on the host.

## Base image

Debian 13 "trixie", pinned by digest:

```
debian:trixie-slim@sha256:8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0
```

## Packages

| Package | Version |
| --- | --- |
| `gcc-riscv64-linux-gnu` (metapackage) | `4:14.2.0-1` |
| `gcc-14-riscv64-linux-gnu` | `14.2.0-19cross1` |
| `cpp-14-riscv64-linux-gnu` | `14.2.0-19cross1` |
| `binutils-riscv64-linux-gnu` | `2.44-3` |
| `libc6-dev-riscv64-cross` | `2.41-11cross1` |
| `qemu-user` | `1:10.0.13+ds-0+deb13u1` |

The metapackage only depends on the versioned compiler packages, so `gcc-14` and `cpp-14` are
pinned as well.

## Reported versions

```
riscv64-linux-gnu-gcc (Debian 14.2.0-19) 14.2.0
GNU objdump (GNU Binutils for Debian) 2.44
qemu-riscv64 version 10.0.13 (Debian 1:10.0.13+ds-0+deb13u1)
```

## Build and check

```bash
docker build -t derisc-toolchain docker/
docker run --rm --network none derisc-toolchain sh -c 'printf "int main(){return 42;}" > /tmp/t.c && riscv64-linux-gnu-gcc -O0 -static /tmp/t.c -o /tmp/t && qemu-riscv64 /tmp/t; echo exit=$?'
```

Expected output: `exit=42`. The container runs as the non-root user `builder` (UID 1000).

## Rebuilding later

Debian drops superseded package versions from its mirrors after point releases, so a build
pinned to these versions can fail once a newer version is published. If that happens, point
apt at `snapshot.debian.org` for a fixed date on which these versions were current, rather than
changing the pins.
