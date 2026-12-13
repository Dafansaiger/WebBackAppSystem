import os
import subprocess

def CopyFROMMY(pathMY, pathTO):
    os.makedirs(pathTO, exist_ok=True)
    result = subprocess.run(
        ["robocopy", str(pathMY), str(pathTO), "/MIR", "/W:0", "/R:0"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    return result.returncode

def CopyTOMY(pathMY, pathFROM):
    os.makedirs(pathMY, exist_ok=True)
    result = subprocess.run(
        ["robocopy", str(pathFROM), str(pathMY), "/MIR", "/W:0", "/R:0"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    return result.returncode
