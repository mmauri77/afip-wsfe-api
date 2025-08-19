#!/usr/bin/env python3
"""
MCP Server para AFIP WSFEv1 API
Expone las funciones de facturación electrónica como herramientas MCP para LLMs
"""
import asyncio
import json
from typing import Any, Dict, List, Optional
import requests
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    CallToolRequest,
    CallToolResult,
    ListToolsRequest,
    ListToolsResult,
    Tool,
    TextContent,
)

# Configuración del servidor AFIP API
AFIP_API_BASE = "http://localhost:8000"

# Crear servidor MCP
server = Server("afip-wsfe")

@server.list_tools()
async def list_tools() -> ListToolsResult:
    """Lista todas las herramientas disponibles para el LLM"""
    return ListToolsResult(
        tools=[
            Tool(
                name="generate_invoice",
                description="Genera una factura electrónica en AFIP con CAE válido",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "amount": {"type": "number", "description": "Monto de la factura en pesos argentinos"},
                        "invoice_type": {"type": "integer", "description": "Tipo: 1=Factura A, 6=Factura B, 11=Factura C", "default": 11},
                        "concept": {"type": "integer", "description": "1=Productos, 2=Servicios, 3=Mixto", "default": 1},
                        "document_type": {"type": "integer", "description": "80=CUIT, 96=DNI, 99=Consumidor Final", "default": 99},
                        "document_number": {"type": "integer", "description": "Número de documento (0 para consumidor final)", "default": 0},
                        "iva_condition": {"type": "integer", "description": "1=Responsable Inscripto, 5=Consumidor Final, 6=Monotributo", "default": 5}
                    },
                    "required": ["amount"]
                }
            ),
            Tool(
                name="get_last_invoice",
                description="Obtiene el número del último comprobante autorizado",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "invoice_type": {"type": "integer", "description": "Tipo: 1=Factura A, 6=Factura B, 11=Factura C", "default": 11}
                    }
                }
            ),
            Tool(
                name="generate_invoice_pdf",
                description="Genera una factura electrónica y retorna el PDF",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "amount": {"type": "number", "description": "Monto de la factura en pesos argentinos"},
                        "invoice_type": {"type": "integer", "description": "Tipo: 1=Factura A, 6=Factura B, 11=Factura C", "default": 11}
                    },
                    "required": ["amount"]
                }
            ),
            Tool(
                name="check_afip_status",
                description="Verifica el estado de conexión y configuración con AFIP",
                inputSchema={"type": "object", "properties": {}}
            ),
            Tool(
                name="get_afip_debug_info",
                description="Obtiene información detallada de configuración y tokens AFIP",
                inputSchema={"type": "object", "properties": {}}
            )
        ]
    )

@server.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]) -> CallToolResult:
    """Ejecuta las herramientas solicitadas por el LLM"""
    try:
        if name == "generate_invoice":
            return await generate_invoice_tool(arguments)
        elif name == "get_last_invoice":
            return await get_last_invoice_tool(arguments)
        elif name == "generate_invoice_pdf":
            return await generate_invoice_pdf_tool(arguments)
        elif name == "check_afip_status":
            return await check_afip_status_tool()
        elif name == "get_afip_debug_info":
            return await get_afip_debug_info_tool()
        else:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Herramienta desconocida: {name}")]
            )
    except Exception as e:
        return CallToolResult(
            content=[TextContent(type="text", text=f"Error ejecutando {name}: {str(e)}")]
        )

async def generate_invoice_tool(args: Dict[str, Any]) -> CallToolResult:
        """Genera una factura electrónica"""
        try:
            params = {
                "monto": args["amount"],
                "cbte_tipo": args.get("invoice_type", 11),
                "concepto": args.get("concept", 1),
                "doc_tipo": args.get("document_type", 99),
                "doc_nro": args.get("document_number", 0),
                "iva_cond": args.get("iva_condition", 5)
            }
            
            response = requests.post(f"{AFIP_API_BASE}/facturar", params=params)
            response.raise_for_status()
            data = response.json()
            
            invoice_type_names = {1: "Factura A", 6: "Factura B", 11: "Factura C"}
            type_name = invoice_type_names.get(data.get("cbte_tipo", 11), "Factura")
            
            if data.get("modo") == "testing":
                result_text = f"""✅ Factura generada en MODO TESTING:
📄 {type_name} #{data['numero']}
💰 Monto: ${args['amount']:,.2f}
🏪 Punto de Venta: {data['pto_vta']}
📋 CAE: {data['cae']} (SIMULADO)
📅 Vencimiento: {data['vencimiento']}
⚠️  Estado: TESTING - No válida para uso real"""
            else:
                result_text = f"""✅ Factura electrónica generada exitosamente:
📄 {type_name} #{data['numero']}
💰 Monto: ${args['amount']:,.2f}
🏪 Punto de Venta: {data['pto_vta']}
📋 CAE: {data['cae']}
📅 Vencimiento CAE: {data['vencimiento']}
✅ Estado: {data['resultado']} - APROBADA por AFIP"""
            
            return CallToolResult(
                content=[TextContent(type="text", text=result_text)]
            )
            
        except requests.RequestException as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Error conectando con AFIP API: {str(e)}")]
            )

