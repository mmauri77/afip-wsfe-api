# src/api.py
import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from dotenv import load_dotenv
from auth_wsaa import get_auth_from_env
from wsfe_client import fe_client, fe_ultimo_autorizado, fe_solicitar_cae
from pdf_generator import generate_ticket_pdf

load_dotenv()

app = FastAPI(title="ARCA/AFIP WSFEv1 API (open)")

CUIT = int(os.getenv("CUIT"))
PV = int(os.getenv("PTOVTA", "1"))
PROD = os.getenv("PROD", "0") == "1"


@app.get("/health")
def health():
    return {"ok": True, "prod": PROD}


@app.get("/debug")
def debug():
    auth_env = get_auth_from_env()
    return {
        "cuit": CUIT,
        "use_real_auth": os.getenv("USE_REAL_AUTH"),
        "cert_exists": os.path.exists(os.getenv("CERT_PATH", "")),
        "key_exists": os.path.exists(os.getenv("KEY_PATH", "")),
        "token_type": "real" if auth_env["Token"] != "dummy_token_for_testing" else "dummy",
        "token_preview": auth_env["Token"][:50] + "..." if auth_env["Token"] else "None",
        "sign_preview": auth_env["Sign"][:50] + "..." if auth_env["Sign"] else "None",
        "production": auth_env["production"]
    }


@app.get("/ultimo")
def ultimo(cbte_tipo: int = 11):
    auth_env = get_auth_from_env()
    # Modo testing con credenciales dummy o simuladas
    if "dummy" in auth_env["Token"] or "testing" in auth_env["Sign"]:
        return {"cbte_tipo": cbte_tipo, "ultimo": 100}
    
    client = fe_client(auth_env["production"])
    auth = {"Token": auth_env["Token"], "Sign": auth_env["Sign"], "Cuit": CUIT}
    resp = fe_ultimo_autorizado(client, auth, PV, cbte_tipo)
    return {"cbte_tipo": cbte_tipo, "ultimo": resp.CbteNro}


# Variable global para tokens manuales
_manual_tokens = {}

class TokensModel(BaseModel):
    token: str
    sign: str

@app.post("/set_tokens")
def set_manual_tokens(tokens: TokensModel):
    """Permite inyectar tokens WSAA manualmente"""
    import json
    global _manual_tokens
    _manual_tokens = {"Token": tokens.token, "Sign": tokens.sign, "production": PROD}
    
    # Guardar también en archivo temporal
    try:
        manual_tokens_file = "/tmp/manual_wsaa_tokens.json"
        with open(manual_tokens_file, 'w') as f:
            json.dump(_manual_tokens, f)
    except Exception as e:
        print(f"Error guardando tokens: {e}")
    
    return {"status": "Tokens configurados exitosamente", "preview": f"Token: {tokens.token[:50]}..."}

@app.get("/get_tokens")
def get_manual_tokens():
    """Muestra los tokens actuales"""
    import json
    try:
        manual_tokens_file = "/tmp/manual_wsaa_tokens.json"
        if os.path.exists(manual_tokens_file):
            with open(manual_tokens_file, 'r') as f:
                tokens = json.load(f)
            return {"status": "Tokens configurados", "preview": f"Token: {tokens['Token'][:50]}..."}
    except:
        pass
    return _manual_tokens if _manual_tokens else {"status": "No hay tokens configurados"}


@app.post("/facturar")
def facturar(monto: float, cbte_tipo: int = 11, concepto: int = 1, doc_tipo: int = 99, doc_nro: int = 0, iva_cond: int = 5):
    try:
        auth_env = get_auth_from_env()
        
        # Modo testing con credenciales dummy o simuladas
        if "dummy" in auth_env["Token"] or "testing" in auth_env["Sign"]:
            return {
                "resultado": "A",
                "cae": "12345678901234",
                "vencimiento": "20250825",
                "numero": 101,
                "pto_vta": PV,
                "cbte_tipo": cbte_tipo,
                "modo": "testing"
            }
        
        client = fe_client(auth_env["production"])
        auth = {"Token": auth_env["Token"], "Sign": auth_env["Sign"], "Cuit": CUIT}
        
        print(f"🔍 Obteniendo último comprobante...")
        last = fe_ultimo_autorizado(client, auth, PV, cbte_tipo)
        print(f"Último comprobante: {last.CbteNro if last else 'None'}")
        
        nro = (last.CbteNro or 0) + 1
        print(f"📄 Generando factura número: {nro}")
        
        neto, iva = monto, 0.0
        print(f"💰 Monto: {monto}, Neto: {neto}, IVA: {iva}, Cond IVA: {iva_cond}")
        
        resp = fe_solicitar_cae(client, auth, PV, cbte_tipo, nro, concepto, doc_tipo, doc_nro, monto, neto, iva, iva_cond)
        print(f"📋 Respuesta WSFE: {resp}")
        print(f"📋 Tipo de respuesta: {type(resp)}")
        
        if resp is None:
            raise HTTPException(status_code=400, detail="WSFE devolvió None - posible problema de autorización o configuración")
        
        if not hasattr(resp, 'FeDetResp') or resp.FeDetResp is None:
            raise HTTPException(status_code=400, detail=f"Respuesta WSFE inválida: {resp}")
        
        if not hasattr(resp.FeDetResp, 'FECAEDetResponse') or not resp.FeDetResp.FECAEDetResponse:
            raise HTTPException(status_code=400, detail=f"No hay detalles en la respuesta: {resp.FeDetResp}")
        
        det = resp.FeDetResp.FECAEDetResponse[0]
        
        # Si hay errores, incluirlos en la respuesta
        errors = []
        if hasattr(resp, 'Errors') and resp.Errors and hasattr(resp.Errors, 'Err'):
            errors = [f"Error {err.Code}: {err.Msg}" for err in resp.Errors.Err]
        
        observations = []
        if hasattr(det, 'Observaciones') and det.Observaciones and hasattr(det.Observaciones, 'Obs'):
            observations = [f"Obs {obs.Code}: {obs.Msg}" for obs in det.Observaciones.Obs]
        
        result = {
            "resultado": det.Resultado,
            "cae": det.CAE,
            "vencimiento": det.CAEFchVto,
            "numero": nro,
            "pto_vta": PV,
            "cbte_tipo": cbte_tipo,
        }
        
        if errors:
            result["errors"] = errors
        if observations:
            result["observations"] = observations
            
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/facturar/pdf")
def facturar_pdf(monto: float, cbte_tipo: int = 11, concepto: int = 1, doc_tipo: int = 99, doc_nro: int = 0):
    """Genera factura y retorna PDF"""
    # Generar factura
    ticket_data = facturar(monto, cbte_tipo, concepto, doc_tipo, doc_nro)
    
    # Generar PDF
    pdf_bytes = generate_ticket_pdf(ticket_data, str(CUIT))
    
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=factura_{ticket_data['numero']}.pdf"}
    )