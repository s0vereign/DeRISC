import subprocess
from dataclasses import dataclass


@dataclass(frozen=True)
class Results:

    returncode : int
    stdout : str
    stderr : str
    timed_out : bool

SANDBOX = "derisc-sandbox"

def compile_object(source : str, flags=("-O0",)) -> bytes | None:
    """
    Compile C source function to RISC-V object file. Returns the .o bytes, or None on error
    """

    # 1. Create the script to compile the t.c file and get the t.o file back
    script = (
        "d=$(mktemp -d) && cd $d && cat > t.c &&"
        "riscv64-linux-gnu-gcc -O0 -c t.c -o t.o && cat t.o"
    )

    # 2. Run the subprocess
    proc = subprocess.run(
        ["docker", "exec", "-i", SANDBOX, "sh", "-c", script],
        input = source.encode(),
        capture_output = True,
        timeout = 30
    )

    if proc.returncode!=0:
        return None
    return proc.stdout



def disassemble(obj : bytes, function : str) -> str:
    """
    Python function to dissasemble the byte files into a string of assembly code.
    """

    script = ( "d=$(mktemp -d) && cd $d && cat > t.o && "
               f"riscv64-linux-gnu-objdump -d -r --disassemble={function} t.o" )

    proc = subprocess.run(
        ["docker", "exec", "-i", SANDBOX, "sh", "-c", script],
        input = obj,
        capture_output = True,
        timeout = 10
    )

    return proc.stdout.decode()


def build_executable(source : str, flags = ("-O0",)) -> bytes | None:
    """
    Compile and link C source (with a main) into a static RISC-V executable.
    Returns the executable bytes, or None on error.
    """

    script = ("d=$(mktemp -d) && cd $d && cat > t.c && "
               "riscv64-linux-gnu-gcc -O0 -static t.c -o t && cat t "
              )

    proc = subprocess.run(
        ["docker", "exec", "-i", SANDBOX, "sh", "-c", script],
        input = source.encode(),
        capture_output = True,
        timeout = 30
    )

    print(proc.stderr.decode())

    if proc.returncode!=0:
        return None
    return proc.stdout


def run(executable: bytes, timeout_s: int = 5) -> Results:
    """
    Run a static RISC-V executable under qemu inside the sandbox.
    Returns its exit code, its output, and whether it was stopped by the time limit.
    """

    # Save the program, make it executable, run it under qemu with a time limit
    script = (
        "d=$(mktemp -d) && cd $d && cat > t && chmod +x t && "
        f"timeout {timeout_s} qemu-riscv64 ./t"
    )

    proc = subprocess.run(
        ["docker", "exec", "-i", SANDBOX, "sh", "-c", script],
        input=executable,
        capture_output=True,
        timeout=timeout_s + 10,
    )

    return Results(
        returncode=proc.returncode,
        stdout=proc.stdout.decode(errors="replace"),
        stderr=proc.stderr.decode(errors="replace"),
        timed_out=proc.returncode == 124,
    )
