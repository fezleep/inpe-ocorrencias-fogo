# Decisões do Tema 3

## Recorte e interpretação

Selecionamos o município pelo código 5003207 do CSV e um único satélite, AQUA_M-T, para evitar misturar cadências e resoluções de instrumentos distintos. O mês civil é definido em UTC. A malha simplificada do IBGE contextualiza a leitura. A atribuição municipal vem do INPE.

Um foco é uma detecção térmica por satélite. Reobservações, nuvens, horário da passagem e resolução do sensor afetam a amostra. Um agrupamento estimado é uma hipótese de proximidade. Um incêndio confirmado exige evidência independente, como vistoria ou boletim com localização e data. A fonte utilizada não fornece essa confirmação.

## Geometria e parâmetros

1. Validar a edição pelo hash, os identificadores únicos, as datas e uma faixa regional de coordenadas. Converter FRP negativa ou ausente em valor nulo. Preservar FRP em MW por detecção.
2. Projetar os pontos em WGS 84 / UTM 21S (EPSG:32721). Ligar pares a até 2.000 m e até 24 h, inclusive. Usar a ordenação temporal para encerrar a busca por vizinhos antigos.
3. Cada componente conexo com dois ou mais membros recebe um identificador mensal. Focos isolados continuam consultáveis. Os valores escolhidos permitem explorar vizinhanças locais em passagens próximas. São parâmetros exploratórios, sem calibração com registros de campo.
4. Representar cada grupo pelo centroide da envoltória convexa dos pontos, calculado em metros. Para dois pontos distintos o centro é o ponto médio. Exportar em longitude/latitude WGS 84. O tamanho do símbolo segue um raio de 4 + √n pixels, onde n é o número de focos.
5. O filtro diário mostra grupos mensais com ao menos uma detecção naquele dia. Quantidade, centro e intervalo continuam mensais.

Encadeamentos podem produzir grupos maiores que 2 km ou mais longos que 24 h. Reduzir os limiares pode fragmentar grupos e ampliá-los pode reunir ocorrências independentes. O centro pode cair entre detecções. A geometria não delimita área queimada. O processamento tem custo quadrático no pior caso e foi dimensionado para um município, um mês e um sensor. GeoPandas atende às operações vetoriais deste recorte.

## Persistência conceitual e lógica proposta

Um arquivo fonte fornece muitos focos. Um município contém muitos focos. Uma execução processa um arquivo para um município e gera grupos. A associação registra a participação de cada foco em uma execução, permitindo reproduzir agrupamentos com outros limiares.

| Entidade | Atributos e restrições |
|---|---|
| Fonte | id PK, URL, SHA-256 único, mês UTC |
| Município | código IBGE PK, nome, UF, contorno MultiPolygon/Polygon EPSG:4326 |
| Foco | id do INPE PK, fonte FK, município FK, instante UTC, satélite, bioma, FRP MW opcional, geometria Point EPSG:4326 |
| Execução | id PK, fonte FK, município FK, satélite, distância em m, janela em h, mínimo de membros, CRS métrico, versão do algoritmo |
| Grupo | PK composta (execução FK, código), início UTC, fim UTC, quantidade, centro Point EPSG:4326 |
| Participação | PK composta (execução FK, foco FK), código de grupo opcional, FK (execução, código) para Grupo |

Em cada execução, um foco integra no máximo um grupo. O código nulo representa um isolado. Quantidade e intervalo são derivados dos membros. O MVP materializa grupos e focos em JSON para leitura local. As entidades acima descrevem uma futura persistência relacional.
