
# Import required modules
import os
import platform
import subprocess

def analyze_pam_linux(output_lines):
    """
    Analyze PAM configuration files on Linux systems and append findings to output_lines.
    """
    pam_dir = "/etc/pam.d/"
    if os.path.isdir(pam_dir):
        output_lines.append("PAM modules analysis:\n")
        # Iterate through each file in the PAM directory
        for filename in os.listdir(pam_dir):
            filepath = os.path.join(pam_dir, filename)
            if os.path.isfile(filepath):
                output_lines.append(f"Service: {filename}")
                # Read and append non-comment lines from each PAM config file
                with open(filepath, 'r') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith("#"):
                            output_lines.append(f"  {line}")
                output_lines.append("")
    else:
        output_lines.append("PAM directory does not exist.")

def analyze_pam_wsl(output_lines):
    """
    Attempt to analyze PAM configuration files inside WSL (Windows Subsystem for Linux).
    Appends the results or errors to output_lines.
    """
    try:
        # Python script to run inside WSL to analyze PAM configs
        wsl_script = (
            "import os\n"
            "pam_dir = '/etc/pam.d/'\n"
            "if os.path.isdir(pam_dir):\n"
            "    print('PAM modules analysis in WSL:\\n')\n"
            "    for filename in os.listdir(pam_dir):\n"
            "        filepath = os.path.join(pam_dir, filename)\n"
            "        if os.path.isfile(filepath):\n"
            "            print(f'Service: {filename}')\n"
            "            with open(filepath, 'r') as f:\n"
            "                for line in f:\n"
            "                    line = line.strip()\n"
            "                    if line and not line.startswith('#'):\n"
            "                        print(f'  {line}')\n"
            "            print()\n"
            "else:\n"
            "    print('PAM directory does not exist in WSL.')\n"
        )
        # Run the script inside WSL using python3
        result = subprocess.run(['wsl', 'python3', '-c', wsl_script], capture_output=True, text=True)
        if result.returncode == 0:
            output_lines.append(result.stdout)
        else:
            output_lines.append("Error running in WSL.")
            output_lines.append(result.stderr)
    except FileNotFoundError:
        output_lines.append("WSL is not available on this Windows system.")


def run_checkpam():
    """
    Main function to check PAM configuration depending on the operating system.
    Returns a list of output lines with the analysis results.
    """
    output_lines = []
    os_type = platform.system()
    output_lines.append(f"Detected operating system: {os_type}\n")
    if os_type in ['Linux', 'Darwin']:
        # Directly analyze PAM on Linux or macOS
        analyze_pam_linux(output_lines)
    elif os_type == 'Windows':
        # Try to analyze PAM inside WSL if on Windows
        analyze_pam_wsl(output_lines)
    else:
        output_lines.append("Unsupported operating system.")
    return output_lines


# Entry point for script execution
import os
if __name__ == "__main__":
    # Run the PAM check and collect output lines
    lines = run_checkpam()
    # If called by main.py, print to stdout; otherwise, write to a log file
    if os.environ.get("RUN_BY_MAINPY"):
        for l in lines:
            print(l, end="" if l.endswith("\n") else "\n")
    else:
        with open("checkPAM.log", "w") as log_file:
            log_file.write("\n".join(lines))




