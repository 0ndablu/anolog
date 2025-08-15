import platform
import subprocess



# List of ports to check for suspicious activity
target_ports = [21, 22, 23, 25, 80, 443, 3306, 8080]


def run_checkports():
    """
    Main function to check for suspicious processes listening on common ports.
    Returns a list of output lines with the analysis results.
    """
    output_lines = []
    os_type = platform.system()
    output_lines.append(f"Detected operating system: {os_type}\n")
    if os_type in ['Linux', 'Darwin']:
        # Scan for processes listening on target ports on Linux/macOS
        found = False
        try:
            result = subprocess.check_output(['netstat', '-tulnp'], stderr=subprocess.DEVNULL)
            lines = result.decode().split('\n')
            for line in lines:
                for port in target_ports:
                    if f":{port} " in line:
                        parts = line.split()
                        if len(parts) >= 7 and '/' in parts[6]:
                            pid, name = parts[6].split('/')
                            output_lines.append(f"  Process found:")
                            output_lines.append(f"  PID: {pid}")
                            output_lines.append(f"  Name: {name}")
                            output_lines.append(f"  Port: {port}\n")
                            found = True
            if not found:
                output_lines.append(f"No suspicious process found on ports {target_ports}.")
        except Exception as e:
            output_lines.append(f"Error during scan: {e}")
    elif os_type == 'Windows':
        # Scan for processes listening on target ports on Windows
        found = False
        try:
            result = subprocess.check_output(['netstat', '-ano'], stderr=subprocess.DEVNULL)
            lines = result.decode().split('\n')
            found_pids = set()
            for line in lines:
                for port in target_ports:
                    if f":{port} " in line and "LISTENING" in line:
                        parts = line.split()
                        if len(parts) >= 5:
                            pid = parts[-1]
                            found_pids.add(pid)
            for pid in found_pids:
                try:
                    proc_info = subprocess.check_output(['tasklist', '/FI', f'PID eq {pid}'], stderr=subprocess.DEVNULL)
                    output_lines.append(proc_info.decode())
                    found = True
                except Exception:
                    output_lines.append(f"Unable to get info for PID {pid}")
            if not found:
                output_lines.append(f"No suspicious process found on ports {target_ports}")
        except Exception as e:
            output_lines.append(f"Error during scan: {e}")
    else:
        output_lines.append("Unsupported operating system.")
    return output_lines


# Entry point for script execution
import os
if __name__ == "__main__":
    # Run the port check and collect output lines
    lines = run_checkports()
    # If called by main.py, print to stdout; otherwise, write to a log file
    if os.environ.get("RUN_BY_MAINPY"):
        for l in lines:
            print(l, end="" if l.endswith("\n") else "\n")
    else:
        with open("checkports.log", "w") as f:
            f.write("\n".join(lines))

