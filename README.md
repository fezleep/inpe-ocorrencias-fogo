# Observatório Geoespacial de Queimadas

## Demonstração no Windows

Abra iniciar.bat na raiz para consultar o mapa offline. Selecione a representação e o dia UTC. A lista de dias informa o número de focos em cada data. Restaurar visualização recupera os grupos mensais e o enquadramento de Corumbá. Feche o terminal para encerrar. Em um clone novo, prepare a .venv conforme as instruções abaixo.

*Representação espaço-temporal de ocorrências de fogo em Corumbá/MS*

O mapa reúne 404 focos detectados pelo AQUA_M-T em Corumbá em setembro de 2024. Na camada de pontos, cada símbolo corresponde a uma detecção térmica. Na camada de agrupamentos, o processamento liga pares de focos separados por até 2 km e 24 horas. Essas ligações podem formar cadeias mais extensas. A confirmação de um incêndio exige evidência independente.

## Como consultar o mapa

Alterne entre as camadas e clique nos símbolos para consultar seus atributos. Ao selecionar um dia em UTC, o mapa exibe os grupos que tiveram alguma detecção naquela data. O centro, a contagem de focos e o intervalo de cada grupo continuam referentes ao mês.

![Consulta dos agrupamentos](docs/capturas/grupos.png)

## Executar no PowerShell

Na raiz deste repositório, com Python 3.12:

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
~~~

Abra http://127.0.0.1:5000. A aplicação inclui o recorte processado, Leaflet 1.9.4 e o contorno municipal para consulta local sem serviços externos.

## Reprocessar e validar

~~~powershell
.\.venv\Scripts\python.exe src/inpe_ocorrencias_fogo/pipeline.py
.\.venv\Scripts\python.exe -m unittest discover -v
~~~

Na primeira execução a pipeline baixa cerca de 389 MiB para data/setembro.csv. Nas seguintes, reutiliza o arquivo após conferir seu SHA-256. O resultado em static/ocorrencias.json contém duas FeatureCollections. Uma revisão da fonte que altere o hash exige reavaliação do recorte.

Para repetir a verificação visual, instale Google Chrome e execute:

~~~powershell
.\.venv\Scripts\python.exe -m pip install playwright==1.65.3
.\.venv\Scripts\python.exe -m tests.navegador
~~~

## Fontes e documentação

- [Programa Queimadas do INPE](https://data.inpe.br/queimadas/dados-abertos/index.html) e [CSV mensal do Brasil, setembro de 2024](https://dataserver-coids.inpe.br/queimadas/queimadas/focos/csv/mensal/Brasil/focos_mensal_br_202409.csv).
- [Malha simplificada de Corumbá, IBGE](https://servicodados.ibge.gov.br/api/v3/malhas/municipios/5003207?formato=application/vnd.geo%2Bjson&qualidade=minima).
- [Método e modelo de persistência](docs/DECISOES.md) · [Validação e capturas](docs/EVIDENCIAS.md) · [Roteiro de vídeo](docs/ROTEIRO.md).

## Referência bibliográfica

VIRGINIO, Felipe. **Observatório Geoespacial de Queimadas**: Representação espaço-temporal de ocorrências de fogo em Corumbá/MS. Jacareí, SP: GitHub, 2026. Disponível em: <https://github.com/fezleep/inpe-ocorrencias-fogo>. Acesso em: 7 dez. 2026.

---

Felipe Virginio\
Análise e Desenvolvimento de Sistemas | Geoprocessamento\
Jacareí – SP · 2026
