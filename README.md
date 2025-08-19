# AFIP WSFEv1 API (Open Source)

🇦🇷 **API REST en Python para Facturación Electrónica AFIP**

API completa para generar facturas electrónicas reales usando el Web Service de Facturación Electrónica v1 (WSFEv1) de AFIP con autenticación WSAA.

## ✨ Características

- ✅ **Facturación electrónica real** con CAE válidos de AFIP
- ✅ **Autenticación WSAA** con certificados digitales
- ✅ **Firma PKCS#7** usando OpenSSL
- ✅ **Soporte completo** para homologación y producción
- ✅ **Generación de PDFs** de comprobantes
- ✅ **API REST** con FastAPI
- ✅ **Docker Compose** para despliegue fácil
- ✅ **Modo testing** para desarrollo
- ✅ **Múltiples tipos** de comprobante (Facturas A, B, C)

## 🚀 Inicio Rápido

### Requisitos
- Python 3.11+
- Certificado y clave privada de AFIP
- Punto de Venta habilitado para Web Services
- OpenSSL (para firma PKCS#7)

### Instalación

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/mmauri77/afip-wsfe-api.git
   cd afip-wsfe-api
   ```

2. **Configurar entorno:**
   ```bash
   cp .env.example .env
   # Editar .env con tus datos
   ```

3. **Agregar certificados:**
   ```bash
   # Copiar tus certificados a ./certs/
   cp tu_certificado.crt ./certs/
   cp tu_clave_privada.key ./certs/
   ```

4. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

### Ejecución

#### Con Docker (Recomendado)
```bash
docker-compose up --build
```

#### Local (Python 3.11)
```bash
export PYTHONPATH=./src
python -m uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload
```

## 📖 Uso

### Obtener Tokens WSAA
```bash
# Obtener tokens reales de AFIP
python get_real_tokens.py
```

### Generar Facturas
```bash
# Factura C (Consumidor Final)
curl -X POST "http://localhost:8000/facturar?monto=15000"

# Factura B (Monotributista)
curl -X POST "http://localhost:8000/facturar?monto=15000&cbte_tipo=6"

# Factura A (Responsable Inscripto)
curl -X POST "http://localhost:8000/facturar?monto=15000&cbte_tipo=1"
```

### Generar PDF
```bash
curl -X POST "http://localhost:8000/facturar/pdf?monto=15000" --output factura.pdf
```

### Endpoints Disponibles

- `GET /health` - Estado de la API
- `GET /debug` - Información de configuración
- `POST /facturar` - Generar factura (JSON)
- `POST /facturar/pdf` - Generar factura (PDF)
- `GET /ultimo` - Último comprobante autorizado
- `POST /set_tokens` - Configurar tokens manualmente

## ⚙️ Configuración

### Variables de Entorno (.env)

```bash
# CUIT del contribuyente
CUIT=20123456789

# Punto de venta
PTOVTA=1

# Ambiente (0=Homologación, 1=Producción)
PROD=0

# Rutas de certificados
CERT_PATH=./certs/certificado.crt
KEY_PATH=./certs/clave_privada.key

# Autenticación (0=Testing, 1=Real)
USE_REAL_AUTH=1
```

### Certificados

#### Homologación
1. Ir a https://www.afip.gob.ar/ws/WSASS/
2. Generar certificado de prueba
3. Descargar y colocar en `./certs/`

#### Producción
1. Obtener certificado digital de AFIP
2. Exportar en formato PEM
3. Colocar en `./certs/`

## 🏗️ Arquitectura

```
afip-wsfe-api/
├── src/
│   ├── api.py              # API REST principal
│   ├── auth_wsaa.py        # Autenticación WSAA
│   ├── wsfe_client.py      # Cliente WSFE
│   └── pdf_generator.py    # Generador de PDFs
├── certs/                  # Certificados AFIP
├── docker-compose.yml      # Configuración Docker
├── get_real_tokens.py      # Script para obtener tokens
└── requirements.txt        # Dependencias Python
```

## 🔧 Desarrollo

### Modo Testing
Para desarrollo sin certificados reales:
```bash
# En .env
USE_REAL_AUTH=0
```

### Logs y Debug
```bash
# Ver logs detallados
docker-compose logs -f

# Debug de configuración
curl http://localhost:8000/debug
```

## 📋 Tipos de Comprobante Soportados

| Código | Tipo | Descripción |
|--------|------|-------------|
| 1 | Factura A | Responsables Inscriptos |
| 6 | Factura B | Monotributistas |
| 11 | Factura C | Consumidor Final |
| 3 | Nota Crédito A | Anulación Factura A |
| 8 | Nota Crédito B | Anulación Factura B |
| 13 | Nota Crédito C | Anulación Factura C |

## 🚨 Seguridad

- ⚠️ **Nunca subir certificados** a repositorios públicos
- ⚠️ **Usar HTTPS** en producción
- ⚠️ **Validar tokens** regularmente
- ⚠️ **Logs seguros** sin datos sensibles

## 🤝 Contribuir

1. Fork del proyecto
2. Crear rama feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -am 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crear Pull Request

## 📄 Licencia

MIT License - ver [LICENSE](LICENSE) para detalles.

## 🆘 Soporte

- **Issues**: https://github.com/mmauri77/afip-wsfe-api/issues
- **Documentación AFIP**: https://www.afip.gob.ar/ws/
- **Web Services**: https://serviciosweb.afip.gob.ar/

## ✅ Estado del Proyecto

- ✅ Autenticación WSAA funcionando
- ✅ Facturación electrónica real
- ✅ Generación de PDFs
- ✅ Docker Compose
- ✅ Modo testing
- 🔄 Mejoras de UI en progreso
- 🔄 Soporte multi-CUIT en desarrollo

---

**Desarrollado con ❤️ para la comunidad Argentina** 🇦🇷