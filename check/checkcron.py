# Import required modules
import os
import platform
import subprocess

def collect_linux_cron_info():
    """
    Collect information about scheduled tasks (cron jobs) on Linux/WSL systems.
    Returns a list of output lines with details about system and user crontabs.
    """
    output = []
    output.append("=== Linux/WSL Scheduled Tasks ===\n")

    # Read the main system crontab file
    crontab_path = "/etc/crontab"
    if os.path.exists(crontab_path):
        output.append(f"Contents of {crontab_path}:\n")
        with open(crontab_path, 'r') as f:
            output.extend(f.readlines())
        output.append("\n")

    # Read the contents of cron.* directories (hourly, daily, weekly, monthly)
    cron_dirs = ["/etc/cron.hourly", "/etc/cron.daily", "/etc/cron.weekly", "/etc/cron.monthly"]
    for cron_dir in cron_dirs:
        if os.path.isdir(cron_dir):
            output.append(f"Files in {cron_dir}:\n")
            for fname in os.listdir(cron_dir):
                output.append(f"  {fname}\n")
            output.append("\n")

    # Get user-specific crontabs by iterating over all users
    try:
        users = subprocess.check_output("cut -d: -f1 /etc/passwd", shell=True).decode().splitlines()
        for user in users:
            try:
                crontab = subprocess.check_output(f"crontab -l -u {user}", shell=True, stderr=subprocess.DEVNULL).decode()
                output.append(f"Crontab for user {user}:\n{crontab}\n")
            except subprocess.CalledProcessError:
                continue
    except Exception as e:
        output.append(f"Error retrieving user crontabs: {e}\n")

    return output

def collect_windows_task_info():
    """
    Collect information about scheduled tasks on Windows systems using schtasks.
    Returns a list of output lines with the scheduled tasks or errors.
    """
    output = []
    output.append("=== Windows Scheduled Tasks ===\n")
    try:
        result = subprocess.check_output(["schtasks"], stderr=subprocess.DEVNULL).decode(errors='ignore')
        output.append(result)
    except Exception as e:
        output.append(f"Error retrieving scheduled tasks: {e}\n")
    return output


def run_checkcron():
    """
    Main function to check scheduled tasks depending on the operating system.
    Returns a list of output lines with the analysis results.
    """
    os_type = platform.system()
    report_lines = []
    if os_type in ["Linux", "Darwin"]:
        # Collect cron info for Linux/macOS
        report_lines.extend(collect_linux_cron_info())
    elif os_type == "Windows":
        # Try to collect cron info from WSL if available
        try:
            wsl_output = subprocess.check_output([
                "wsl", "python3", "-c",
                "import os; print('\\n'.join(os.listdir('/etc/cron.daily')) if os.path.isdir('/etc/cron.daily') else 'No cron.daily')"
            ], stderr=subprocess.DEVNULL).decode()
            report_lines.append("=== WSL Scheduled Tasks (cron.daily) ===\n")
            report_lines.append(wsl_output + "\n")
        except Exception:
            report_lines.append("WSL not available or cron.daily not accessible.\n")
        # Collect Windows scheduled tasks
        report_lines.extend(collect_windows_task_info())
    else:
        report_lines.append("Unsupported operating system.\n")
    return report_lines


# Entry point for script execution
import os
if __name__ == "__main__":
    # Run the cron check and collect output lines
    lines = run_checkcron()
    # If called by main.py, print to stdout; otherwise, write to a log file
    if os.environ.get("RUN_BY_MAINPY"):
        for l in lines:
            print(l, end="" if l.endswith("\n") else "\n")
    else:
        with open("checkcron.log", "w") as f:
            f.writelines(lines)
        print("checkcron.log")
