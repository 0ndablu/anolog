

import subprocess
import os

def get_script_log_pairs():
	script_log = []
	check_dir = os.path.join(os.path.dirname(__file__), 'check')
	for fname in os.listdir(check_dir):
		if fname.endswith('.py'):
			script = os.path.join('check', fname)
			logname = None
			with open(os.path.join(check_dir, fname), 'r', encoding='utf-8', errors='ignore') as f:
				for line in f:
					if 'open(' in line and ('.log' in line or '.txt' in line):
						start = line.find('open(')
						quote = line.find('"', start)
						if quote == -1:
							quote = line.find("'", start)
						if quote != -1:
							endq = line.find('"', quote+1)
							if endq == -1:
								endq = line.find("'", quote+1)
							if endq != -1:
								logname = line[quote+1:endq]
								break
			if not logname:
				logname = fname.replace('.py', '.log')
			script_log.append((script, logname))
	return script_log

def run_script(script, outfile):
	env = os.environ.copy()
	env["RUN_BY_MAINPY"] = "1"
	result = subprocess.run(["python", script], capture_output=True, text=True, env=env)
	if result.returncode != 0:
		print(f"Error running {script}: {result.stderr}")
	else:
		# Append the script output
		outfile.write(f"===== {script} =====\n")
		outfile.write(result.stdout)
		if not result.stdout.endswith("\n"):
			outfile.write("\n")
		outfile.write("\n")



if __name__ == "__main__":
	script_log_pairs = get_script_log_pairs()
	prompt = (
		"You are a cybersecurity expert:\n"
		"Analyze the checkanomaly.log file and report any security anomalies, suspicious processes, uncommon open ports, suspicious files in temporary directories, unusual PAM configurations, or anomalous scheduled tasks. Provide a detailed list of possible threats or suspicious behaviors found, explaining the reason for each report.\n\n"
	)
	with open("checkanomaly.log", 'w', encoding='utf-8') as outfile:
		outfile.write(prompt)
		for script, _ in script_log_pairs:
			run_script(script, outfile)

	print("\nAnalysis completed. All results have been collected in checkanomaly.log\n")
	print("Suggested prompt for LLM:")
	print("""
Analyze the checkanomaly.log file and report any security anomalies, suspicious processes, uncommon open ports, suspicious files in temporary directories, unusual PAM configurations, or anomalous scheduled tasks. Provide a detailed list of possible threats or suspicious behaviors found, explaining the reason for each report.
""")
