"""Recorte oficial e componentes conexos por proximidade no espaço e no tempo."""
import csv
import hashlib
import json
import shutil
from pathlib import Path
from urllib.request import urlopen

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
URL = "https://dataserver-coids.inpe.br/queimadas/queimadas/focos/csv/mensal/Brasil/focos_mensal_br_202409.csv"
SHA = "3c3afc9c18f6384eb09b1fb1fd4c6b19d003f23de1624971eb9a111a38f3ab9d"
RAIO_M = 2000
JANELA = pd.Timedelta(hours=24)


def obter():
    pasta = ROOT / "data"
    pasta.mkdir(exist_ok=True)
    arquivo = pasta / "setembro.csv"
    if not arquivo.exists():
        parcial = arquivo.with_suffix(".part")
        with urlopen(URL, timeout=120) as resposta, parcial.open("wb") as destino:
            shutil.copyfileobj(resposta, destino)
        verificar(parcial)
        parcial.replace(arquivo)
    else:
        verificar(arquivo)
    return arquivo


def verificar(arquivo):
    with arquivo.open("rb") as entrada:
        if hashlib.file_digest(entrada, "sha256").hexdigest() != SHA:
            raise ValueError("CSV diferente da edição documentada. Confira a origem e o SHA-256.")


def selecionar(arquivo):
    with arquivo.open(encoding="utf-8-sig", newline="") as entrada:
        registros = [r for r in csv.DictReader(entrada)
                     if r["municipio_id"] == "5003207" and r["satelite"] == "AQUA_M-T"]
    df = pd.DataFrame(registros)
    datas = pd.to_datetime(df.data_hora_gmt, utc=True)
    if not datas.dt.strftime("%Y-%m").eq("2024-09").all() or df.id.duplicated().any():
        raise ValueError("Data fora do recorte ou identificador repetido")
    df["utc"] = datas.dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    for campo in ["lat", "lon", "frp"]:
        df[campo] = pd.to_numeric(df[campo])
    df["frp"] = df.frp.where(df.frp >= 0)
    if not (df.lon.between(-59, -55) & df.lat.between(-21, -16)).all():
        raise ValueError("Coordenadas incompatíveis com a região")
    campos = ["id", "utc", "satelite", "bioma", "municipio", "frp"]
    return gpd.GeoDataFrame(df[campos], geometry=gpd.points_from_xy(df.lon, df.lat),
                            crs=4326).sort_values(["utc", "id"]).reset_index(drop=True)


def componentes(focos):
    """Entrada ordenada por UTC. Cada aresta satisfaz ambos os limiares."""
    pontos = focos.to_crs(32721).geometry
    datas = pd.to_datetime(focos.utc, utc=True)
    vizinhos = [set() for _ in pontos]
    for i, ponto in enumerate(pontos):
        for j in range(i - 1, -1, -1):
            if datas[i] - datas[j] > JANELA:
                break
            if ponto.distance(pontos[j]) <= RAIO_M:
                vizinhos[i].add(j)
                vizinhos[j].add(i)
    vistos = set()
    for i in range(len(pontos)):
        if i in vistos:
            continue
        membros, fila = [], [i]
        vistos.add(i)
        while fila:
            atual = fila.pop()
            membros.append(atual)
            novos = vizinhos[atual] - vistos
            vistos.update(novos)
            fila.extend(novos)
        if len(membros) >= 2:
            yield sorted(membros)


def processar():
    focos = selecionar(obter())
    focos["grupo"] = None
    grupos = []
    for numero, indices in enumerate(componentes(focos), 1):
        codigo = f"G{numero:03}"
        parte = focos.loc[indices]
        focos.loc[indices, "grupo"] = codigo
        centro = parte.to_crs(32721).geometry.union_all().convex_hull.centroid
        grupos.append(dict(grupo=codigo, quantidade=len(parte), inicio=parte.utc.min(),
                           fim=parte.utc.max(), geometry=centro))
    centros = gpd.GeoDataFrame(grupos, crs=32721).to_crs(4326)
    produto = {k: json.loads(v.to_json(drop_id=True)) for k, v in
               [("focos", focos), ("grupos", centros)]}
    destino = ROOT / "static" / "ocorrencias.json"
    parcial = destino.with_suffix(".tmp")
    parcial.write_text(json.dumps(produto, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    parcial.replace(destino)
    print(f"{len(focos)} focos; {len(centros)} grupos; {focos.grupo.isna().sum()} isolados")


if __name__ == "__main__":
    processar()
