import sys
import os
import re
import html
import json

def parse_out_details(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
    except Exception as e:
        print(f"Erreur lors de la lecture du fichier {filepath}: {e}")
        sys.exit(1)

    pattern = r'={80}\n \(Mode: (\w+)\)\n={80}'
    chunks = re.split(pattern, content)
    
    tests = []
    
    i = 1
    while i < len(chunks):
        mode = chunks[i]
        body = chunks[i+1]
        i += 2
        
        test_match = re.search(r'\[FAIL\] Test: (.+)', body)
        if not test_match:
            continue
        test_path = test_match.group(1).strip()
        
        step_match = re.search(r'/categories/([^/]+)/', test_path)
        step = step_match.group(1) if step_match else "General"
        
        exit_code_match = re.search(r'EXIT CODE:\n\s*Attendu : (.*)\n\s*Obtenu  :\n(.*)', body)
        
        stdout_match = re.search(
            r'STDOUT \(Sortie\):\n\s*\[Attendu\] :\n(.*?)\n\s*-{10,}\n\s*\[Obtenu\]  :\n(.*?)(?:\n\nSTDERR|$)', 
            body, 
            re.DOTALL
        )
        
        stderr_match = re.search(
            r'STDERR \(Erreur\):\n\s*\[Obtenu\]  :\n(.*)', 
            body, 
            re.DOTALL
        )
        
        test_info = {
            'mode': mode,
            'step': step,
            'path': test_path,
            'exit_expected': exit_code_match.group(1).strip() if exit_code_match else '?',
            'exit_got': exit_code_match.group(2).strip() if exit_code_match else '?',
            'stdout_expected': stdout_match.group(1) if stdout_match else '',
            'stdout_got': stdout_match.group(2) if stdout_match else '',
            'stderr_got': stderr_match.group(1) if stderr_match else ''
        }
        tests.append(test_info)
        
    return tests

def generate_html(tests, output_file):
    tests.sort(key=lambda x: (x['step'], x['path'], x['mode']))

    steps = sorted(list(set(t['step'] for t in tests)))
    modes = sorted(list(set(t['mode'] for t in tests)))

    step_options = '<option value="all">Tous les Steps</option>' + ''.join([f'<option value="{s}">{s}</option>' for s in steps])
    mode_options = '<option value="all">Tous les Modes</option>' + ''.join([f'<option value="{m}">{m}</option>' for m in modes])

    html_part1 = f"""<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Rapport de Tests 42sh</title>
    <style>
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 20px; background-color: #f5f7fa; color: #333; }}
        h1 {{ color: #2c3e50; text-align: center; margin-bottom: 30px; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        
        /* Filters */
        .controls {{ display: flex; gap: 15px; justify-content: center; margin-bottom: 20px; flex-wrap: wrap; }}
        .filter-group {{ display: flex; align-items: center; gap: 10px; background: #fff; padding: 10px 15px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }}
        select {{ padding: 8px 12px; border: 1px solid #e1e4e8; border-radius: 4px; font-size: 1em; outline: none; }}
        select:focus {{ border-color: #3498db; }}
        .counter {{ font-weight: bold; color: #e74c3c; }}

        .summary {{ background: #fff; padding: 20px; border-radius: 8px; margin-bottom: 25px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); text-align: center; font-size: 1.2em; }}
        
        .test-case {{ background: #fff; margin-bottom: 15px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); overflow: hidden; border: 1px solid #e1e4e8; }}
        .test-case.hidden {{ display: none; }}
        
        summary {{ cursor: pointer; padding: 15px 20px; background: #fff; display: flex; align-items: center; justify-content: space-between; transition: background 0.2s; list-style: none; }}
        summary:hover {{ background: #f8f9fa; }}
        summary::-webkit-details-marker {{ display: none; }}
        
        .test-header-left {{ display: flex; align-items: center; gap: 15px; overflow: hidden; }}
        .test-path {{ font-weight: 600; color: #2c3e50; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; direction: rtl; text-align: left; }}
        
        .tags {{ display: flex; gap: 10px; }}
        .tag {{ padding: 4px 8px; border-radius: 4px; font-size: 0.75em; font-weight: bold; text-transform: uppercase; color: #fff; }}
        .tag.mode {{ background: #34495e; }}
        .tag.step {{ background: #2980b9; }}
        
        .test-details {{ padding: 20px; border-top: 1px solid #e1e4e8; background-color: #fafbfc; display: none; }}
        details[open] .test-details {{ display: block; }}
        
        .section {{ margin-bottom: 20px; }}
        .section:last-child {{ margin-bottom: 0; }}
        .section-title {{ font-weight: bold; margin-bottom: 10px; color: #555; border-bottom: 2px solid #eee; padding-bottom: 5px; }}
        
        pre {{ background: #2d2d2d; color: #f8f8f2; padding: 15px; border-radius: 6px; overflow-x: auto; font-family: 'Consolas', 'Monaco', monospace; margin: 0; white-space: pre-wrap; font-size: 0.9em; line-height: 1.4; }}
        
        .diff-container {{ display: flex; gap: 20px; }}
        .diff-col {{ flex: 1; min-width: 0; display: flex; flex-direction: column; }}
        .diff-header {{ font-size: 0.9em; font-weight: bold; color: #7f8c8d; margin-bottom: 5px; text-transform: uppercase; letter-spacing: 0.5px; }}
        
        /* Specific coloring for expected/got headers */
        .diff-col.expected .diff-header {{ color: #27ae60; }}
        .diff-col.got .diff-header {{ color: #e74c3c; }}

        @media (max-width: 768px) {{
            .diff-container {{ flex-direction: column; }}
        }}
    </style>
    <script>
        function filterTests() {{
            const stepFilter = document.getElementById('stepFilter').value;
            const modeFilter = document.getElementById('modeFilter').value;
            const testCases = document.querySelectorAll('.test-case');
            let visibleCount = 0;

            testCases.forEach(test => {{
                const step = test.getAttribute('data-step');
                const mode = test.getAttribute('data-mode');
                
                const stepMatch = (stepFilter === 'all' || step === stepFilter);
                const modeMatch = (modeFilter === 'all' || mode === modeFilter);

                if (stepMatch && modeMatch) {{
                    test.classList.remove('hidden');
                    visibleCount++;
                }} else {{
                    test.classList.add('hidden');
                }}
            }});

            document.getElementById('failCount').textContent = visibleCount;
        }}
    </script>
</head>
<body>
    <div class="container">
        <h1>Rapport de Tests 42sh</h1>
        
        <div class="controls">
            <div class="filter-group">
                <label for="stepFilter">Step:</label>
                <select id="stepFilter" onchange="filterTests()">
                    {step_options}
                </select>
            </div>
            <div class="filter-group">
                <label for="modeFilter">Mode:</label>
                <select id="modeFilter" onchange="filterTests()">
                    {mode_options}
                </select>
            </div>
        </div>

        <div class="summary">
            Tests échoués affichés : <strong id="failCount">{len(tests)}</strong>
        </div>
"""
    
    html_body = ""
    for test in tests:
        display_path = test['path']
        if '/tests/' in display_path:
            display_path = display_path.split('/tests/', 1)[1]
            
        test_block = f"""
        <details class="test-case" data-step="{test['step']}" data-mode="{test['mode']}">
            <summary>
                <div class="test-header-left">
                    <span class="test-path" title="{html.escape(test['path'])}">{html.escape(display_path)}</span>
                </div>
                <div class="tags">
                    <span class="tag step">{test['step']}</span>
                    <span class="tag mode">{test['mode']}</span>
                </div>
            </summary>
            <div class="test-details">
                <div class="section">
                    <div class="section-title">Exit Code</div>
                    <div class="diff-container">
                        <div class="diff-col expected">
                            <div class="diff-header">Attendu</div>
                            <pre>{html.escape(test['exit_expected'])}</pre>
                        </div>
                        <div class="diff-col got">
                            <div class="diff-header">Obtenu</div>
                            <pre>{html.escape(test['exit_got'])}</pre>
                        </div>
                    </div>
                </div>

                <div class="section">
                    <div class="section-title">STDOUT</div>
                    <div class="diff-container">
                        <div class="diff-col expected">
                            <div class="diff-header">Attendu</div>
                            <pre>{html.escape(test['stdout_expected'])}</pre>
                        </div>
                        <div class="diff-col got">
                            <div class="diff-header">Obtenu</div>
                            <pre>{html.escape(test['stdout_got'])}</pre>
                        </div>
                    </div>
                </div>

                <div class="section">
                    <div class="section-title">STDERR</div>
                     <div class="diff-col got">
                            <div class="diff-header">Obtenu</div>
                            <pre>{html.escape(test['stderr_got'])}</pre>
                    </div>
                </div>
            </div>
        </details>
"""
        html_body += test_block

    html_footer = """
    </div>
</body>
</html>
"""
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_part1 + html_body + html_footer)
        print(f"✅ Rapport HTML généré avec succès : {output_file}")
    except Exception as e:
        print(f"❌ Erreur lors de l'écriture du rapport : {e}")

if __name__ == "__main__":
    out_details_path = "tests/out_details"
    report_path = "tests/report.html"
    
    # Allow arguments to override
    if len(sys.argv) > 1:
        out_details_path = sys.argv[1]
    if len(sys.argv) > 2:
        report_path = sys.argv[2]
    
    # Check current dir if not in tests/
    if not os.path.exists(out_details_path) and os.path.exists("out_details"):
        out_details_path = "out_details"
        report_path = "report.html"
    
    if not os.path.exists(out_details_path):
        print(f"⚠️ Fichier '{out_details_path}' introuvable. Assurez-vous d'avoir lancé les tests (make check).")
        # Generate an empty report or exit
        sys.exit(1)
        
    print(f"Lecture de {out_details_path}...")
    tests = parse_out_details(out_details_path)
    print(f"{len(tests)} échecs trouvés. Génération du HTML...")
    generate_html(tests, report_path)
