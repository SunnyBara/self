import os
import subprocess
import sys
import glob

BIN_PATH = os.environ.get("BIN_PATH")
OUTPUT_FILE = os.environ.get("OUTPUT_FILE")
OUTPUT_FILE_DETAILS = "out_details"
COVERAGE = os.environ.get("COVERAGE") == "yes"

def run_shell(binary, script_path, mode="file"):
    try:
        if mode == "file":
            proc = subprocess.run(
                [binary, script_path],
                capture_output=True,
                text=True,
                timeout=5
            )
        elif mode == "stdin":
            with open(script_path, 'r') as f:
                content = f.read()
            proc = subprocess.run(
                [binary],
                input=content,
                capture_output=True,
                text=True,
                timeout=5
            )
        elif mode == "argument":
            with open(script_path, 'r') as f:
                content = f.read()
            proc = subprocess.run(
                [binary, "-c", content],
                capture_output=True,
                text=True,
                timeout=5
            )
        else:
            return None, None, f"UNKNOWN MODE {mode}"

        return proc.stdout, proc.stderr, proc.returncode
    except subprocess.TimeoutExpired:
        return None, None, "TIMEOUT"
    except Exception as e:
        return None, None, str(e)


def main():
    if not BIN_PATH or not OUTPUT_FILE:
        print("Erreur : BIN_PATH et OUTPUT_FILE doivent être définis.")
        sys.exit(1)

    SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
    
    if len(sys.argv) > 1:
        target_subfolder = sys.argv[1]
        search_pattern = os.path.join(SCRIPT_DIR, "categories", target_subfolder, "*.sh")
        print(f"--- Filtre activé : Recherche dans categories/{target_subfolder} ---")
    else:
        search_pattern = os.path.join(SCRIPT_DIR, "categories/**/*.sh")
    
    test_files = sorted(glob.glob(search_pattern, recursive=True))
    total_tests = 0
    passed_tests = 0
    failed_logs = []

    modes = ["file", "stdin", "argument"]

    if not test_files:
        print("Aucun fichier de test trouvé pour ce filtre.")
        with open(OUTPUT_FILE, "w") as f: f.write("0")
        return

    print(f"--- Lancement de la Testsuite (Mode Coverage: {COVERAGE}) ---")
    print(f"Fichiers trouvés : {len(test_files)}")

    for test_path in test_files:
        with open(test_path, 'r') as f:
            lines = f.readlines()
        is_single_line = len(lines) <= 1

        for mode in modes:
            if mode == "argument" and not is_single_line:
                continue

            total_tests += 1
            out_42, err_42, code_42 = run_shell(BIN_PATH, test_path, mode)
            out_ref, err_ref, code_ref = run_shell("bash", test_path, mode) 
            
            if out_42 == out_ref and code_42 == code_ref:
                passed_tests += 1
                print(f" [PASS] [{mode}] {test_path}")
            else:
                print(f" [FAIL] [{mode}] {test_path}")
                
                fail_msg = f"""
{'='*80}
 (Mode: {mode})
{'='*80}
[FAIL] Test: {test_path}
{'='*40}
EXIT CODE:
  Attendu : {code_ref}
  Obtenu  :
{code_42}

STDOUT (Sortie):
  [Attendu] :
{out_ref}
  ------------------
  [Obtenu]  :
{out_42}

STDERR (Erreur):
  [Obtenu]  :
{err_42}
"""
                failed_logs.append(fail_msg)

    percentage = int((passed_tests / total_tests) * 100)

    with open(OUTPUT_FILE_DETAILS, "w") as f:
        f.write(f"{percentage}\n")
        if failed_logs:
            f.write("\n\n=== DETAILS DES ECHECS ===\n")
            for log in failed_logs:
                f.write(log)
    
    with open(OUTPUT_FILE, "w") as f:
        f.write(f"{percentage}\n")
    
    print(f"\nScore global : {percentage}%")
    if failed_logs:
        print(f"Les détails des {len(failed_logs)} erreurs ont été écrits dans {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
