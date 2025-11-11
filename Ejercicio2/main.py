from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import boto3
import os
import io
import csv
from botocore.exceptions import ClientError

app = FastAPI()

# Nombre del bucket (puedes reemplazarlo o usar variable de entorno)
BUCKET_NAME = "bucketfinal-eg"
FILE_KEY = "personas.csv"  # siempre trabajamos con este archivo

# Cliente S3
s3 = boto3.client('s3')

# Modelo de validación
class Persona(BaseModel):
    nombre: str
    edad: int
    altura: float

# Función para leer CSV desde S3
def leer_csv():
    try:
        resp = s3.get_object(Bucket=BUCKET_NAME, Key=FILE_KEY)
        contenido = resp["Body"].read().decode("utf-8")
        return contenido
    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchKey":
            return None
        raise

# Función para escribir CSV en S3
def escribir_csv(contenido):
    s3.put_object(Bucket=BUCKET_NAME, Key=FILE_KEY, Body=contenido.encode("utf-8"))

# Endpoint POST
@app.post("/insert")
async def insert(persona: Persona):
    """
    Recibe nombre, edad y altura.
    Agrega la persona al CSV en S3 (creándolo si no existe).
    """
    try:
        csv_existente = leer_csv()
        buffer = io.StringIO()
        writer = csv.writer(buffer)

        if not csv_existente:
            # No existe archivo, creamos con cabecera
            writer.writerow(["nombre", "edad", "altura"])
        else:
            # Si existe, copiamos contenido actual
            buffer.write(csv_existente)
            if not csv_existente.endswith("\n"):
                buffer.write("\n")

        # Agregamos nueva fila
        writer.writerow([persona.nombre, persona.edad, persona.altura])

        # Subimos el archivo actualizado
        escribir_csv(buffer.getvalue())

        return {"mensaje": "Datos guardados correctamente en el CSV en S3"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Endpoint GET
@app.get("/count")
async def count_rows():
    """
    Devuelve el número de filas en el CSV (sin contar la cabecera).
    """
    try:
        contenido = leer_csv()
        if not contenido:
            return {"filas": 0}

        lineas = [l for l in contenido.splitlines() if l.strip()]
        if len(lineas) <= 1:
            return {"filas": 0}

        return {"filas": len(lineas) - 1}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Endpoint raíz opcional (para probar conexión)
@app.get("/")
async def root():
    return {"mensaje": "API funcionando correctamente :)"}
