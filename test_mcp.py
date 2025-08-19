#!/usr/bin/env python3
"""
Script de prueba para el servidor MCP de AFIP
"""
import asyncio
import json
from mcp_server import AFIPMCPServer

async def test_mcp_server():
    """Prueba las funciones del servidor MCP"""
    server = AFIPMCPServer()
    
    print("🧪 Probando servidor MCP de AFIP...")
    
    # Test 1: Listar herramientas
    print("\n1. Listando herramientas disponibles:")
    tools_request = {"method": "tools/list"}
    tools_response = await server.handle_request(tools_request)
    print(f"   Herramientas encontradas: {len(tools_response['tools'])}")
    for tool in tools_response['tools']:
        print(f"   - {tool['name']}: {tool['description']}")
    
    # Test 2: Verificar estado AFIP
    print("\n2. Verificando estado de AFIP:")
    status_request = {
        "method": "tools/call",
        "params": {
            "name": "check_afip_status",
            "arguments": {}
        }
    }
    status_response = await server.handle_request(status_request)
    if "error" in status_response:
        print(f"   ❌ Error: {status_response['error']}")
    else:
        print(f"   ✅ Estado OK")
    
    # Test 3: Obtener información de debug
    print("\n3. Obteniendo información de configuración:")
    debug_request = {
        "method": "tools/call",
        "params": {
            "name": "get_afip_debug_info",
            "arguments": {}
        }
    }
    debug_response = await server.handle_request(debug_request)
    if "error" in debug_response:
        print(f"   ❌ Error: {debug_response['error']}")
    else:
        print(f"   ✅ Configuración obtenida")
    
    # Test 4: Obtener último comprobante
    print("\n4. Obteniendo último comprobante:")
    last_request = {
        "method": "tools/call",
        "params": {
            "name": "get_last_invoice",
            "arguments": {"invoice_type": 11}
        }
    }
    last_response = await server.handle_request(last_request)
    if "error" in last_response:
        print(f"   ❌ Error: {last_response['error']}")
    else:
        print(f"   ✅ Último comprobante obtenido")
    
    # Test 5: Generar factura de prueba
    print("\n5. Generando factura de prueba:")
    invoice_request = {
        "method": "tools/call",
        "params": {
            "name": "generate_invoice",
            "arguments": {
                "amount": 15000,
                "invoice_type": 11
            }
        }
    }
    invoice_response = await server.handle_request(invoice_request)
    if "error" in invoice_response:
        print(f"   ❌ Error: {invoice_response['error']}")
    else:
        print(f"   ✅ Factura generada exitosamente")
        if "content" in invoice_response:
            print(f"   📄 Resultado: {invoice_response['content'][0]['text'][:100]}...")
    
    print("\n🎉 Pruebas completadas!")

if __name__ == "__main__":
    asyncio.run(test_mcp_server())