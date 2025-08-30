import json
import random
from faker import Faker

# Faker en español (usa es_ES o es_MX)
fake = Faker("es_ES")

# Generar 1000 registros falsos
data = []
for i in range(1000):
    record = {
        "id_cliente": random.randint(1, 500),
        "id_producto": random.randint(1, 200),
        "id_fecha": fake.date(pattern="%Y%m%d"),
        "id_empleado": random.randint(1, 50),
        "numero_factura": fake.unique.random_int(min=100000, max=999999),
        "cantidad_vendida": random.randint(1, 20),
        "precio_venta_unitario": round(random.uniform(10, 500), 2),
        "descuento_aplicado": round(random.uniform(0, 50), 2),
        "impuesto_igv": round(random.uniform(1, 100), 2),
        "total_venta": round(random.uniform(100, 2000), 2),
        "costo_total": round(random.uniform(50, 1500), 2),
        "utilidad_bruta": round(random.uniform(10, 500), 2),
        "metodo_pago": random.choice(["Efectivo", "Tarjeta", "Transferencia"]),
        "canal_venta": random.choice(["Online", "Tienda", "Distribuidor"]),
    }
    data.append(record)

# Guardar en archivo JSON
with open("data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4, ensure_ascii=False)

print("✅ Se generó el archivo data.json con", len(data), "registros")