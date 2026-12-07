# Evidências de execução

Em 7 de dezembro de 2026, a pipeline processou o CSV nacional de setembro de 2024 com SHA-256 `3c3afc9c18f6384eb09b1fb1fd4c6b19d003f23de1624971eb9a111a38f3ab9d`. A referência executável está em src/inpe_ocorrencias_fogo/pipeline.py.

| Verificação | Resultado observado |
|---|---|
| Município, satélite e bioma | Corumbá (5003207), AQUA_M-T, Pantanal |
| Detecções com ID único | 404 |
| Participação | 363 focos em 82 grupos, 41 isolados, maior grupo com 18 membros |
| Primeiro e último instante | 02/09 18:09:00 a 30/09 18:58:00 UTC |
| Longitude e latitude | −58,08765 a −55,14956 e −20,87698 a −17,19367 graus |
| FRP | 5,3 a 1.192,0 MW, presente em todos os 404 focos |
| Comparação com o polígono simplificado do IBGE | 402 pontos cobertos e 2 fora. Preservada a atribuição municipal original do INPE |
| Chrome em 02/09 | 29 focos e 5 agrupamentos mensais com detecção no dia |

O comando `python -m unittest discover -v` passou nos três testes de página, GeoJSON real e limiares de agrupamento. As verificações incluem contagem de membros, intervalos, posição dos centros, coordenadas, FRP, identificadores, município e atributos. O caso unitário de fronteira usa coordenadas controladas e verifica inclusão nos limiares, exclusão acima deles e encadeamento. O mapa usa exclusivamente registros oficiais.

O comando `python -m tests.navegador` abriu o serviço Flask em Chrome, alternou camada e dia, verificou os pontos visíveis e abriu o detalhe com cinco atributos. Testou também a largura de 390 px sem rolagem horizontal. O teste terminou sem exceções JavaScript.

[Mapa mensal](capturas/grupos.png) · [Detalhe de uma detecção](capturas/foco.png) · [Tela móvel](capturas/mobile.png)

A verificação cobre o recorte publicado. Não houve confronto com ocorrências confirmadas em campo.
