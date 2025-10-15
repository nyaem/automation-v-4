# file: app.py
import asyncio
import sys
import concurrent.futures
from flask import Flask, render_template, request, jsonify

# Solusi untuk OSError: [WinError 6] di Windows saat shutdown
if sys.platform == "win32" and sys.version_info >= (3, 8):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from checkers.virustotal import check_virustotal
from checkers.ctx import check_ctx
from checkers.otx import check_otx
from checkers.ibm_xforce import check_ibm_xforce
# from checkers.cyfirma import check_cyfirma

app = Flask(__name__)

# --- FUNGSI FORMATTING YANG DIPERBARUI ---
def format_results_to_string(results, hash_value, file_name):
    """Mengubah dictionary hasil menjadi string dengan format header baru."""
    
    # Siapkan string untuk nama file, tambahkan spasi di depan jika ada isinya
    file_info_str = f" ({file_name})" if file_name else ""
    
    # BARU: Buat baris header sesuai format "1. hash (nama file)"
    output_lines = [f"1. {hash_value}{file_info_str}"]

    sorted_platforms = ["Cyfirma", "VirusTotal", "IBM X-Force", "OTX AlienVault", "CTX.io"]

    for platform in sorted_platforms:
        result = results.get(platform)
        if result is None: continue

        line = ""
        # Logika untuk setiap platform tetap sama, diawali dengan '*'
        if platform == "Cyfirma":
            if isinstance(result, dict):
                line = f"* Cyfirma {result.get('severity','')} {result.get('score','')} {result.get('category','')}"
            else:
                line = f"* Cyfirma not checked"
        # ... (logika platform lain tidak berubah)
        elif platform == "VirusTotal":
            if isinstance(result, dict):
                label = result.get('label', '').replace('.', ' ', 1).capitalize()
                line = f"* Virus Total {result.get('score_str', '')} {label}".strip()
            else:
                line = f"* Virus Total {result}"
        elif platform == "IBM X-Force":
            line = f"* Ibm exchange {result}"
        elif platform == "OTX AlienVault":
            if isinstance(result, dict):
                line = f"* Otx alienvault {result.get('pulses', 0)} {result.get('risk', 'none')}"
            else:
                line = f"* Otx alienvault {result}"
        elif platform == "CTX.io":
            if isinstance(result, dict):
                line = f"* CTX {result.get('status', 'error').lower()}"
            else:
                line = f"* CTX {result}"
        
        if line:
            output_lines.append(line)
            
    return "\n".join(output_lines)

def run_hash_checks(hash_value):
    # ... (fungsi ini tidak berubah)
    checkers = {
        "VirusTotal": check_virustotal, "CTX.io": check_ctx,
        "OTX AlienVault": check_otx, "IBM X-Force": check_ibm_xforce,
    }
    results = {}
    with concurrent.futures.ThreadPoolExecutor() as executor:
        future_map = {executor.submit(func, hash_value): name for name, func in checkers.items()}
        for future in concurrent.futures.as_completed(future_map):
            name = future_map[future]
            try: results[name] = future.result()
            except Exception as exc: results[name] = f"Error: {exc}"
    return results

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/check', methods=['POST'])
def api_check():
    data = request.get_json()
    if not data: return jsonify({"error": "Invalid request"}), 400

    ioc_value = data.get('ioc_value')
    ioc_type = data.get('ioc_type')
    # DIUBAH: Ambil juga nama file dari request
    file_name = data.get('file_name', '') 

    if not ioc_value: return jsonify({"error": "IoC value cannot be empty"}), 400

    results_dict = {}
    if ioc_type == 'hash':
        results_dict = run_hash_checks(ioc_value)
    else:
        return jsonify({"results": f"* {ioc_type.upper()} checks are not implemented yet."})

    # DIUBAH: Kirim ioc_value dan file_name ke fungsi formatting
    formatted_string = format_results_to_string(results_dict, ioc_value, file_name)
    
    return jsonify({"results": formatted_string})

if __name__ == '__main__':
    app.run(debug=True)