"""Tests for derisc.toolchain. They need the derisc-sandbox container to be running."""

import subprocess
import time

import pytest

from derisc.toolchain import SANDBOX, build_executable, compile_object, disassemble, run


def _sandbox_running() -> bool:
    proc = subprocess.run(
        ["docker", "inspect", "-f", "{{.State.Running}}", SANDBOX],
        capture_output=True,
        text=True,
    )
    return proc.stdout.strip() == "true"


pytestmark = [
    pytest.mark.docker,
    pytest.mark.skipif(not _sandbox_running(), reason=f"container {SANDBOX} is not running"),
]

ELF_MAGIC = b"\x7fELF"

TWO_FUNCTIONS = """
int f(int x) { return x + 1; }
int g(int x) { return x * 2; }
"""

CALLS_PRINTF = """
#include <stdio.h>
void f(int x) { printf("%d\\n", x); }
"""


# compile_object


def test_compile_object_returns_elf():
    obj = compile_object("int f(int x) { return x + 1; }")
    assert obj is not None
    assert obj[:4] == ELF_MAGIC


def test_compile_object_returns_none_on_invalid_c():
    assert compile_object("int f(int x) { return }") is None


# disassemble


def test_disassemble_shows_only_the_requested_function():
    asm = disassemble(compile_object(TWO_FUNCTIONS), "f")
    assert "<f>:" in asm
    assert "<g>:" not in asm


def test_disassemble_keeps_external_call_names():
    # Without -r the call to printf would show as a jump to address 0
    asm = disassemble(compile_object(CALLS_PRINTF), "f")
    assert "printf" in asm


def test_compilation_is_deterministic():
    # Precondition for the L3 check: same source, same disassembly
    first = disassemble(compile_object(TWO_FUNCTIONS), "f")
    second = disassemble(compile_object(TWO_FUNCTIONS), "f")
    assert first == second


# build_executable


def test_build_executable_returns_elf():
    exe = build_executable("int main(void) { return 0; }")
    assert exe is not None
    assert exe[:4] == ELF_MAGIC


def test_build_executable_returns_none_without_main():
    # Compiles, but linking fails because there is no main
    assert build_executable("int f(int x) { return x; }") is None


# run


def test_run_returns_exit_code():
    result = run(build_executable("int main(void) { return 42; }"))
    assert result.returncode == 42
    assert not result.timed_out


def test_run_captures_stdout():
    source = '#include <stdio.h>\nint main(void) { puts("hello from RISC-V"); return 0; }'
    result = run(build_executable(source))
    assert result.returncode == 0
    assert result.stdout == "hello from RISC-V\n"


def test_run_stops_endless_loop():
    exe = build_executable("int main(void) { for (;;); }")
    start = time.monotonic()
    result = run(exe, timeout_s=1)
    elapsed = time.monotonic() - start
    assert result.timed_out
    assert elapsed < 5


# sandbox configuration


def _in_sandbox(command: str) -> str:
    proc = subprocess.run(
        ["docker", "exec", SANDBOX, "sh", "-c", command],
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.strip()


def test_sandbox_does_not_run_as_root():
    assert _in_sandbox("id -u") != "0"


def test_sandbox_has_no_network():
    assert _in_sandbox("ls /sys/class/net").split() == ["lo"]
