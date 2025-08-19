#!/bin/bash
# Script para firmar TRA con OpenSSL para AFIP WSAA

TRA_FILE=$1
CERT_FILE=$2
KEY_FILE=$3
OUTPUT_FILE=$4

if [ $# -ne 4 ]; then
    echo "Uso: $0 <tra_file> <cert_file> <key_file> <output_file>"
    exit 1
fi

# Verificar que los archivos existen
if [ ! -f "$TRA_FILE" ]; then
    echo "Error: No se encuentra el archivo TRA: $TRA_FILE"
    exit 1
fi

if [ ! -f "$CERT_FILE" ]; then
    echo "Error: No se encuentra el certificado: $CERT_FILE"
    exit 1
fi

if [ ! -f "$KEY_FILE" ]; then
    echo "Error: No se encuentra la clave privada: $KEY_FILE"
    exit 1
fi

# Firmar el TRA con PKCS#7
openssl smime -sign \
    -in "$TRA_FILE" \
    -signer "$CERT_FILE" \
    -inkey "$KEY_FILE" \
    -outform DER \
    -nodetach \
    -out "$OUTPUT_FILE"

if [ $? -eq 0 ]; then
    echo "TRA firmado exitosamente: $OUTPUT_FILE"
else
    echo "Error al firmar el TRA"
    exit 1
fi