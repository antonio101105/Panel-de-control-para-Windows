# 📊 CoreSystem Dashboard

Un panel de control web ligero, minimalista y de alto rendimiento diseñado en Python con **Flask** y **psutil** para la monitorización en tiempo real de la infraestructura local. 

Este proyecto resuelve los conflictos clásicos de hilos de WMI en entornos Flask bajo Windows mediante el aislamiento de consultas de seguridad críticas directamente en subprocesos nativos de **PowerShell**.

## ✨ Características Principales

- **⚙️ Monitorización de CPU:** Nombre comercial exacto extraído por hardware, recuento preciso de núcleos físicos frente a hilos lógicos y porcentaje de carga actual con barras de progreso dinámicas.
- **🧠 Gestión de Memoria RAM:** Capacidad total instalada, memoria disponible y porcentaje de uso en tiempo real.
- **💽 Estado del Almacenamiento:** Mapeo automático de unidades locales mapeadas, detección de sistemas de archivos (NTFS, FAT32, etc.), espacio usado/libre y cálculo de porcentajes por volumen.
- **🛡️ Auditoría de Seguridad Robusta (Windows):**
  - Estado real de **Windows Defender** u otros antivirus mediante máscaras de bits matemáticas exactas (`0xF000`).
  - Estado del **Firewall de Windows** independiente del idioma del sistema operativo.
  - Registro de **Sesiones de Usuario** activas.
  - Escaneo de **Sockets de Red** locales en estado de escucha (`LISTEN`) con sus respectivos PIDs.
- **🔄 Auto-Refresh:** Actualización automática integrada en la interfaz cada 5 segundos mediante Tailwind CSS en modo estricto oscuro.

## 🛠️ Tecnologías Utilizadas

- **Backend:** Python 3.x, Flask, Psutil
- **Frontend:** HTML5, Tailwind CSS
- **Integración del Sistema:** Windows PowerShell (vía `subprocess`), CIM/WMI

## 📸 Vista Previa (Screenshots)

Aquí puedes ver el aspecto visual del dashboard web en su interfaz con modo oscuro estricto:

<img width="1325" height="836" alt="image" src="https://github.com/user-attachments/assets/025af4e8-83bc-4293-938d-78e5ea09a84b" />

<img width="1100" height="254" alt="image" src="https://github.com/user-attachments/assets/827b1682-14a3-4349-bec6-7d7ac3f75b5b" />

