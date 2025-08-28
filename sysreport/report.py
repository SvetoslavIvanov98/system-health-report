#!/usr/bin/env python3
import os
import platform
import psutil
import datetime
import socket
import tempfile

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet

import matplotlib.pyplot as plt

# =============================
# System Health PDF Generator
# =============================

def get_system_info():
    return {
        "OS": platform.system(),
        "OS Version": platform.version(),
        "Kernel": platform.release(),
        "Hostname": socket.gethostname(),
        "CPU": platform.processor(),
        "Cores (logical)": psutil.cpu_count(logical=True),
        "Cores (physical)": psutil.cpu_count(logical=False),
        "CPU Usage (%)": psutil.cpu_percent(interval=1),
        "Memory (total)": f"{psutil.virtual_memory().total / (1024**3):.2f} GB",
        "Memory (used)": f"{psutil.virtual_memory().used / (1024**3):.2f} GB",
        "Memory (available)": f"{psutil.virtual_memory().available / (1024**3):.2f} GB",
        "Disk (total)": f"{psutil.disk_usage('/').total / (1024**3):.2f} GB",
        "Disk (used)": f"{psutil.disk_usage('/').used / (1024**3):.2f} GB",
        "Disk (free)": f"{psutil.disk_usage('/').free / (1024**3):.2f} GB",
        "Disk Usage (%)": psutil.disk_usage('/').percent,
        "Network Interfaces": ", ".join(psutil.net_if_addrs().keys())
    }

def get_top_processes(n=5):
    processes = []
    for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
        try:
            processes.append(p.info)
        except psutil.NoSuchProcess:
            continue
    return sorted(processes, key=lambda x: x['cpu_percent'], reverse=True)[:n]

def create_charts():
    tmpdir = tempfile.gettempdir()
    charts = {}

    # CPU usage per core
    cpu_percents = psutil.cpu_percent(interval=1, percpu=True)
    plt.figure(figsize=(5, 3))
    plt.bar(range(len(cpu_percents)), cpu_percents, color='#3498db')
    plt.title("CPU Usage per Core (%)")
    plt.xlabel("Core")
    plt.ylabel("Usage %")
    cpu_chart = os.path.join(tmpdir, "cpu_usage.png")
    plt.savefig(cpu_chart, bbox_inches="tight")
    plt.close()
    charts["cpu"] = cpu_chart

    # Memory usage pie chart
    mem = psutil.virtual_memory()
    labels = ['Used', 'Available']
    sizes = [mem.used, mem.available]
    plt.figure(figsize=(4, 4))
    plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90,
            colors=['#e74c3c', '#2ecc71'])
    plt.title("Memory Usage")
    mem_chart = os.path.join(tmpdir, "memory_usage.png")
    plt.savefig(mem_chart, bbox_inches="tight")
    plt.close()
    charts["memory"] = mem_chart

    # Disk usage pie chart
    disk = psutil.disk_usage('/')
    labels = ['Used', 'Free']
    sizes = [disk.used, disk.free]
    plt.figure(figsize=(4, 4))
    plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90,
            colors=['#f39c12', '#27ae60'])
    plt.title("Disk Usage")
    disk_chart = os.path.join(tmpdir, "disk_usage.png")
    plt.savefig(disk_chart, bbox_inches="tight")
    plt.close()
    charts["disk"] = disk_chart

    return charts

def generate_pdf_report(system_info, processes, charts, filename):
    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    elements.append(Paragraph("🖥️ System Health Report", styles['Title']))
    elements.append(Paragraph(f"Generated on {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
    elements.append(Spacer(1, 12))

    # System Info Table
    elements.append(Paragraph("⚙️ System Information", styles['Heading2']))
    sys_data = [[k, str(v)] for k, v in system_info.items()]
    sys_table = Table(sys_data, colWidths=[150, 300])
    sys_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
    ]))
    elements.append(sys_table)
    elements.append(Spacer(1, 12))

    # Top Processes
    elements.append(Paragraph("🔝 Top Processes (by CPU)", styles['Heading2']))
    proc_data = [["PID", "Name", "CPU %", "Memory %"]] + [
        [p['pid'], p['name'], p['cpu_percent'], f"{p['memory_percent']:.2f}"] for p in processes
    ]
    proc_table = Table(proc_data, colWidths=[80, 200, 100, 100])
    proc_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
    ]))
    elements.append(proc_table)
    elements.append(Spacer(1, 12))

    # Charts
    elements.append(Paragraph("📊 Resource Usage Charts", styles['Heading2']))
    elements.append(Spacer(1, 6))
    elements.append(Image(charts["cpu"], width=400, height=240))
    elements.append(Spacer(1, 12))
    elements.append(Image(charts["memory"], width=300, height=300))
    elements.append(Spacer(1, 12))
    elements.append(Image(charts["disk"], width=300, height=300))

    # Build PDF
    doc.build(elements)

def main():
    system_info = get_system_info()
    processes = get_top_processes()
    charts = create_charts()

    report_file = os.path.expanduser(
        f"~/system_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    )
    generate_pdf_report(system_info, processes, charts, report_file)

    print(f"✅ PDF report saved to: {report_file}")

