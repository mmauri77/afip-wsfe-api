# src/wsfe_client.py
from zeep import Client
import datetime as dt

WSFE_HOMO_WSDL = "https://wswhomo.afip.gov.ar/wsfev1/service.asmx?WSDL"
WSFE_PROD_WSDL = "https://servicios1.afip.gov.ar/wsfev1/service.asmx?WSDL"


def fe_client(production: bool = False):
    return Client(WSFE_PROD_WSDL if production else WSFE_HOMO_WSDL)


def fe_ultimo_autorizado(client, auth: dict, pto_vta: int, cbte_tipo: int):
    return client.service.FECompUltimoAutorizado(
        Auth=auth, PtoVta=pto_vta, CbteTipo=cbte_tipo
    )


def fe_solicitar_cae(
    client,
    auth: dict,
    pto_vta: int,
    cbte_tipo: int,
    numero: int,
    concepto: int,
    doc_tipo: int,
    doc_nro: int,
    imp_total: float,
    imp_neto: float,
    imp_iva: float,
    iva_cond: int = 5,  # 5=Consumidor Final
):
    hoy = dt.datetime.now().strftime("%Y%m%d")
    cab = {"CantReg": 1, "PtoVta": pto_vta, "CbteTipo": cbte_tipo}
    det = {
        "Concepto": concepto,  # 1=Prod, 2=Serv, 3=Mixto
        "DocTipo": doc_tipo,   # 80=CUIT, 96=DNI, 99=CF
        "DocNro": doc_nro,
        "CbteDesde": numero,
        "CbteHasta": numero,
        "CbteFch": hoy,
        "ImpTotal": imp_total,
        "ImpTotConc": 0.0,
        "ImpNeto": imp_neto,
        "ImpOpEx": 0.0,
        "ImpIVA": imp_iva,
        "ImpTrib": 0.0,
        "MonId": "PES",
        "MonCotiz": 1.0,
        "CondicionIVAReceptorId": iva_cond,  # Condición frente al IVA del receptor
        # Descomentar si corresponde IVA
        # "Iva": {"AlicIva": [{"Id": 5, "BaseImp": imp_neto, "Importe": imp_iva}]},
    }
    req = {"FeCabReq": cab, "FeDetReq": {"FECAEDetRequest": [det]}}
    return client.service.FECAESolicitar(Auth=auth, FeCAEReq=req)