import json
import unittest
from collections import Counter

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point

from src.inpe_ocorrencias_fogo.pipeline import ROOT, componentes
from app import app


class Consulta(unittest.TestCase):
    def test_pagina(self):
        self.assertEqual(app.test_client().get("/").status_code, 200)

    def test_geojson_real(self):
        dados = json.loads((ROOT / "static/ocorrencias.json").read_text(encoding="utf8"))
        focos = gpd.GeoDataFrame.from_features(dados["focos"], crs=4326)
        grupos = gpd.GeoDataFrame.from_features(dados["grupos"], crs=4326)
        self.assertEqual(len(focos), 404)
        self.assertEqual(focos.id.nunique(), 404)
        self.assertTrue(focos.geometry.x.between(-59,-55).all())
        self.assertTrue(focos.geometry.y.between(-21,-16).all())
        self.assertTrue(focos.utc.str.startswith("2024-09").all())
        self.assertEqual(set(focos.satelite), {"AQUA_M-T"})
        self.assertEqual(set(focos.municipio), {"CORUMBÁ"})
        self.assertFalse(focos.bioma.isna().any())
        self.assertTrue((focos.frp.dropna() >= 0).all())
        self.assertEqual(Counter(focos.grupo.dropna()), dict(zip(grupos.grupo, grupos.quantidade)))
        for g in grupos.itertuples():
            membros = focos[focos.grupo == g.grupo]
            self.assertEqual((g.inicio,g.fim),(membros.utc.min(),membros.utc.max()))
            self.assertTrue(membros.to_crs(32721).geometry.union_all().convex_hull.buffer(0.1)
                            .covers(gpd.GeoSeries([g.geometry], crs=4326).to_crs(32721)[0]))

    def test_limites_e_encadeamento(self):
        base = pd.Timestamp("2024-09-01", tz="UTC")
        focos = gpd.GeoDataFrame({"utc":[base + pd.Timedelta(hours=h) for h in [0,24,48,48,73]]},
                                 geometry=[Point(x,0) for x in [0,2000,4000,6001,4000]], crs=32721)
        self.assertEqual(list(componentes(focos)), [[0,1,2]])