async def get_last_invoice_tool(args: Dict[str, Any]) -> CallToolResult:
        """Obtiene el último comprobante autorizado"""
        try:
            params = {"cbte_tipo": args.get("invoice_type", 11)}
            response = requests.get(f"{AFIP_API_BASE}/ultimo", params=params)
            response.raise_for_status()
            
            data = response.json()
            invoice_type_names = {1: "Factura A", 6: "Factura B", 11: "Factura C"}
            type_name = invoice_type_names.get(data["cbte_tipo"], "Comprobante")
            
            result_text = f"""📋 Último comprobante autorizado:
📄 Tipo: {type_name} (código {data['cbte_tipo']})
🔢 Último número: {data['ultimo']}
➡️  Próximo número disponible: {data['ultimo'] + 1}"""
            
            return CallToolResult(
                content=[TextContent(type="text", text=result_text)]
            )
            
        except requests.RequestException as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Error obteniendo último comprobante: {str(e)}")]
            )

async def generate_invoice_pdf_tool(args: Dict[str, Any]) -> CallToolResult:
        """Genera factura y retorna PDF"""
        try:
            params = {
                "monto": args["amount"],
                "cbte_tipo": args.get("invoice_type", 11)
            }
            
            response = requests.post(f"{AFIP_API_BASE}/facturar/pdf", params=params)
            response.raise_for_status()
            
            invoice_type_names = {1: "Factura A", 6: "Factura B", 11: "Factura C"}
            type_name = invoice_type_names.get(args.get("invoice_type", 11), "Factura")
            
            result_text = f"""✅ {type_name} generada y PDF creado exitosamente:
💰 Monto: ${args['amount']:,.2f}
📄 PDF generado con formato oficial
📋 Incluye CAE y código QR
💾 Tamaño: {len(response.content)} bytes"""
            
            return CallToolResult(
                content=[TextContent(type="text", text=result_text)]
            )
            
        except requests.RequestException as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Error generando PDF: {str(e)}")]
            )

async def check_afip_status_tool() -> CallToolResult:
        """Verifica estado de AFIP"""
        try:
            response = requests.get(f"{AFIP_API_BASE}/health")
            response.raise_for_status()
            
            data = response.json()
            
            status_text = f"""🔍 Estado del sistema AFIP:
✅ API: Funcionando correctamente
🌐 Ambiente: {'Producción' if data.get('prod') else 'Homologación'}
🔗 Conexión: Activa"""
            
            return CallToolResult(
                content=[TextContent(type="text", text=status_text)]
            )
            
        except requests.RequestException as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Error verificando estado AFIP: {str(e)}")]
            )

async def get_afip_debug_info_tool() -> CallToolResult:
        """Obtiene información de debug"""
        try:
            response = requests.get(f"{AFIP_API_BASE}/debug")
            response.raise_for_status()
            
            data = response.json()
            
            debug_text = f"""🔧 Información de configuración AFIP:
👤 CUIT: {data.get('cuit')}
🔐 Autenticación real: {'Sí' if data.get('use_real_auth') == '1' else 'No'}
📜 Certificado: {'✅ Existe' if data.get('cert_exists') else '❌ No encontrado'}
🔑 Clave privada: {'✅ Existe' if data.get('key_exists') else '❌ No encontrada'}
🎫 Tipo de token: {data.get('token_type', 'desconocido')}
🌐 Ambiente: {'Producción' if data.get('production') else 'Homologación'}"""
            
            return CallToolResult(
                content=[TextContent(type="text", text=debug_text)]
            )
            
        except requests.RequestException as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Error obteniendo debug info: {str(e)}")]
            )

async def main():
    """Función principal del servidor MCP"""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="afip-wsfe",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=None,
                    experimental_capabilities=None,
                ),
            ),
        )

if __name__ == "__main__":
    asyncio.run(main())