#!/usr/bin/env python3
"""
Script para obtener tokens WSAA reales usando OpenSSL
y configurarlos en la API
"""
import os
import tempfile
import subprocess
import base64
import datetime as dt
from zeep import Client
import xml.etree.ElementTree as ET
import requests
from dotenv import load_dotenv

load_dotenv()

def create_tra(service="wsfe", ttl=2400):
    """Crea el TRA (Ticket de Requerimiento de Acceso)"""
    now = dt.datetime.now(dt.timezone.utc)
    gen_time = now.strftime('%Y-%m-%dT%H:%M:%S.000Z')
    exp_time = (now + dt.timedelta(seconds=ttl)).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    
    tra = f"""<?xml version="1.0" encoding="UTF-8"?>
<loginTicketRequest version="1.0">
<header>
    <uniqueId>{int(now.timestamp())}</uniqueId>
    <generationTime>{gen_time}</generationTime>
    <expirationTime>{exp_time}</expirationTime>
</header>
<service>{service}</service>
</loginTicketRequest>"""
    return tra

def sign_tra_with_openssl(tra, cert_path, key_path):
    """Firma el TRA usando OpenSSL"""
    try:
        # Crear archivos temporales
        with tempfile.NamedTemporaryFile(mode='w', suffix='.xml', delete=False) as tra_file:
            tra_file.write(tra)
            tra_file_path = tra_file.name
        
        with tempfile.NamedTemporaryFile(suffix='.p7s', delete=False) as cms_file:
            cms_file_path = cms_file.name
        
        # Ejecutar OpenSSL
        cmd = ['openssl', 'smime', '-sign', '-in', tra_file_path, 
               '-signer', cert_path, '-inkey', key_path, 
               '-outform', 'DER', '-nodetach', '-out', cms_file_path]
        
        print(f"Ejecutando OpenSSL...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            raise Exception(f"Error en OpenSSL: {result.stderr}")
        
        # Leer el CMS firmado
        with open(cms_file_path, 'rb') as f:
            cms_binary = f.read()
        
        # Convertir a base64
        cms_b64 = base64.b64encode(cms_binary).decode()
        
        # Limpiar archivos temporales
        os.unlink(tra_file_path)
        os.unlink(cms_file_path)
        
        return cms_b64
        
    except Exception as e:
        print(f"Error en firma: {e}")
        raise

def get_wsaa_tokens(service_name="wsfe"):
    """Obtiene tokens WSAA reales"""
    service = service_name  # Usar el servicio especificado
    cert = os.getenv("CERT_PATH")
    key = os.getenv("KEY_PATH")
    prod = os.getenv("PROD", "0") == "1"
    
    print(f"🚀 Obteniendo tokens WSAA reales...")
    print(f"Service: {service}, Cert: {cert}, Key: {key}, Prod: {prod}")
    
    try:
        # Crear TRA
        tra = create_tra(service)
        print(f"✅ TRA creado: {len(tra)} caracteres")
        
        # Firmar TRA
        cms = sign_tra_with_openssl(tra, cert, key)
        print(f"✅ CMS firmado: {len(cms)} caracteres")
        
        # Conectar a WSAA
        wsaa_url = "https://wsaa.afip.gov.ar/ws/services/LoginCms?WSDL" if prod else "https://wsaahomo.afip.gov.ar/ws/services/LoginCms?WSDL"
        print(f"🔗 Conectando a WSAA: {wsaa_url}")
        
        client = Client(wsaa_url)
        
        # Llamar a loginCms
        print("📞 Llamando a loginCms...")
        response = client.service.loginCms(cms)
        
        # Parsear respuesta
        root = ET.fromstring(response)
        token = root.find('.//token').text
        sign = root.find('.//sign').text
        
        print(f"🎉 ¡Tokens obtenidos exitosamente!")
        print(f"Token: {token[:50]}...")
        print(f"Sign: {sign[:50]}...")
        
        return token, sign
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None, None

def configure_api_tokens(token, sign):
    """Configura los tokens en la API"""
    try:
        response = requests.post("http://localhost:8000/set_tokens", json={
            "token": token,
            "sign": sign
        })
        
        if response.status_code == 200:
            print("✅ Tokens configurados en la API exitosamente!")
            return True
        else:
            print(f"❌ Error configurando tokens: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error conectando a la API: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Obteniendo tokens WSAA reales para AFIP...")
    
    # Intentar con diferentes servicios
    services_to_try = ["wsfe", "wsctg", "wsfex"]
    
    token, sign = None, None
    for service in services_to_try:
        print(f"\n🔄 Intentando con servicio: {service}")
        token, sign = get_wsaa_tokens(service)
        if token and sign:
            print(f"✅ Éxito con servicio: {service}")
            break
        else:
            print(f"❌ Falló con servicio: {service}")
    
    if token and sign:
        print("\n📤 Configurando tokens en la API...")
        if configure_api_tokens(token, sign):
            print("\n🎉 ¡Listo! Ahora podés generar facturas reales:")
            print("curl -X POST 'http://localhost:8000/facturar?monto=15000'")
        else:
            print(f"\n📋 Tokens obtenidos (configurá manualmente):")
            print(f"Token: {token}")
            print(f"Sign: {sign}")
    else:
        print("❌ No se pudieron obtener tokens WSAA con ningún servicio")
        print("💡 Esperá unas horas hasta que expiren los tokens actuales")