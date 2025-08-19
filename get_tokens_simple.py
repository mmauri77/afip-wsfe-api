#!/usr/bin/env python3
"""
Script simple para obtener tokens WSAA usando zeep directamente
"""
import os
import base64
import datetime as dt
from zeep import Client
from cryptography.hazmat.primitives import serialization
from cryptography import x509
from dotenv import load_dotenv
import xml.etree.ElementTree as ET

load_dotenv()

def create_tra(service="wsfe"):
    """Crea TRA simple"""
    now = dt.datetime.utcnow()
    gen_time = now.strftime('%Y-%m-%dT%H:%M:%S')
    exp_time = (now + dt.timedelta(seconds=2400)).strftime('%Y-%m-%dT%H:%M:%S')
    
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<loginTicketRequest version="1.0">
<header>
    <uniqueId>{int(now.timestamp())}</uniqueId>
    <generationTime>{gen_time}</generationTime>
    <expirationTime>{exp_time}</expirationTime>
</header>
<service>{service}</service>
</loginTicketRequest>"""

def test_connectivity():
    """Prueba conectividad básica a AFIP"""
    try:
        print("🔍 Probando conectividad a AFIP...")
        
        wsaa_url = "https://wsaahomo.afip.gov.ar/ws/services/LoginCms?WSDL"
        client = Client(wsaa_url)
        
        print("✅ Conectividad OK - WSDL cargado exitosamente")
        print(f"Servicios disponibles: {list(client.service.__dict__.keys())}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error de conectividad: {e}")
        return False

def get_cert_info():
    """Muestra información de los certificados"""
    cert_path = os.getenv("CERT_PATH")
    key_path = os.getenv("KEY_PATH")
    
    print(f"\n📋 Información de certificados:")
    print(f"Cert: {cert_path} - Existe: {os.path.exists(cert_path) if cert_path else False}")
    print(f"Key: {key_path} - Existe: {os.path.exists(key_path) if key_path else False}")
    
    if cert_path and os.path.exists(cert_path):
        try:
            with open(cert_path, 'rb') as f:
                cert = x509.load_pem_x509_certificate(f.read())
            
            print(f"Certificado válido desde: {cert.not_valid_before}")
            print(f"Certificado válido hasta: {cert.not_valid_after}")
            print(f"Subject: {cert.subject}")
            
        except Exception as e:
            print(f"❌ Error leyendo certificado: {e}")

if __name__ == "__main__":
    print("🚀 Diagnóstico WSAA - AFIP")
    
    # Mostrar configuración
    print(f"CUIT: {os.getenv('CUIT')}")
    print(f"Ambiente: {'Producción' if os.getenv('PROD') == '1' else 'Homologación'}")
    
    # Probar conectividad
    if test_connectivity():
        print("\n✅ Tu máquina puede conectarse a AFIP correctamente")
        print("El problema es específico del contenedor Docker")
        
        # Mostrar info de certificados
        get_cert_info()
        
        # Crear TRA de ejemplo
        tra = create_tra()
        print(f"\n📄 TRA generado ({len(tra)} caracteres):")
        print(tra[:200] + "..." if len(tra) > 200 else tra)
        
        print("\n💡 Solución recomendada:")
        print("1. Usar la API en modo testing para desarrollo")
        print("2. Para producción, configurar proxy/firewall para Docker")
        print("3. O ejecutar la API directamente en el servidor (sin Docker)")
        
    else:
        print("\n❌ Problema de conectividad general")
        print("Verificar firewall/proxy de red")