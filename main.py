from fastapi import FastAPI, UploadFile, Body
from fastapi.responses import HTMLResponse
from sqlalchemy import create_engine, text
import pandas as pd
import io

# ==============================
# Crear instancia FastAPI
app = FastAPI(title="API ETL - Alpaca DW")

# Conexión a MySQL
DATABASE_URL = "mysql+pymysql://root@localhost:3306/tienda_alpaca_dw"
engine = create_engine(DATABASE_URL)

# ==============================
# FORMULARIO HTML
@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <html>
        <body>
            <h2>Subir archivo CSV</h2>
            <form action="/upload_csv" enctype="multipart/form-data" method="post">
                <input name="file" type="file">
                <input type="submit" value="Subir">
            </form>
        </body>
    </html>
    """

# ==============================
# INGESTA BATCH (CSV)
@app.post("/upload_csv")
async def upload_csv(file: UploadFile):
    contents = await file.read()
    try:
        df = pd.read_csv(io.BytesIO(contents), encoding="utf-8")
    except UnicodeDecodeError:
        df = pd.read_csv(io.BytesIO(contents), encoding="latin1")

    # Insertar en la DB fila por fila
    with engine.begin() as conn:
        for _, row in df.iterrows():
            conn.execute(text("""
                INSERT INTO fact_ventas (
                    id_cliente, id_producto, id_fecha, id_empleado,
                    numero_factura, cantidad_vendida, precio_venta_unitario,
                    descuento_aplicado, impuesto_igv, total_venta,
                    costo_total, utilidad_bruta, metodo_pago, canal_venta
                ) VALUES (
                    :id_cliente, :id_producto, :id_fecha, :id_empleado,
                    :numero_factura, :cantidad_vendida, :precio_venta_unitario,
                    :descuento_aplicado, :impuesto_igv, :total_venta,
                    :costo_total, :utilidad_bruta, :metodo_pago, :canal_venta
                )
            """), row.to_dict())

    return {"status": "success", "rows_inserted": len(df)}

# ==============================
# INGESTA MASIVA (JSON vía API REST POST)
@app.post("/upload_json")
async def upload_json(data: list[dict] = Body(...)):
    """
    Inserta múltiples registros en la tabla fact_ventas desde un JSON.
    data: [{"id_cliente":1, "id_producto":2, "id_fecha":"2024-01-01", ...}, {...}]
    """
    df = pd.DataFrame(data)

    if df.empty:
        return {"status": "error", "message": "El JSON está vacío o no tiene registros"}

    # Inserción optimizada en bloques de 1000 registros
    df.to_sql("fact_ventas", con=engine, if_exists="append", index=False, chunksize=1000, method="multi")

    return {"status": "success", "rows_inserted": len(df)}

# ==============================
# CONSULTA REGISTROS (GET)
@app.get("/ventas")
async def get_ventas(limit: int = 100):
    """
    Obtiene los últimos registros insertados en fact_ventas.
    Parámetro: ?limit=50
    """
    query = f"SELECT * FROM fact_ventas ORDER BY id_fact DESC LIMIT {limit}"
    df = pd.read_sql(query, con=engine)
    return df.to_dict(orient="records")