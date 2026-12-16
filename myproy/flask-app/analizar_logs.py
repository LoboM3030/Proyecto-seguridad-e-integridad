import re
import csv

with open('app.log', 'r') as log_file:
    logs = log_file.readlines()

pattern = r"Consulta: (\w+) (http[^\s]+) \| Tiempo de respuesta: ([\d\.]+) segundos"

log_data = []
for line in logs:
    match = re.search(pattern, line)
    if match:
        method, url, response_time = match.groups()
        log_data.append([method, url, float(response_time)])

with open('reporte_tiempos_respuesta.csv', 'w', newline='', encoding='utf-8') as csv_file:
    writer = csv.writer(csv_file)
    writer.writerow(["Método", "URL", "Tiempo de Respuesta (segundos)"])
    writer.writerows(log_data)

print("Reporte generado: reporte_tiempos_respuesta.csv")
