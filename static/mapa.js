const mapa = L.map("mapa");
L.control.scale({imperial:false}).addTo(mapa);
mapa.attributionControl.addAttribution("Malha IBGE · Focos INPE");
const camada = document.querySelector("#camada");
const dia = document.querySelector("#dia");
const total = document.querySelector("#total");
let simbolos;
function detalhe(p, grupos) {
  const linhas = grupos ? [
    ["Agrupamento", p.grupo], ["Focos no mês", p.quantidade],
    ["Início UTC", p.inicio], ["Fim UTC", p.fim]
  ] : [
    ["Detecção UTC", p.utc], ["Satélite", p.satelite], ["Bioma", p.bioma],
    ["Município", p.municipio], ["Potência radiativa", p.frp == null ? "Sem dado" : p.frp + " MW"],
    ["Agrupamento", p.grupo || "Isolado"]
  ];
  const box = document.createElement("div");
  for (const [chave, valor] of linhas) {
    const linha = document.createElement("div");
    linha.textContent = chave + ": " + valor;
    box.append(linha);
  }
  return box;
}
async function iniciar() {
  const [limite, dados] = await Promise.all(["municipio","ocorrencias"].map(async nome => {
    const r = await fetch("/static/" + nome + ".json");
    if (!r.ok) throw Error(nome);
    return r.json();
  }));
  const borda = L.geoJSON(limite,{interactive:false,style:{color:"#667f70",weight:1.5,fillColor:"#fbfaf1",fillOpacity:1}}).addTo(mapa);
  mapa.fitBounds(borda.getBounds(),{padding:[12,12]});
  for (let d=1; d<=30; d++) {
    const valor = String(d).padStart(2,"0");
    const n = dados.focos.features.filter(f => f.properties.utc.slice(8,10) === valor).length;
    dia.add(new Option(valor + " set · " + n + " focos", valor));
  }
  document.querySelector("#restaurar").onclick = () => {
    dia.value = "";
    camada.value = "grupos";
    mapa.closePopup();
    mapa.fitBounds(borda.getBounds(), {padding:[12,12]});
    desenhar();
  };
  function desenhar() {
    if (simbolos) simbolos.remove();
    const grupos = camada.value === "grupos";
    const focos = dados.focos.features.filter(f => !dia.value || f.properties.utc.slice(8,10) === dia.value);
    const ativos = new Set(focos.map(f => f.properties.grupo));
    const itens = grupos ? dados.grupos.features.filter(f => ativos.has(f.properties.grupo)) : focos;
    simbolos = L.geoJSON(itens,{
      pointToLayer:(f,ll) => L.circleMarker(ll,{radius:grupos ? 4+Math.sqrt(f.properties.quantidade) : 4,color:grupos?"#7c281d":"#0b5856",weight:1.5,fillColor:grupos?"#d16b40":"#409c92",fillOpacity:.85}),
      onEachFeature:(f,l) => l.bindPopup(detalhe(f.properties,grupos))
    }).addTo(mapa);
    total.textContent = itens.length + (grupos?" agrupamentos":" focos") + " no período";
    document.querySelector("#legenda").textContent = grupos ? "Círculos maiores indicam mais focos no grupo mensal. O dia seleciona grupos com detecção naquela data." : "Cada ponto marca a coordenada de um foco. Selecione-o para consultar seus atributos.";
  }
  camada.onchange = dia.onchange = desenhar;
  desenhar();
}
iniciar().catch(() => total.textContent = "Falha ao carregar os dados locais.");
