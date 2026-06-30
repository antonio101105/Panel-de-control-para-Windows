import platform
import psutil
import subprocess
from datetime import datetime
from flask import Flask, render_template_string

app = Flask(__name__)

def convertir_bytes(bytes, sufijo="B"):
    factor = 1024
    for unidad in ["", "K", "M", "G", "T", "P"]:
        if bytes < factor:
            return f"{bytes:.2f} {unidad}{sufijo}"
        bytes /= factor

def obtener_modelo_cpu():
    """Extrae el nombre comercial exacto de la CPU directamente desde el hardware."""
    if platform.system() == "Windows":
        try:
            salida = subprocess.check_output("wmic cpu get name", shell=True).decode(errors='ignore').split('\n')
            for linea in salida:
                if "Intel" in linea or "AMD" in linea:
                    return linea.strip()
        except:
            pass
    return platform.processor()

def obtener_datos_seguridad_ps():
    """Consulta el estado real de seguridad aislando la ejecución en PowerShell."""
    antivirus_status = "No detectado"
    firewall_status = "Desconocido"
    
    if platform.system() == "Windows":
        try:
            # Script unificado en PowerShell con máscaras de bits exactas independientes del idioma
            ps_script = (
                "$avList = Get-CimInstance -Namespace root/SecurityCenter2 -ClassName AntivirusProduct; "
                "if ($avList) { "
                "  $av = $avList | Select-Object -First 1; "
                "  $active = (($av.productState -band 0xF000) -eq 0x1000); "
                "  Write-Output \"AV:$($av.displayName):$active\"; "
                "} else { "
                "  $mp = Get-MpComputerStatus; "
                "  if ($mp.AntivirusEnabled -eq $true -or $mp.AMServiceEnabled -eq $true) { Write-Output \"AV:Windows Defender:True\" } "
                "  else { Write-Output \"AV:Windows Defender:False\" } "
                "}; "
                "$fwList = Get-CimInstance -Namespace root/SecurityCenter2 -ClassName FirewallProduct; "
                "if ($fwList) { "
                "  $fw = $fwList | Select-Object -First 1; "
                "  $activeFw = (($fw.productState -band 0xF000) -eq 0x1000); "
                "  Write-Output \"FW:$activeFw\"; "
                "} else { "
                "  $fwNative = (Get-NetFirewallProfile -Profile Domain,Public,Private).Enabled; "
                "  if ($fwNative -contains $false -or $fwNative -eq $false) { Write-Output \"FW:False\" } else { Write-Output \"FW:True\" } "
                "}"
            )
            
            proceso = subprocess.Popen(['powershell', '-Command', ps_script], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            stdout, _ = proceso.communicate()
            
            for linea in stdout.splitlines():
                if linea.startswith("AV:"):
                    partes = linea.split(':')
                    if len(partes) >= 3:
                        nombre = partes[1].strip()
                        activo = partes[2].strip() == "True"
                        antivirus_status = f"{nombre} (" + ("Activo" if activo else "Inactivo") + ")"
                elif linea.startswith("FW:"):
                    partes_fw = linea.split(':')
                    if len(partes_fw) >= 2:
                        activo_fw = partes_fw[1].strip() == "True"
                        firewall_status = "Activado y Protegiendo" if activo_fw else "Desactivado (¡Peligro!)"
        except:
            antivirus_status = "Error de análisis"
            firewall_status = "Error de análisis"

    # Puertos locales a la escucha (LISTEN)
    puertos_formateados = []
    try:
        conexiones = psutil.net_connections(kind='inet')
        puertos = []
        for conn in conexiones:
            if conn.status == 'LISTEN':
                puertos.append((conn.laddr.port, conn.pid))
        if ports_exist := puertos:
            ports_exist = list(set(ports_exist))
            ports_exist.sort()
            puertos_formateados = [f"Puerto: {p[0]:<5} (PID: {p[1]})" for p in ports_exist[:8]]
    except psutil.AccessDenied:
        puertos_formateados = ["Acceso denegado (Ejecutar como Admin)"]

    return {
        "usuarios": list(set([u.name for u in psutil.users()])), 
        "puertos": puertos_formateados,
        "firewall": firewall_status,
        "antivirus": antivirus_status
    }

def obtener_datos_discos():
    """Recopila información en tiempo real de los discos locales."""
    lista_discos = []
    for particion in psutil.disk_partitions():
        if 'cdrom' in particion.opts or particion.fstype == '':
            continue
        try:
            uso = psutil.disk_usage(particion.mountpoint)
            lista_discos.append({
                "dispositivo": particion.device,
                "montaje": particion.mountpoint,
                "tipo": particion.fstype,
                "total": convertir_bytes(uso.total),
                "usado": convertir_bytes(uso.used),
                "libre": convertir_bytes(uso.free),
                "porcentaje": uso.percent
            })
        except PermissionError:
            continue
    return lista_discos

# Interfaz Web profesional estructurada en 4 cuadrantes
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta http-equiv="refresh" content="5">
    <title>Panel de Control | Sistema</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-950 text-gray-200 font-sans p-8">

    <div class="max-w-7xl mx-auto">
        <header class="mb-8 border-b border-gray-800 pb-4 flex justify-between items-end">
            <div>
                <h1 class="text-4xl font-bold text-blue-500">Dashboard de Monitorización</h1>
                <p class="text-gray-400 mt-1">Infraestructura Local | Sistema: {{ sys.node }}</p>
            </div>
            <div class="text-right text-sm text-gray-600">
                Última actualización: {{ tiempo }}
            </div>
        </header>

        <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
            
            <div class="bg-gray-900 p-7 rounded-2xl shadow-xl border border-gray-800 flex flex-col justify-between">
                <div>
                    <div class="flex items-center gap-3 mb-5 border-b border-gray-700 pb-3">
                        <span class="text-3xl">⚙️</span>
                        <h2 class="text-2xl font-semibold text-white">Procesador (CPU)</h2>
                    </div>
                    <div class="space-y-2 text-gray-300">
                        <p><span class="text-gray-500">Modelo:</span> <span class="font-medium text-white">{{ cpu.modelo }}</span></p>
                        <p><span class="text-gray-500">Métrica:</span> <span class="font-medium">{{ cpu.fisicos }} Cores Físicos / {{ cpu.hilos }} Hilos</span></p>
                    </div>
                </div>
                <div class="mt-6 pt-4 border-t border-gray-800">
                    <p class="mb-2 text-sm text-gray-400">Carga Actual: <span class="font-bold text-blue-400">{{ cpu.uso }}%</span></p>
                    <div class="w-full bg-gray-800 rounded-full h-3">
                        <div class="bg-blue-600 h-3 rounded-full transition-all duration-500" style="width: {{ cpu.uso }}%"></div>
                    </div>
                </div>
            </div>

            <div class="bg-gray-900 p-7 rounded-2xl shadow-xl border border-gray-800 flex flex-col justify-between">
                <div>
                    <div class="flex items-center gap-3 mb-5 border-b border-gray-700 pb-3">
                        <span class="text-3xl">🧠</span>
                        <h2 class="text-2xl font-semibold text-white">Memoria RAM</h2>
                    </div>
                    <div class="space-y-2 text-gray-300">
                        <p><span class="text-gray-500">Capacidad Total:</span> <span class="font-medium text-white">{{ ram.total }}</span></p>
                        <p><span class="text-gray-500">Disponible:</span> <span class="font-medium text-gray-400">{{ ram.disponible }}</span></p>
                    </div>
                </div>
                <div class="mt-6 pt-4 border-t border-gray-800">
                    <p class="mb-2 text-sm text-gray-400">Uso de Memoria: <span class="font-bold text-purple-400">{{ ram.porcentaje }}%</span></p>
                    <div class="w-full bg-gray-800 rounded-full h-3">
                        <div class="bg-purple-600 h-3 rounded-full transition-all duration-500" style="width: {{ ram.porcentaje }}%"></div>
                    </div>
                </div>
            </div>

            <div class="bg-gray-900 p-7 rounded-2xl shadow-xl border border-gray-800">
                <div class="flex items-center gap-3 mb-5 border-b border-gray-700 pb-3">
                    <span class="text-3xl">💽</span>
                    <h2 class="text-2xl font-semibold text-white">Almacenamiento</h2>
                </div>
                <div class="space-y-4 max-h-[280px] overflow-y-auto pr-2">
                    {% for disco in discos %}
                    <div class="bg-gray-950 p-3 rounded-xl border border-gray-800">
                        <div class="flex justify-between text-sm mb-1">
                            <span class="font-medium text-white">Unidad {{ disco.dispositivo }} ({{ disco.tipo }})</span>
                            <span class="text-gray-400">{{ disco.usado }} usado de {{ disco.total }}</span>
                        </div>
                        <div class="w-full bg-gray-800 rounded-full h-2.5 mb-1">
                            <div class="bg-emerald-600 h-2.5 rounded-full" style="width: {{ disco.porcentaje }}%"></div>
                        </div>
                        <p class="text-xs text-gray-500 text-right">Espacio libre disponible: {{ disco.libre }}</p>
                    </div>
                    {% endfor %}
                </div>
            </div>

            <div class="bg-gray-900 p-7 rounded-2xl shadow-xl border border-red-950">
                <div class="flex items-center gap-3 mb-5 border-b border-gray-700 pb-3">
                    <span class="text-3xl text-red-500">🛡️</span>
                    <h2 class="text-2xl font-semibold text-white">Auditoría de Seguridad</h2>
                </div>
                <div class="space-y-3">
                    <p><span class="text-gray-500">Antivirus:</span> 
                        <span class="{% if 'Activo' in seg.antivirus %}text-green-400{% else %}text-red-500{% endif %} font-bold">{{ seg.antivirus }}</span>
                    </p>
                    <p><span class="text-gray-500">Firewall del Sistema:</span> 
                        <span class="{% if 'Activado' in seg.firewall %}text-green-400{% else %}text-red-500{% endif %} font-bold">{{ seg.firewall }}</span>
                    </p>
                    <div>
                        <p class="text-gray-500 text-sm mb-1">Sesiones Activas (Raw):</p>
                        <ul class="text-sm list-none bg-gray-950 p-2 rounded-lg border border-gray-800 text-white font-mono">
                            {% for user in seg.usuarios %}
                                <li>• {{ user }}</li>
                            {% endfor %}
                        </ul>
                    </div>
                    <div>
                        <p class="text-gray-500 text-sm mb-1">Sockets de Red Escuchando (Muestra):</p>
                        <ul class="text-xs font-mono bg-gray-950 p-2.5 rounded-lg border border-gray-800 space-y-0.5 max-h-[100px] overflow-y-auto">
                            {% for puerto in seg.puertos %}
                                <li class="text-green-400">> {{ puerto }}</li>
                            {% endfor %}
                        </ul>
                    </div>
                </div>
            </div>

        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    svmem = psutil.virtual_memory()
    contexto = {
        "tiempo": datetime.now().strftime("%H:%M:%S"),
        "sys": {"node": platform.uname().node},
        "cpu": {
            "modelo": obtener_modelo_cpu(),
            "fisicos": psutil.cpu_count(logical=False),
            "hilos": psutil.cpu_count(logical=True),
            "uso": psutil.cpu_percent(interval=0.1)
        },
        "ram": {
            "total": convertir_bytes(svmem.total),
            "disponible": convertir_bytes(svmem.available),
            "porcentaje": svmem.percent
        },
        "discos": obtener_datos_discos(),
        "seg": obtener_datos_seguridad_ps()
    }
    return render_template_string(HTML_TEMPLATE, **contexto)

if __name__ == '__main__':
    print("Iniciando servicio de monitorización unificado...")
    app.run(host='0.0.0.0', port=5000)