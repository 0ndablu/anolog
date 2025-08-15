# anolog  
## Anomaly Log Collector

This is a cross-platform Python toolkit that collects and aggregates  
key security-related information from your system. It runs a suite of  
modular scripts, then consolidates all findings into a single log file  
designed for LLM-based analysis. With the anomalies log you can quickly  
check for IOC. Run on Windows, Linux, or macOS systems.

This project automatically collects security information from your  
system using several Python scripts, each dedicated to a specific  
aspect (processes, ports, cron, PAM, temp, etc.). All results are  
aggregated into a single `checkanomaly.log` file, ready for manual or  
LLM-based analysis.

## How it works

- The check scripts are located in the `check/` folder.  
- Run `main.py` from the project root.  
- The `checkanomaly.log` file will be generated in the root, with a  
  suggested prompt for LLM analysis at the top.  
- If you run a single script (e.g. `python check/checkports.py`), only  
  the corresponding log file (e.g. `checkports.log`) will be generated.  
- If you add new scripts to the `check/` folder, they will be  
  automatically included in the analysis by `main.py`.  
- If you run on Windows and WSL is installed, WSL will also be checked.

## Prerequisites

- Python 3.7 or higher  
- On Windows, for some checks, PowerShell is used.  
- On Linux/macOS, some scripts require read permissions on system files  
  (e.g. `/etc/cron*`, `/etc/pam.d/`).  
- The following commands must be available:  
  `netstat`, `ps`, `tasklist`, `schtasks`, `reg`  
- These are usually available by default, but if not, install them  
  using your system's package manager.

## Output

The `checkanomaly.log` file contains:
- A suggested prompt for LLM
- The output of all scripts, separated and identified

## Example LLM prompt

```
Analyze the checkanomaly.log file and report any security anomalies, 
suspicious processes, uncommon open ports, suspicious files in temporary 
directories, unusual PAM configurations, or anomalous scheduled tasks. 
Provide a detailed list of possible threats or suspicious behaviors found, 
explaining the reason for each report.

```

## Notes
 You can customize or add new scripts in the `check/` folder, 
 following the same logic. The structure is designed to be easily
 extensible and compatible with both Windows and Linux/macOS.
