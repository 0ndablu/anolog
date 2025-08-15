import os
import platform
import subprocess

def scan_windows_temp_dirs():
    """
    Scan common Windows temporary directories for suspicious executable/script files.
    Returns a list of suspicious file paths found.
    """
    suspicious_files = []
    temp_dirs = [
        os.environ.get('TEMP'),
        os.environ.get('APPDATA'),
        os.environ.get('ProgramData')
    ]
    for temp_dir in temp_dirs:
        if temp_dir and os.path.isdir(temp_dir):
            for root, dirs, files in os.walk(temp_dir):
                for file in files:
                    filepath = os.path.join(root, file)
                    # Look for files with executable/script extensions
                    if file.lower().endswith(('.exe', '.dll', '.bat', '.cmd', '.scr', '.ps1')):
                        suspicious_files.append(filepath)
    return suspicious_files

def check_windows_registry():
    """
    Check the Windows registry for suspicious AppInit_DLLs entries.
    Returns a list of findings or error messages.
    """
    registry_findings = []
    try:
        output = subprocess.check_output(
            ['reg', 'query', r'HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Windows', '/v', 'AppInit_DLLs'],
            stderr=subprocess.DEVNULL
        )
        lines = output.decode(errors='ignore').splitlines()
        for line in lines:
            if 'AppInit_DLLs' in line:
                registry_findings.append(line.strip())
    except subprocess.CalledProcessError:
        registry_findings.append("AppInit_DLLs key not found or inaccessible.")
    return registry_findings

def scan_linux_temp_dirs():
    """
    Scan common Linux temporary directories for suspicious executable files.
    Returns a list of suspicious file paths found.
    """
    suspicious_files = []
    temp_dirs = ['/tmp', '/dev/shm', '/var/tmp']
    for temp_dir in temp_dirs:
        if os.path.isdir(temp_dir):
            for root, dirs, files in os.walk(temp_dir):
                for file in files:
                    filepath = os.path.join(root, file)
                    # Look for files with executable permissions
                    if os.access(filepath, os.X_OK):
                        suspicious_files.append(filepath)
    return suspicious_files

def check_ld_preload_linux():
    """
    Check for suspicious entries in /etc/ld.so.preload and related environment variables on Linux.
    Returns a list of findings or error messages.
    """
    findings = []
    preload_file = '/etc/ld.so.preload'
    if os.path.isfile(preload_file):
        try:
            with open(preload_file, 'r') as f:
                lines = f.readlines()
                for line in lines:
                    line = line.strip()
                    if line:
                        findings.append(f"Found in ld.so.preload: {line}")
        except Exception as e:
            findings.append(f"Error reading ld.so.preload: {e}")
    else:
        findings.append("ld.so.preload not found.")
    # Check for suspicious environment variables
    env_vars = ['LD_PRELOAD', 'LD_LIBRARY_PATH']
    for var in env_vars:
        value = os.environ.get(var)
        if value:
            findings.append(f"Environment variable {var} is set: {value}")
    return findings


def run_checktemp():
    """
    Main function to check for suspicious files in temporary directories and related persistence mechanisms.
    Returns a list of output lines with the analysis results.
    """
    os_type = platform.system()
    report_lines = [f"Detected operating system: {os_type}", ""]
    if os_type == 'Windows':
        # Scan Windows temp directories and registry
        report_lines.append("Windows temporary directories analysis:")
        temp_files = scan_windows_temp_dirs()
        if temp_files:
            report_lines.extend(temp_files)
        else:
            report_lines.append("No suspicious file found in temporary directories.")
        report_lines.append("")
        report_lines.append("Check for suspicious registry keys:")
        registry_info = check_windows_registry()
        report_lines.extend(registry_info)
    elif os_type in ['Linux', 'Darwin']:
        # Scan Linux/macOS temp directories and check for LD_PRELOAD persistence
        report_lines.append("Linux/macOS temporary directories analysis:")
        temp_files = scan_linux_temp_dirs()
        if temp_files:
            report_lines.extend(temp_files)
        else:
            report_lines.append("No suspicious executable file found in temporary directories.")
        report_lines.append("")
        report_lines.append("Check LD_PRELOAD and ld.so.preload:")
        ld_info = check_ld_preload_linux()
        report_lines.extend(ld_info)
    else:
        report_lines.append("Unsupported operating system for this analysis.")
    return report_lines


# Entry point for script execution
import os
if __name__ == "__main__":
    # Run the temp directory check and collect output lines
    lines = run_checktemp()
    # If called by main.py, print to stdout; otherwise, write to a log file
    if os.environ.get("RUN_BY_MAINPY"):
        for l in lines:
            print(l, end="" if l.endswith("\n") else "\n")
    else:
        with open("checktemp.log", "w") as f:
            f.write("\n".join(lines))

