import platform
import subprocess

def get_windows_processes():
    """
    Retrieve a list of active processes on Windows using PowerShell.
    Returns the process list as a string or an error message.
    """
    try:
        result = subprocess.check_output(["powershell", "-Command", "Get-Process | Select-Object Id, ProcessName, Path, CommandLine"], stderr=subprocess.DEVNULL)
        return result.decode()
    except Exception as e:
        return f"Error retrieving Windows processes: {e}"

def get_wsl_processes():
    """
    Retrieve a list of active processes in WSL (Windows Subsystem for Linux) using a Python script.
    Returns the process list as a string or an error message.
    """
    try:
        # Run a Python script in WSL to get processes
        wsl_script = (
            "import subprocess\n"
            "try:\n"
            "    output = subprocess.check_output(['ps', '-eo', 'pid,comm,args'], stderr=subprocess.DEVNULL).decode()\n"
            "    print(output)\n"
            "except Exception as e:\n"
            "    print(f'Error in WSL: {e}')"
        )
        result = subprocess.check_output(["wsl", "python3", "-c", wsl_script], stderr=subprocess.DEVNULL)
        return result.decode()
    except Exception as e:
        return f"WSL not available or error during execution: {e}"

def get_linux_processes():
    """
    Retrieve a list of active processes on Linux/macOS using ps.
    Returns the process list as a string or an error message.
    """
    try:
        result = subprocess.check_output(["ps", "-eo", "pid,comm,args"], stderr=subprocess.DEVNULL)
        return result.decode()
    except Exception as e:
        return f"Error retrieving Linux/macOS processes: {e}"


def run_checkprocess():
    """
    Main function to check and list active processes depending on the operating system.
    Returns a list of output lines with the analysis results.
    """
    os_type = platform.system()
    report_lines = [f"Detected operating system: {os_type}", ""]
    if os_type == "Windows":
        # List processes on Windows and in WSL
        report_lines.append("Active processes on Windows:")
        report_lines.append(get_windows_processes())
        report_lines.append("\nActive processes in WSL:")
        report_lines.append(get_wsl_processes())
    elif os_type in ["Linux", "Darwin"]:
        # List processes on Linux/macOS
        report_lines.append("Active processes on Linux/macOS:")
        report_lines.append(get_linux_processes())
    else:
        report_lines.append("Unsupported operating system.")
    return report_lines


# Entry point for script execution
import os
if __name__ == "__main__":
    # Run the process check and collect output lines
    lines = run_checkprocess()
    # If called by main.py, print to stdout; otherwise, write to a log file
    if os.environ.get("RUN_BY_MAINPY"):
        for l in lines:
            print(l, end="" if l.endswith("\n") else "\n")
    else:
        with open("checkprocess.log", "w", encoding="utf-8") as f:
            f.write("\n".join(lines))