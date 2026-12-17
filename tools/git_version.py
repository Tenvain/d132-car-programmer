"""PlatformIO pre-build script: firmware version from the Git tag.

Sets FIRMWARE_VERSION, shown on the splash screen:
  built exactly at tag v1.2           -> "1.2"
  built later than tag v1.2           -> "1.2-dev"
  no v* tag, or not a Git checkout    -> "dev"
"""
import subprocess

Import("env")  # noqa: F821  (provided by PlatformIO)


def git(*args):
    try:
        return subprocess.check_output(["git", *args], cwd=env["PROJECT_DIR"],  # noqa: F821
                                       stderr=subprocess.DEVNULL, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def firmware_version():
    exact = git("describe", "--tags", "--exact-match", "--match", "v[0-9]*")
    if exact:
        return exact[1:]
    last = git("describe", "--tags", "--abbrev=0", "--match", "v[0-9]*")
    return f"{last[1:]}-dev" if last else "dev"


version = firmware_version()
env.Append(CPPDEFINES=[("FIRMWARE_VERSION", env.StringifyMacro(version))])  # noqa: F821
print(f"Firmware version: {version}")
