# AFIP WSFEv1 MCP Server

Servidor MCP (Model Context Protocol) que expone las funciones de facturación electrónica AFIP como herramientas para LLMs.

## 🚀 Configuración

### 1. Instalar dependencias
```bash
pip install -r mcp_requirements.txt
```

### 2. Asegurar que la API AFIP esté corriendo
```bash
# En una terminal
export PYTHONPATH=./src
python -m uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Probar el servidor MCP
```bash
python test_mcp.py
```

## 🔧 Integración con LLMs

### Claude Desktop
Agregar a `~/.config/claude-desktop/config.json`:
```json
{
  "mcpServers": {
    "afip-wsfe": {
      "command": "python",
      "args": ["/ruta/completa/a/mcp_server.py"],
      "cwd": "/ruta/completa/a/afip-wsfe-api",
      "env": {
        "AFIP_API_BASE": "http://localhost:8000"
      }
    }
  }
}
```

### OpenAI Function Calling
Usar las definiciones de herramientas del servidor para configurar function calling.

## 🛠️ Herramientas Disponibles

### `generate_invoice`
Genera una factura electrónica con CAE válido de AFIP.

**Parámetros:**
- `amount` (requerido): Monto en pesos argentinos
- `invoice_type`: 1=Factura A, 6=Factura B, 11=Factura C (default)
- `concept`: 1=Productos, 2=Servicios, 3=Mixto
- `document_type`: 80=CUIT, 96=DNI, 99=Consumidor Final
- `document_number`: Número de documento (0 para consumidor final)
- `iva_condition`: 1=Responsable Inscripto, 5=Consumidor Final, 6=Monotributo

### `get_last_invoice`
Obtiene el número del último comprobante autorizado.

**Parámetros:**
- `invoice_type`: Tipo de comprobante a consultar

### `generate_invoice_pdf`
Genera una factura y retorna el PDF.

**Parámetros:**
- `amount` (requerido): Monto de la factura
- `invoice_type`: Tipo de comprobante

### `check_afip_status`
Verifica el estado de conexión con AFIP.

### `get_afip_debug_info`
Obtiene información detallada de configuración y tokens.

## 💬 Ejemplos de Uso con LLM

```
Usuario: "Genera una factura de $25,000 para consumidor final"
LLM: Usa generate_invoice con amount=25000, invoice_type=11

Usuario: "¿Cuál fue mi última factura emitida?"
LLM: Usa get_last_invoice para obtener el último número

Usuario: "Verifica si AFIP está funcionando"
LLM: Usa check_afip_status para verificar el estado

Usuario: "Crea un PDF de una factura de $15,000"
LLM: Usa generate_invoice_pdf con amount=15000
```

## 🔒 Seguridad

- El servidor MCP solo expone funciones seguras
- No permite acceso directo a certificados o tokens
- Todas las operaciones pasan por la API REST existente
- Logs de auditoría en la API principal

## 🐛 Troubleshooting

### Error de conexión
- Verificar que la API AFIP esté corriendo en puerto 8000
- Comprobar la configuración de `AFIP_API_BASE`

### Herramientas no disponibles
- Verificar que el servidor MCP esté configurado correctamente
- Revisar los logs del LLM para errores de conexión

### Facturas en modo testing
- Configurar tokens WSAA reales con `python get_real_tokens.py`
- Verificar certificados en `./certs/`