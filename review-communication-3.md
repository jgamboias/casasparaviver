# Casas para viver: revisão de comunicação 3 (como um visitante a usa)

Revisão feita a usar o site servido em `http://localhost:4173/` (pt em `/`, en em `/en/`), num navegador sem interface, a 390×844 (telemóvel) e 1366×900 (computador). Cliquei nos menus, seletores de indicador, botões «Percentagem / Face à idade», zonas Lisboa/Porto/Madeira, cores da legenda, «Como ler este mapa», «Ver tabela», pesquisa, freguesias no mapa (rato e toque), tema, idioma, anterior/seguinte, descargas, método, dicionário e sobre. As citações são o texto que aparece no ecrã. O código-fonte só serviu para indicar onde está cada texto.

Leitor-tipo: um adulto curioso, sem formação em habitação, energia, regulamentação ou estatística.

As capturas de ecrã estão em `/tmp/claude-1000/-home-joao-casasparaviver/0f1900d7-0ec5-459b-b930-18cf01ff0738/scratchpad/r3/` (a seguir: `r3/…`). É uma pasta temporária e pode ser apagada.

---

## Veredicto

**O que funciona.** As páginas abrem com uma pergunta e uma resposta. Os títulos dos mapas dizem o que se vê («Pelo menos 55% dos certificados registam um elemento fraco»). As ressalvas importantes (certificados não são casas, os Açores não aparecem, as estimativas são ajustadas) estão escritas em frases curtas. O leitor de freguesia (nome, valor, intervalo, média do município e do país) é rico. A pesquisa na tabela funciona. A página «Sobre» diz quem fez o atlas e como citá-lo.

**O que falha para este visitante.** O site parte do princípio de que o visitante sabe o que é um certificado energético, porque é que um certificado «regista» ou não uma janela, o que são as zonas V1–V3 e I1–I3, o que é «p.p.», «mediana», «décimo», «leitura mínima» ou «estimativa ajustada». Esses termos aparecem logo nos seletores e nos títulos e só são explicados em notas pequenas por baixo do mapa ou na página Método, que é longa e técnica. No telemóvel, há dois problemas que impedem o uso: o seletor de indicador sai do ecrã, e tocar numa freguesia não mostra nada à vista.

**As 5 alterações que mais contam**

1. **E1.** Explicar uma vez, na página inicial, o que é um certificado energético, quem o faz e quando, e o que quer dizer «registar» um elemento.
2. **E3 + E4.** Telemóvel: o seletor de indicador transborda (a página fica com 443 a 675 px de largura num ecrã de 390), e o toque numa freguesia mostra os valores fora do ecrã.
3. **E5.** «Cobertura» quer dizer duas coisas no mesmo site: o telhado e a percentagem de casas que os dados abrangem. Muda-se a segunda.
4. **E20 + E21.** Página «O clima»: os códigos V1/V2/V3 e I1/I2/I3 nunca são explicados onde aparecem, e o exercício «se a V2 aquecer» não se percebe.
5. **E9.** A página «Sobre» mostra literalmente «Escreva para {email}.» É um erro visível que tira confiança e impede correções.

---

## A. Todo o site

### E1. O site nunca diz o que é um certificado energético
- **Onde**: página inicial, primeiro parágrafo (`home.standfirst`) e cartões de números (`home.tile.*`). Captura: `r3/home_d.png`, `r3/home_m.png`. O mesmo acontece em todas as páginas: o texto «Só há certificados de casas vendidas, arrendadas, construídas ou renovadas…» só existe a meio da página Método.
- **Problema**: a primeira frase do site fala em «certificados energéticos de habitação» que «registam pelo menos um elemento fraco». O visitante não sabe que um certificado é um documento obrigatório quando se vende ou arrenda uma casa, que é feito por um técnico que a visita, nem que nele se anotam as paredes, o telhado e as janelas. Sem isto não percebe: porque é que 1,7 milhões de certificados não são todas as casas; porque é que um certificado pode «não registar» janelas; porque é que as casas recentes estão sobre-representadas (frase de `home.caveat`). Toda a leitura dos dados depende deste ponto.
- **Alteração**: acrescentar um bloco curto logo a seguir aos três cartões de números (antes de `home.caveat`), com uma chave nova `home.whatis`, e juntar-lhe a ressalva:
  - pt: «**O que é um certificado energético?** É um documento obrigatório quando uma casa é vendida, arrendada, construída ou muito renovada. Um técnico visita a casa e anota como são as paredes, o telhado e as janelas, e dá-lhe uma classe de A+ a F. Nem todos os certificados anotam tudo: muitos de apartamentos não descrevem o telhado, por exemplo. Por isso cada percentagem conta só os certificados que descrevem esse elemento. Como só há certificados de casas que mudaram de mãos ou foram construídas há pouco, as casas recentes estão mais representadas; no conjunto das casas, a situação é provavelmente pior.»
  - en: «**What is an energy certificate?** It is a document required when a home is sold, rented out, built or substantially renovated. An assessor visits the home, records what its walls, roof and windows are like, and gives it a rating from A+ to F. Not every certificate records everything: many flat certificates don't describe the roof, for example. So each percentage counts only the certificates that describe that element. Because certificates exist only for homes that changed hands or were built recently, newer homes are over-represented; across all homes, the picture is probably worse.»
  - Depois, apagar `home.caveat`, que fica incluído no bloco.
- **Prioridade**: must.

### E2. «Registar» é usado como termo técnico sem explicação
- **Onde**: `home.tile.glass` «dos certificados com janelas registadas têm vidro simples (as janelas estão registadas em 77%)», `home.tile.roof`, títulos e subtítulos de todos os mapas («entre os que registam janelas»), leitor de freguesia (`ind.*.n`, «de 155 certificados que registam janelas»). Captura: `r3/home_d.png`.
- **Problema**: o leitor não sabe que um certificado pode deixar elementos por descrever. «Só 31% registam a cobertura» lê-se como «só 31% das casas têm telhado» ou como um erro. E1 resolve a explicação. Falta tornar o texto dos cartões mais natural.
- **Alteração**:
  - `home.tile.glass` pt: «dos certificados que descrevem as janelas indicam vidro simples (77% dos certificados descrevem as janelas)»; en: «of certificates that describe the windows show single glazing (77% of certificates describe the windows)».
  - `home.tile.roof` pt: «dos certificados que descrevem o telhado indicam que não tem isolamento (só 31% descrevem o telhado, sobretudo moradias e últimos andares)»; en: «of certificates that describe the roof show it is uninsulated (only 31% describe the roof, mostly houses and top-floor flats)».
  - **Option**: usar «descrever» em todo o site em vez de «registar» (é mais claro, mas mexe em muitas chaves: `ind.*.n`, `ind.*.thin`, `ind.*.sub`, `glass.*`, dicionário), ou manter «registar» e garantir que E1 o define. Trade-off: consistência e clareza contra o volume de alterações.
- **Prioridade**: should.

### E3. Telemóvel: o seletor de indicador sai do ecrã e a página desliza para o lado
- **Onde**: seletor «Indicador» em `/` (página com 443 px de largura num ecrã de 390), `/indicadores/` (443), `/o-clima/` (675), `/as-pessoas/` (404–405), `/en/` (452). Capturas: `r3/m_clima_top.png`, `r3/m_home_tap.png` (o texto «Pelo menos um elemento fraco (mínimo)» está cortado à direita).
- **Problema**: num telemóvel real, a página fica mais larga do que o ecrã: o visitante pode arrastá-la para o lado sem querer, ou o navegador reduz o zoom da página inteira. O nome do indicador escolhido aparece cortado. É o controlo principal de cada mapa.
- **Alteração**: no componente do seletor (`.pick` / `select` nos componentes de mapa), em ecrãs estreitos pôr a etiqueta «Indicador» por cima do seletor e dar ao `select` `width: 100%; max-width: 100%; min-width: 0`. Confirmar que `document.documentElement.scrollWidth` fica a 390 em todas as páginas. Encurtar também as opções mais longas (ver E22).
- **Prioridade**: must.

### E4. Telemóvel: tocar numa freguesia não mostra nada à vista
- **Onde**: todos os mapas, no telemóvel. Captura: `r3/m_home_tap.png` (depois do toque só aparece um contorno fino; o leitor «Freguesia selecionada» fica por baixo do mapa, fora do ecrã) e `r3/m_clima_tap.png`.
- **Problema**: o visitante toca, vê um contorno quase invisível e conclui que não funcionou. Nada indica que os valores estão mais abaixo. O texto «Toque ou clique numa freguesia para ver aqui os valores» também fica por baixo do mapa, e por isso «aqui» não aponta para nada visível.
- **Alteração**: no telemóvel, ao selecionar uma freguesia, mostrar o leitor numa folha fixa no fundo do ecrã (ou deslizar a página até ao leitor). Mostrar também a frase de instrução antes do mapa, e não depois:
  - `map.readout.empty` pt: «Toque numa freguesia: os valores aparecem por baixo do mapa.»; en: «Tap a parish: its values appear below the map.» (versão para computador: pt «Clique numa freguesia para ver os seus valores ao lado.»; en «Click a parish to see its values alongside.»).
- **Prioridade**: must.

### E5. «Cobertura» quer dizer telhado e também abrangência dos dados
- **Onde**: página «Vidro simples», caixa Definição (`glass.def.coverage` «Cobertura: 77% dos certificados registam janelas»), página «O que os dados veem» (texto de abertura «A cobertura segue o mercado…», coluna da tabela «Cobertura», `ind.coverage.name`), descarga «cobertura dos certificados» (`data.file.q8`), nome do ficheiro `…_cobertura_2026-02.csv`. Capturas: `r3/indicadores_vidro-simples_m.png`, `r3/tbl_dados.png`.
- **Problema**: num site onde «cobertura» é o telhado (o mapa «Coberturas sem isolamento»), a linha «Cobertura: 77%» na página do vidro lê-se como «77% têm telhado». Na tabela de «O que os dados veem», a coluna «Cobertura 16%» parece dizer que 16% das coberturas estão bem ou mal.
- **Alteração**: guardar «cobertura» só para o telhado e usar «abrangência» (ou «quantas casas os dados veem») para o resto:
  - `glass.def.coverage` pt: «Quantos descrevem janelas»; en: «How many describe windows». Valor `glass.def.coverage.v`: pt «77% dos certificados.»; en «77% of certificates.»
  - `ind.coverage.name` pt: «Abrangência»; en mantém «Coverage».
  - `data.standfirst` pt: «Sem as casas construídas depois dos Censos, há certificados válidos para o equivalente a 28% das casas. Há mais certificados onde há mais casas arrendadas, mais construção recente e rendimentos mais altos: seguem o mercado da habitação.»; en: «Leaving out homes built after the census, there are valid certificates for the equivalent of 28% of homes. There are more where there are more rented homes, more recent construction and higher incomes: certificates follow the housing market.»
  - `data.file.q8` pt: «abrangência: certificados por cada 100 casas»; en «coverage: certificates per 100 homes». Nome do ficheiro pt: `casas-para-viver_freguesias_abrangencia_2026-02.csv`.
  - Método (`methods.pt.md`, Q8) e dicionário: usar o mesmo termo.
- **Prioridade**: must.

### E6. As «perguntas» do método e do dicionário não correspondem às páginas do site
- **Onde**: menu (1 As casas, 2 O clima, 3 As pessoas, 4 O que os dados veem); Método «Q1. … Q9.» com outros títulos («Q6. Quem pode pagar a melhoria?» contra a página «Quem vive nas casas mais frágeis?»; «Q3. Envolventes fracas nos invernos mais frios»); Dicionário «Isolamento por freguesia (perguntas 1 e 2)», «Clima… (perguntas 3 a 5)». Os links «Como foi calculado» levam a `#q1`, `#q4`, `#q6`, `#q8`. Capturas: `r3/menu_d.png`, `r3/metodo_d.png`, `r3/dic_d.png`.
- **Problema**: o visitante vem da página «O clima» (capítulo 2) e cai em «Q4. Onde vão as casas sobreaquecer?», a meio de uma lista de nove perguntas que nunca viu. No dicionário, «perguntas 3 a 5» não lhe diz nada. Não consegue ligar o método à página de onde veio.
- **Alteração**: no Método, pôr no início de cada grupo de perguntas o nome da página do atlas, com link de volta. Por exemplo, antes de Q1 (pt): «**Página do atlas: 1. As casas** (perguntas 1 e 2)»; en: «**Atlas page: 1. The homes** (questions 1 and 2)». Fazer o mesmo para Q3–Q5 → «2. O clima», Q6–Q7 → «3. As pessoas», Q8 → «4. O que os dados veem», e Q9 → «ainda não está no atlas». Usar nas perguntas do Método os mesmos títulos das páginas, ou pôr os dois: «Q6. Quem pode pagar a melhoria? (página: Quem vive nas casas mais frágeis?)». No dicionário, trocar «(perguntas 1 e 2)» por «(página As casas)», «(perguntas 3 a 5)» por «(página O clima)», etc.
- **Prioridade**: should.

### E7. Os nomes do menu não dizem o que cada página tem
- **Onde**: menu «Atlas ▾» e menu do telemóvel. Capturas: `r3/menu_d.png`, `r3/menu_m.png`.
- **Problema**: (a) «O que os dados veem» não diz que ali estão a fiabilidade dos dados e as **descargas**. Um jornalista à procura dos dados não vai lá. (b) «Vidro simples» aparece como subpágina com um quadrado azul, sozinho; o visitante pergunta onde estão as paredes e os telhados e o que significa o quadrado. (c) O Dicionário de dados não está no menu.
- **Alteração**:
  - Nome da página 4 pt: «Até onde chegam os dados (e descargas)»; en: «How far the data reach (and downloads)». **Option**: em alternativa, manter o nome atual e juntar ao menu uma entrada separada «Descarregar dados» / «Download data» que aponte para `/dados/#descargas`.
  - Subpágina: tirar o quadrado azul, ou acrescentar uma linha por baixo de «As casas» com «Paredes · Vidro simples · Coberturas» (as paredes e coberturas abrem `/indicadores/?i=…`). **Option**: escolher entre (i) mostrar os quatro indicadores no menu, (ii) mostrar só «Vidro simples» com uma explicação («página com mais pormenor»), ou (iii) tirar «Vidro simples» do menu e chegar a ela só a partir de «As casas».
  - Acrescentar «Dicionário de dados» por baixo de «Método».
- **Prioridade**: should.

### E8. As freguesias são as de 2013, e o visitante pode não encontrar a sua
- **Onde**: fontes de todos os mapas (`fig.source`, `fig.source.climate`) «INE, freguesias 2013»; pesquisa da tabela. Captura: `r3/search.png`.
- **Problema**: o visitante não sabe o que significa «freguesias 2013». Em 2025 foi aprovada a reposição de 302 freguesias, por desagregação de 135 uniões criadas em 2013 (Lei n.º 25-A/2025). Quem vive numa freguesia reposta procura o nome atual e não o encontra, porque o atlas só tem a «União das freguesias de …».
- **Alteração**: acrescentar uma nota por baixo da pesquisa e na página Sobre (chave nova `fig.note.parishes`):
  - pt: «As freguesias são as de 2013. Se a sua freguesia foi reposta em 2025, procure pelo nome da antiga união (por exemplo, escreva só o nome da sua freguesia: a união que a inclui aparece na lista).»
  - en: «Parishes are the 2013 ones. If your parish was restored in 2025, look for the former union of parishes (type just your parish's name: the union that contains it will show up).»
  - Confirmar que a pesquisa encontra palavras no meio do nome: «Souselas» deve devolver «União das freguesias de Souselas e Botão». Antes de publicar a nota, confirmar a data em que a reposição produziu efeitos.
- **Prioridade**: should.

### E9. A página Sobre mostra «{email}»
- **Onde**: `/sobre/` e `/en/about/`, secção Correções (`about.contact`). Captura: `r3/sobre_view.png`.
- **Problema**: aparece literalmente «Escreva para {email}.» Parece um site por acabar, e quem encontra um erro não tem a quem escrever.
- **Alteração**: preencher a variável `{email}` (ou trocar por um link para um formulário ou para as issues do repositório). Se não houver contacto público, usar pt: «Encontrou um erro ou uma freguesia mal identificada? Diga-nos através de [formulário/endereço].»; en: «Found an error or a misidentified parish? Tell us via [form/address].»
- **Prioridade**: must.

### E10. Siglas sem explicação: ADENE, SCE, INE, BGRI, IRS, ilc_mdes01
- **Onde**: fontes de todos os mapas («Fonte: ADENE, SCE, …; INE, freguesias 2013»; «INE, Censos 2021 (BGRI)»), `home.context.source` «(ilc_mdes01)», `fig.source.people` «sujeito passivo», `ind.income_2021.def` «(IRS)», rodapé «Dados SCE de fev. 2026». Capturas: `r3/home_d.png`, `r3/dados_d.png`.
- **Problema**: o visitante não sabe que a ADENE é a agência pública de energia, que o SCE é o sistema de certificação, que o INE é o instituto de estatística, nem o que é a BGRI. Como «sujeito passivo» é jargão fiscal, o visitante não percebe que se trata de rendimento por contribuinte.
- **Alteração**: escrever as siglas por extenso na primeira vez em cada página, ou pelo menos nas fontes:
  - `fig.source` pt: «Fonte: certificados energéticos válidos do Sistema de Certificação Energética (SCE), publicados pela ADENE – Agência para a Energia (fev. 2026); limites das freguesias de 2013 do INE (Instituto Nacional de Estatística).»; en: «Source: valid energy certificates from Portugal's Energy Certification System (SCE), published by ADENE, the national energy agency (Feb 2026); 2013 parish boundaries from INE, Statistics Portugal.»
  - `fig.source.data` pt: «… ; INE, Censos 2021 (contagens de casas por pequena área).»; en: «… ; INE, 2021 census (dwelling counts by small area).»
  - `fig.source.people` pt: «Fonte: INE, rendimento bruto declarado nas declarações de IRS por contribuinte (2021), e Censos 2021.»; en: «Source: INE, gross income declared on personal income-tax returns, per taxpayer (2021), and 2021 census.»
  - `home.context.source` pt: «Fonte: Eurostat, inquérito europeu às condições de vida (indicador ilc_mdes01).»; en: «Source: Eurostat, EU survey on income and living conditions (indicator ilc_mdes01).»
  - Rodapé `footer.data` pt: «Certificados de fev. 2026 · atlas atualizado a {built}»; en: «Certificates as of Feb 2026 · atlas updated {built}».
  - Em «Sobre › Fontes», escrever cada sigla por extenso uma vez.
- **Prioridade**: should.

### E11. «Distritos do interior» não está definido
- **Onde**: títulos `ind.coverage.title` («17% nos distritos do interior, 30% no resto») e `ind.over65_share.title`; `indicators.standfirst` «os quatro piores distritos». Capturas: `r3/dados_d.png`, `r3/as-pessoas_d.png`.
- **Problema**: não se diz quais são os distritos do interior. Quem é de Santarém ou de Viseu não sabe se está incluído. Para o leitor inglês, «district» não tem significado administrativo.
- **Alteração**: acrescentar uma nota onde estes títulos aparecem (chave nova `fig.note.interior`):
  - pt: «Distritos do interior: [lista exata usada no cálculo, ex.: Bragança, Vila Real, Viseu, Guarda, Castelo Branco, Portalegre, Évora, Beja].»
  - en: «Inland districts: [exact list used]. Districts are Portugal's 18 mainland administrative regions, each grouping several municipalities.»
  - Pôr a lista certa a partir do cálculo.
- **Prioridade**: should.

---

## B. Página inicial

### E12. A introdução anuncia «55% a 77%», mas o mapa só mostra os 55%
- **Onde**: `/`, primeiro parágrafo «Entre 55% e 77%…» e seletor do mapa com a opção «Pelo menos um elemento fraco (mínimo)». Não existe uma opção «máximo». Capturas: `r3/home_d.png`, `r3/homesel_sel0_0.png`.
- **Problema**: o visitante lê um intervalo e depois vê um único mapa, rotulado «(mínimo)», sem saber o que é «mínimo» nem onde está o «máximo». Isto leva-o a pensar que o 77% foi esquecido.
- **Alteração**: **Option**:
  (a) acrescentar a opção «Pelo menos um elemento fraco (máximo)», se os dados `any_weak_high` existirem por freguesia (o dicionário diz que sim). É o mais honesto, mas acrescenta mais uma opção ao seletor;
  (b) manter um único mapa e mudar o subtítulo `ind.any_weak_low.sub` pt: «Percentagem de certificados com parede, janela ou telhado fraco. É o valor mínimo: se o tipo de parede ambíguo contar como sem isolamento, o país passa de 55% para 77%.»; en: «Share of certificates with a weak wall, window or roof. This is the lower value: if the ambiguous wall type counts as uninsulated, the national figure goes from 55% to 77%.» Mais simples, mas o leitor não vê o mapa máximo.
- **Prioridade**: should.

### E13. «Leitura mínima», «leitura máxima» e «(mínimo)» aparecem antes de serem explicados
- **Onde**: opções do seletor: «Paredes sem isolamento, leitura mínima», «… leitura máxima», «Pelo menos um elemento fraco (mínimo)». A explicação está numa nota pequena por baixo do mapa (`map.note.walls`). Capturas: `r3/homesel_sel0_0.png`, `r3/age_legend.png`.
- **Problema**: «leitura» lembra a leitura de um contador. O visitante não sabe que se trata de duas hipóteses sobre um tipo de parede. Além disso, o pt usa «(mínimo)» numa opção e «leitura mínima» noutra, e o en usa «lower reading» nas duas.
- **Alteração**:
  - Opções: `ind.wall_uninsulated_low.long` pt «Paredes sem isolamento (contagem mínima)»; en «Uninsulated walls (lowest count)». `ind.wall_uninsulated_high.long` pt «Paredes sem isolamento (contagem máxima)»; en «Uninsulated walls (highest count)». `ind.any_weak_low.name/long` pt «Pelo menos um elemento fraco (contagem mínima)»; en «At least one weak element (lowest count)».
  - **Option**: manter «leitura mínima/máxima» e só uniformizar «(mínimo)» → «leitura mínima». Trade-off: «contagem» é mais concreto; «leitura» já aparece no Método e no dicionário, e mudá-lo obriga a mudar esses textos.
  - Pôr a explicação logo a seguir ao título do mapa quando um indicador de paredes está escolhido, e não só nas notas finais. `map.note.walls` pt: «Porquê mínimo e máximo? Mais de metade dos certificados descreve a parede como «simples ou dupla rebocada, posterior a 1960», sem dizer se tem isolamento. A contagem mínima conta-as como isoladas (21% sem isolamento no país); a máxima, como não isoladas (75%). A realidade está entre as duas.»; en: «Why lowest and highest? More than half of certificates describe the wall as 'single or double rendered, after 1960' without saying whether it is insulated. The lowest count treats these as insulated (21% uninsulated nationally); the highest, as uninsulated (75%). The truth lies in between.»
- **Prioridade**: must.

### E14. A secção «O atlas» da página inicial mostra cinco cartões para o capítulo 1 e nada para os outros
- **Onde**: `/`, secção «O atlas»: capítulo 1 com cinco cartões de indicadores; «2 O clima», «3 As pessoas», «4 O que os dados veem» só com o título. Captura: `r3/home_d.png`.
- **Problema**: o visitante não sabe o que vai encontrar nas páginas 2 a 4 nem que perguntas respondem. Os cinco cartões repetem as opções do seletor que acabou de ver. Os títulos dos capítulos 2 a 4 não parecem clicáveis.
- **Alteração**: dar a cada capítulo um cartão com a pergunta e uma frase:
  - 1 pt: «**As casas** – Onde estão as paredes, janelas e telhados mal isolados?»; en: «**The homes** – Where are the poorly insulated walls, windows and roofs?»
  - 2 pt: «**O clima** – As casas estão preparadas para o frio e para o calor do sítio onde estão?»; en: «**The climate** – Are homes ready for the cold and heat where they stand?»
  - 3 pt: «**As pessoas** – Quem vive nas freguesias com casas mais frágeis?»; en: «**The people** – Who lives in the parishes with the most fragile homes?»
  - 4 pt: «**Até onde chegam os dados** – Que parte das casas os certificados mostram, e onde descarregar os dados.»; en: «**How far the data reach** – How much of the housing the certificates show, and where to download the data.»
  - Tirar os cinco cartões de indicadores, ou passá-los para dentro do cartão 1 como links pequenos.
- **Prioridade**: should.

### E15. O parágrafo do Eurostat não se liga ao resto
- **Onde**: `/`, «Portugal está entre os países da União Europeia onde mais pessoas dizem não conseguir manter a casa adequadamente aquecida (16% em 2025, contra 9% na UE)…». Captura: `r3/home_d.png`.
- **Problema**: o visitante não percebe se os 16% vêm dos certificados ou de outra fonte, nem o que têm a ver com o mapa. «Adequadamente aquecida» soa a linguagem oficial.
- **Alteração**: `home.context` pt: «Porque importa: num inquérito europeu, 16% das pessoas em Portugal disseram em 2025 que não conseguem manter a casa quente o suficiente no inverno, contra 9% na média da União Europeia. Casas mal isoladas são parte da razão, e com verões mais quentes também aquecem demais.»; en: «Why it matters: in an EU survey, 16% of people in Portugal said in 2025 that they cannot keep their home warm enough in winter, against 9% across the EU. Poorly insulated homes are part of the reason, and with hotter summers they also overheat.»
- **Prioridade**: could.

---

## C. Página «As casas» (`/indicadores/`)

### E16. A abertura usa estatística que o visitante não conhece
- **Onde**: `indicators.standfirst` «Entre freguesias, as três ordenações concordam bastante (correlação de 0,65 a 0,73, numa escala de −1 a 1).» e «as suas paredes são registadas de outra forma». Captura: `r3/indicadores_d.png`.
- **Problema**: «ordenações» e «correlação» são termos estatísticos. «Registadas de outra forma» deixa o visitante sem perceber o que muda na Madeira.
- **Alteração**: pt: «Paredes, janelas e telhados desenham mapas parecidos: as freguesias com mais vidro simples tendem a ser também as que têm mais paredes e telhados sem isolamento. Portalegre, Évora e Beja estão entre os quatro piores distritos nos três elementos. A Madeira tem mais vidro simples do que qualquer distrito do continente; as suas paredes não se comparam com as do continente, porque os técnicos da ilha quase nunca usam o tipo de parede ambíguo.»; en: «Walls, windows and roofs draw similar maps: parishes with more single glazing also tend to have more uninsulated walls and roofs. Portalegre, Évora and Beja are among the four worst districts on all three. Madeira has more single glazing than any mainland district; its walls can't be compared with the mainland's, because the island's assessors hardly ever use the ambiguous wall type.» Os valores da correlação podem ir para o Método.
- **Prioridade**: should.

### E17. «Face à idade» não diz o que muda, e o mapa usa «p.p.» sem explicar
- **Onde**: botões «Mostrar: Percentagem / Face à idade» (`view.resid`); depois de clicar, a legenda «-15 -5 5 15 p.p.», o leitor «+8 p.p.» e o subtítulo «Pontos percentuais de …». Capturas: `r3/age_legend.png`, `r3/ind_age_click.png`, `r3/age_legendclick.png`.
- **Problema**: (a) «Face à idade» não diz ao visitante o que vai ver; o en «Allowing for age» é melhor, mas também vago. (b) «p.p.» é uma sigla de economista; o leitor lê «+8 p.p.» sem saber que quer dizer «8 pontos acima do esperado». (c) A legenda não diz o que é o cinzento do meio (−5 a +5 = «como esperado»). (d) «Este mapa testa a idade menos bem» e «a taxa nacional do seu período de construção» são frases técnicas.
- **Alteração**:
  - `view.resid` pt: «Comparado com o esperado pela idade»; en: «Compared with what age predicts». **Option**: versão curta, pt «Descontar a idade» / en «Remove age effect». Trade-off: o botão fica mais curto, mas é menos claro.
  - `unit.pp` pt: «pontos»; en: «points». No leitor, escrever por extenso: «+8 pontos acima do esperado» / «8 pontos abaixo do esperado».
  - Legenda `ind.*_resid.legend` pt: «Roxo = mais do que o esperado pela idade das casas · cinzento = como esperado (±5 pontos) · verde = menos»; en: «Purple = more than building age predicts · grey = as expected (±5 points) · green = less».
  - `ind.glass_single_resid.def` pt: «Cada freguesia é comparada com o que teria se as suas casas, de cada época, tivessem o vidro simples da média do país para essa época. +10 pontos quer dizer, por exemplo, 50% de vidro simples onde a idade das casas faria esperar 40%. Roxo: mais do que a idade explica. Verde: menos, por exemplo porque mais casas antigas foram renovadas. A idade das casas explica cerca de 63% das diferenças entre freguesias.»; en: «Each parish is compared with what it would have if its homes of each period had the national average single glazing for that period. +10 points means, for example, 50% single glazing where building age would predict 40%. Purple: more than age explains. Green: less, for example because more old homes have been renovated. Building age explains about 63% of the differences between parishes.» Usar o mesmo modelo para coberturas e paredes. Nas paredes, trocar «este mapa testa a idade menos bem» por pt «nas paredes, o próprio tipo de parede depende da época de construção, por isso esta comparação é menos limpa do que nas janelas e telhados»; en «for walls, the wall type itself depends on the building period, so this comparison is less clean than for windows and roofs».
- **Prioridade**: must.

### E18. Ao clicar uma cor da legenda, o mapa fica quase vazio e não diz quantas freguesias tem
- **Onde**: legenda («Toque numa cor para destacar essas freguesias»), por exemplo a cor verde-escura em «Face à idade». Captura: `r3/age_legendclick.png`.
- **Problema**: quando a classe tem poucas ou nenhuma freguesias, o mapa desbota todo e o visitante não sabe se o clique funcionou, se não há freguesias nessa cor nem como voltar atrás.
- **Alteração**: ao destacar, mostrar junto à legenda pt «{n} freguesias nesta cor · tocar de novo para ver todas»; en «{n} parishes in this colour · tap again to show all». Se n = 0: pt «Nenhuma freguesia nesta cor»; en «No parish in this colour».
- **Prioridade**: should.

---

## D. Página «Vidro simples»

### E19. A caixa «Definição» usa rótulos técnicos
- **Onde**: `/indicadores/vidro-simples/`, caixa Definição: «Conta», «Denominador», «Cobertura», «Mínimo». Captura: `r3/indicadores_vidro-simples_m.png`.
- **Problema**: «Denominador» é vocabulário de matemática; «Cobertura» confunde com o telhado (E5); «Mínimo: 15 certificados…» mistura regra de apresentação com «margem de incerteza» e «valor observado», termos que o visitante ainda não conhece.
- **Alteração**:
  - `glass.def.counts` pt «O que se conta»; en «What is counted».
  - `glass.def.denominator` pt «Em relação a»; en «Out of».
  - `glass.def.coverage` ver E5.
  - `glass.def.min` pt «Freguesias com poucos dados»; en «Parishes with few data». Valor pt: «Com menos de 15 certificados que descrevem janelas, a freguesia aparece tracejada. Nas restantes, o mapa mostra uma estimativa que puxa os valores das freguesias pequenas para a média do município. Ao tocar numa freguesia vê o valor real dos seus certificados e o intervalo onde o valor verdadeiro muito provavelmente está.»; en: «With fewer than 15 certificates describing windows, the parish is hatched. Elsewhere the map shows an estimate that pulls small parishes toward their municipality's average. Tapping a parish shows the actual value from its certificates and the range where the true value very probably lies.»
  - **Option**: pôr «Porque importa» antes do mapa (logo depois da abertura) em vez de no fim. Trade-off: o leitor percebe logo a relevância, mas o mapa fica mais abaixo no ecrã.
- **Prioridade**: should.

---

## E. Página «O clima»

### E20. Os códigos de zona climática (V1–V3, I1–I3) nunca são explicados onde aparecem
- **Onde**: `/o-clima/`: subtítulo «numa zona de verão quente (V2 ou V3)», legenda «Só zona V1», opção «Casas que passariam ao risco mais alto se os verões da V2 aquecessem», texto «zonas de inverno frio (I2 e I3) como na zona amena (I1)», leitor «Só 1 certificados das zonas I2 e I3». A definição só existe no glossário do Método. Capturas: `r3/o-clima_d.png`, `r3/m_clima_top.png`.
- **Problema**: o visitante não sabe que há uma classificação oficial do clima para edifícios, quem a define, nem o que V2 quer dizer. Toda a página assenta nestes códigos.
- **Alteração**: acrescentar um bloco curto entre a abertura e o mapa (chave nova `climate.zones`):
  - pt: «**Zonas climáticas.** A lei dos edifícios divide o país em zonas de clima, e cada certificado indica a sua. No inverno há três zonas: I1 (mais amena, sobretudo o litoral e o sul), I2 e I3 (mais fria, nas serras do interior norte e centro). No verão também há três: V1 (mais fresca), V2 e V3 (mais quente, sobretudo o interior do Alentejo e do vale do Douro). A zona depende do município e da altitude.»
  - en: «**Climate zones.** Portugal's building rules divide the country into climate zones, and each certificate states its zone. In winter there are three: I1 (mildest, mostly the coast and the south), I2 and I3 (coldest, in the northern and central inland mountains). In summer there are three too: V1 (coolest), V2 and V3 (hottest, mostly inland Alentejo and the Douro valley). The zone depends on the municipality and the altitude.»
  - Confirmar as descrições geográficas no mapa das zonas antes de publicar.
  - Legenda `ind.heat_risk.na_legend` pt: «Só zona de verão mais fresca (V1): não se aplica»; en: «Coolest summer zone only (V1): not applicable».
  - `ind.i23_wall_high.na_legend` pt: «Sem zonas de inverno frio (I2, I3)»; en: «No cold winter zones (I2, I3)».
- **Prioridade**: must.

### E21. O exercício «se os verões da V2 aquecerem» não se percebe
- **Onde**: opção 3 do seletor, título «Se os verões da V2 aquecessem, 59 356 certificados passariam ao risco mais alto», legenda «mais certificados que mudariam de grupo», ponto 3 do texto «… a zona mais quente passaria a ter 107 588 certificados em risco em vez de 48 232 … os sítios mais quentes não podem piorar». Captura: `r3/climac_2.png`, `r3/o-clima_d.png`.
- **Problema**: o visitante não sabe que existe um «risco mais alto» separado do «risco», nem que «grupo» é esse. O texto diz que estas casas «já contam nos 28% em risco» e, ao mesmo tempo, que «passariam ao risco». As contas (48 232 + 59 356 = 107 588) ficam por fazer. «Os sítios mais quentes não podem piorar» parece dizer que o calor não aumenta no Alentejo.
- **Alteração**:
  - `ind.heat_v2_exposed.long` pt: «Casas em risco que passariam a estar na zona mais quente»; en: «At-risk homes that would join the hottest zone».
  - `ind.heat_v2_exposed.title` pt: «Se os verões da zona V2 ficassem como os da V3, mais 59 356 casas em risco passariam a estar na zona mais quente»; en: «If zone V2 summers became like V3, another 59,356 at-risk homes would be in the hottest zone».
  - `ind.heat_v2_exposed.legend` pt: «Mais escuro = mais casas que passariam para a zona mais quente»; en: «Darker = more homes that would move into the hottest zone».
  - `climate.point.3` pt: «Um exercício, não uma previsão: hoje há 48 232 casas em risco na zona mais quente (V3) e 59 356 na zona V2. Se os verões da V2 ficassem tão quentes como os da V3, a zona mais quente passaria a ter 107 588 casas em risco (48 232 + 59 356). O exercício só muda a V2: não pode mostrar as zonas mais quentes a aquecer ainda mais, porque não há uma zona acima da V3.»; en: «An exercise, not a forecast: today 48,232 at-risk homes are in the hottest zone (V3) and 59,356 in zone V2. If V2 summers became as hot as V3's, the hottest zone would hold 107,588 at-risk homes (48,232 + 59,356). The exercise only changes V2: it can't show the hottest areas getting hotter still, because there is no zone above V3.»
- **Prioridade**: must.

### E22. «Avaliáveis», «janelas orientadas», «mediana» e a nota técnica do ajuste
- **Onde**: título «28% dos certificados avaliáveis…», «Como ler este mapa» («janelas orientadas», «igual ou superior à mediana do seu tipo de casa (4,9 m² …)»), nota `map.adjusted.heat` «Só a parte das casas com cobertura e janelas fracas é ajustada; a parte de casas em cada zona de verão é a observada…». Capturas: `r3/o-clima_d.png`, `r3/climac_1.png`.
- **Problema**: o visitante não sabe que «avaliáveis» quer dizer «com telhado e direção das janelas descritos», nem o que é a mediana. A nota sobre o ajuste é incompreensível sem conhecer o método.
- **Alteração**:
  - `ind.heat_risk.title` pt: «Das casas que se podem avaliar, 28% juntam telhado sem isolamento e muito vidro ao sol»; en: «Of the homes that can be assessed, 28% combine an uninsulated roof with a lot of sun-facing glass».
  - `ind.heat_risk.def` pt: «Só se pode avaliar uma casa quando o certificado descreve o telhado e para onde estão viradas as janelas (22% dos certificados, sobretudo moradias e últimos andares). Está em risco quando junta três coisas: telhado sem isolamento; mais vidro virado a sul, sudoeste ou poente do que metade das casas do mesmo tipo (mais de 4,9 m² nas moradias, 3,6 m² nos apartamentos); e uma zona de verão quente (V2 ou V3). Os toldos, estores e sombras não entram, porque os certificados não os distinguem.»; en: «A home can only be assessed when its certificate describes the roof and which way the windows face (22% of certificates, mostly houses and top-floor flats). It is at risk when three things hold: an uninsulated roof; more south-, south-west- or west-facing glass than half of homes of its type (over 4.9 m² for houses, 3.6 m² for flats); and a hot summer zone (V2 or V3). Awnings, shutters and shade aren't counted, because certificates don't record them.»
  - `map.adjusted.heat` pt: «Nas freguesias com poucas casas avaliáveis, o valor é puxado para o do município, mas nunca acima do que a zona climática permite: uma freguesia toda na zona fresca não aparece com risco.»; en: «In parishes with few assessable homes the value is pulled toward the municipality's, but never above what the climate zone allows: a parish entirely in the cool zone never shows risk.»
- **Prioridade**: should.

### E23. «Não.» é uma resposta mais forte do que os dados mostram
- **Onde**: `climate.standfirst` «Não. Nas zonas de inverno mais frio do continente, as paredes não estão mais isoladas…». Captura: `r3/o-clima_d.png`.
- **Problema**: o visitante lê «as casas não estão preparadas para o clima» como um facto absoluto. Os dados mostram outra coisa: as zonas frias não estão *mais* bem isoladas do que as amenas, e 28% das casas avaliáveis estão em risco no verão. Também não se diz que a comparação é entre casas da mesma idade.
- **Alteração**: pt: «Pouco. Nas zonas de inverno mais frio do continente, as paredes não estão mais isoladas do que no resto do país, comparando casas da mesma idade. No verão, 28% das casas que se podem avaliar juntam telhado sem isolamento e muito vidro virado a sul e poente.»; en: «Not much. In the mainland's coldest winter zones, walls are no better insulated than elsewhere, comparing homes of the same age. In summer, 28% of the homes that can be assessed combine an uninsulated roof with a lot of south- and west-facing glass.» **Option**: manter «Não.» se o dono do projeto considerar que a resposta é defensável. Trade-off: uma resposta firme é mais citável, mas um jornalista vai reproduzi-la como facto.
- **Prioridade**: should.

### E24. Duas tramas cinzentas parecidas na mesma legenda
- **Onde**: legenda do risco de sobreaquecimento: «Poucos certificados (menos de 15)» (riscas diagonais) e «Só zona V1» (pontos). Capturas: `r3/m_clima_tap.png`, `r3/o-clima_d.png`.
- **Problema**: no mapa, à escala do telemóvel, as duas tramas não se distinguem. O visitante vê o nordeste cinzento e não sabe se é «sem dados» ou «não se aplica».
- **Alteração**: dar a «não se aplica» um preenchimento liso branco ou bege claro com contorno, e deixar as riscas só para «poucos certificados». Ou aumentar o contraste e o tamanho dos pontos.
- **Prioridade**: could.

---

## F. Página «As pessoas»

### E25. A escala do rendimento acaba abaixo da média do país, sem explicação
- **Onde**: título «O rendimento médio por contribuinte vai de menos de 9000 € a mais de 14 000 €»; legenda «9000 · 10 500 · 12 000 · 14 000 €»; leitor «Média do município 10 575 € · Portugal 14 360 €». Captura: `r3/as-pessoas_d.png`; texto do leitor em `r3/pessoasc_0.png`.
- **Problema**: o visitante vê que a média do país (14 360 €) está acima do topo da escala e que quase todas as freguesias estão abaixo dela. Parece um erro. Também não se diz que é um valor **por ano**, nem que é antes de impostos.
- **Alteração**:
  - `ind.income_2021.sub` pt: «Rendimento bruto anual declarado no IRS, por contribuinte, média da freguesia, 2021»; en: «Gross annual income declared for income tax, per taxpayer, parish mean, 2021».
  - `ind.income_2021.def` acrescentar pt: «A média do país (14 360 €) é mais alta do que a da maioria das freguesias porque as freguesias das grandes cidades, onde vive muita gente, têm rendimentos mais altos.»; en: «The national mean (€14,360) is higher than in most parishes because big-city parishes, where many people live, have higher incomes.»
  - Leitor (`ind.income_2021`): mostrar «10 453 € por ano, por contribuinte» / «€10,453 a year per taxpayer».
- **Prioridade**: should.

### E26. Os resultados principais estão em texto estatístico e sem gráfico
- **Onde**: lista por baixo do mapa: «décimo mais pobre», «oito décimos mais pobres», «no 9.º décimo», «O quinto das freguesias com mais vidro simples», «1,08 vezes», «1,14 vezes a sua parte», «A mediana… está em segredo estatístico». Captura: `r3/as-pessoas_d.png`.
- **Problema**: a resposta à pergunta da página («Quem vive nas casas mais frágeis?») está nestes parágrafos, e são os mais difíceis do site. Os mapas da página mostram rendimento, idade e sobrelotação, mas não os põem ao lado das casas. O visitante vê três mapas de população e não vê a resposta.
- **Alteração**:
  - `people.point.1` pt: «Dividimos a população em dez grupos iguais, do mais pobre ao mais rico, segundo o rendimento médio da freguesia onde vive. No grupo mais pobre, 44% dos certificados têm vidro simples; no mais rico, 40%. Entre os dois não há uma descida regular.»; en: «We split the population into ten equal groups, poorest to richest, by the mean income of the parish they live in. In the poorest group, 44% of certificates show single glazing; in the richest, 40%. In between there is no steady fall.»
  - `people.point.2` pt: «Nas casas construídas antes de 1961, o vidro duplo ou triplo fica entre 29% e 35% nos oito grupos mais pobres e sobe para 38% e 50% nos dois mais ricos; o telhado isolado passa de 13% para 30% (37% no penúltimo grupo). São valores máximos: …» (o resto mantém-se); en análogo, com «groups» em vez de «tenths».
  - `people.point.3` pt: «Os 20% de freguesias com mais vidro simples têm 18,5% dos habitantes do país e 19,9% das pessoas com 65 ou mais anos: os mais velhos estão lá quase na mesma proporção que os outros, talvez um pouco mais.»; en: «The 20% of parishes with the most single glazing hold 18.5% of the country's residents and 19.9% of people aged 65 or over: older people live there in about the same proportion as everyone else, perhaps slightly more.»
  - `people.point.4` pt: «13% das famílias vivem em casas sobrelotadas (com menos divisões do que precisam). Nos 20% de freguesias com mais vidro simples, essa proporção é um pouco maior do que no resto do país (1,14 vezes).»; en: «13% of households live in overcrowded homes (fewer rooms than they need). In the 20% of parishes with the most single glazing, that share is slightly higher than in the rest of the country (1.14 times).»
  - `people.point.5` pt: «O rendimento é a média por contribuinte. O valor do meio (mediana), que seria melhor por não ser puxado pelos rendimentos muito altos, não é publicado pelo INE em três quartos das freguesias, para proteger a privacidade.»; en: «Income is the mean per taxpayer. The middle value (median), which would be better because very high incomes don't pull it up, is not published by INE for three quarters of parishes, to protect privacy.»
  - **Option**: acrescentar um gráfico simples de 10 barras (vidro simples por grupo de rendimento) antes destes pontos. Trade-off: torna a resposta visível e partilhável numa captura, mas é mais um elemento para manter.
- **Prioridade**: must (texto); a opção do gráfico decide-a o dono do projeto.

### E27. A abertura não responde à pergunta «Quem vive…?»
- **Onde**: `people.standfirst` «Não é sobretudo uma questão de rendimento…». Captura: `r3/as-pessoas_d.png`.
- **Problema**: a pergunta é «quem», e a resposta começa por «não é». O visitante chega ao fim sem uma frase que possa repetir. «Agregados», «sobrelotação» e «alojamentos de residência habitual» (no mapa 3) são termos do INE.
- **Alteração**: pt: «Gente de todos os rendimentos: as freguesias ricas e as pobres têm quase tanto vidro simples, porque o que mais pesa é a idade das casas. A diferença está nas obras: nas freguesias mais ricas, mais casas antigas já trocaram as janelas e isolaram o telhado. As pessoas com 65 ou mais anos vivem nas freguesias com mais vidro simples quase na mesma proporção que o resto da população.»; en: «People on all incomes: rich and poor parishes have almost as much single glazing, because building age matters most. The difference is in renovation: in the richest parishes, more old homes have already replaced their windows and insulated the roof. People aged 65 or over live in the parishes with the most single glazing in about the same proportion as everyone else.»
  - Mapa 3: `ind.overcrowded_share.long` pt «Famílias em casas sobrelotadas»; `ind.overcrowded_share.def` pt: «Percentagem das casas onde vive habitualmente alguém que têm menos divisões do que a família precisa (pelo menos uma a menos, segundo a regra do INE nos Censos 2021).»; en: «Share of lived-in homes with fewer rooms than the household needs (at least one fewer, by INE's 2021 census rule).»
- **Prioridade**: should.

---

## G. Página «O que os dados veem»

### E28. Dois números para o vidro simples (44% e 47%)
- **Onde**: `data.point.3` «… contando as casas pela idade real do parque, o vidro simples passa de 47% para 57%.» O resto do site diz 44%. Captura: `r3/dados_d.png`.
- **Problema**: o visitante viu 44% na página inicial e na página do vidro, e aqui lê «passa de 47%». Fica a pensar que há um erro ou que os números mudam de página para página. Também não sabe o que são «pontos» nem «parque».
- **Alteração**: pt: «Os certificados mostram mais casas recentes do que as que existem: as casas das duas épocas de construção mais recentes pesam 12 a 13 pontos percentuais mais nos certificados do que nos Censos. Por isso os números do atlas são, em geral, otimistas. Um exemplo: nos certificados que indicam a época de construção, o vidro simples é 47% (44% em todos); se cada época pesasse o mesmo que pesa nos edifícios dos Censos, seria 57%.»; en: «Certificates show more recent homes than actually exist: homes from the two newest construction periods weigh 12 to 13 percentage points more among certificates than in the census. So the atlas's figures are, in general, optimistic. For example: among certificates that state the construction period, single glazing is 47% (44% across all); if each period weighed as much as it does among census buildings, it would be 57%.» Confirmar a base dos 47% (`glass_single_with_band`) antes de publicar.
- **Prioridade**: must.

### E29. «Por cada 100 alojamentos», legenda em «%» e leitor só com «6%»
- **Onde**: subtítulo «Certificados válidos por cada 100 alojamentos dos Censos 2021»; legenda «0% … 40%», «Mais escuro = mais certificados por casa»; leitor «6% … 463 alojamentos familiares (Censos 2021)»; tabela «Cobertura 16% | Alojamentos 974». Captura: `r3/tbl_dados.png`.
- **Problema**: o leitor vê «6%» sem dizer de quê. «Alojamentos familiares» e «residência habitual» são termos do INE. «Na freguesia mediana, 15%» usa «mediana».
- **Alteração**:
  - Leitor e tabela: mostrar «6 certificados por cada 100 casas» / «6 certificates per 100 homes»; coluna `ind.coverage.ncol` pt «Casas (Censos 2021)»; en «Homes (2021 census)».
  - `ind.coverage.legend` pt: «Mais escuro = mais certificados por cada 100 casas»; en: «Darker = more certificates per 100 homes».
  - `data.point.1` pt: «Há certificados válidos para o equivalente a 28% das casas do país (40% se contarmos só as casas onde alguém vive habitualmente, sem segundas habitações nem casas vazias). Na freguesia típica, do meio da lista, são 15%.»; en: «There are valid certificates for the equivalent of 28% of the country's homes (40% counting only homes someone lives in, leaving out second homes and empty homes). In the typical parish, the middle one of the list, it is 15%.»
- **Prioridade**: should.

### E30. A frase sobre a validade dos certificados confunde
- **Onde**: `data.point.4` «A validade dos certificados de habitação (10 anos) ainda está por confirmar no texto da lei…». Captura: `r3/dados_d.png`.
- **Problema**: o visitante não sabia que os certificados expiram; a frase introduz o assunto e logo a seguir diz que não está confirmado, sem dizer o que isso muda nos números. «Área útil» e «isentas de certificação» também são termos legais.
- **Alteração**: pt: «O atlas usa só certificados válidos: os certificados de casas expiram, em princípio ao fim de 10 anos, e os antigos saem do ficheiro. O ficheiro não traz a data de cada certificado, por isso não se sabe de que ano é cada um. As moradias pequenas (50 m² ou menos de área habitável) não precisam de certificado, segundo a ADENE, e por isso podem aparecer menos do que existem.»; en: «The atlas uses only valid certificates: home certificates expire, normally after 10 years, and old ones drop out of the file. The file has no date per certificate, so we don't know each one's year. Small detached houses (50 m² of living space or less) don't need a certificate, according to ADENE, so they may be under-represented.»
- **Prioridade**: should.

### E31. Descargas: nomes dos ficheiros e «versão 20261130T120011»
- **Onde**: lista «Descarregar os dados» (nomes `casas-para-viver_freguesias_…csv`, «CSV · 1616 KB · versão 20261130T120011 · CC BY 4.0»); o Dicionário fala em `parish_q1q2.csv`, outro nome. Capturas: `r3/dados_d.png`, `r3/dic_d.png`.
- **Problema**: o visitante descarrega `casas-para-viver_freguesias_isolamento_2026-02.csv` e, no dicionário, encontra o título `parish_q1q2.csv`, por isso não liga um ao outro. A versão em formato de máquina não lhe diz nada.
- **Alteração**: no Dicionário, usar como título de cada secção o nome descarregado (pt e en respetivos). Na lista de descargas, mostrar pt «CSV · 1,6 MB · versão de 30 nov. 2026 · reutilização livre com atribuição (CC BY 4.0)»; en «CSV · 1.6 MB · version of 30 Nov 2026 · free to reuse with credit (CC BY 4.0)». O código de versão fica só na citação.
- **Prioridade**: should.

---

## H. Dicionário de dados

### E32. «As percentagens estão entre 0 e 1» e termos técnicos sem explicação
- **Onde**: `/dados/dicionario/`, introdução e linhas com «coorte», «sem máscara», «reponderada», «raked», «modelo com município e freguesia», «margem de incerteza de 95%». Captura: `r3/dic_d.png`.
- **Problema**: um jornalista com Excel não sabe que 0,44 quer dizer 44%, nem o que é uma coorte ou uma máscara. A tabela fica larga no telemóvel (deslizamento horizontal dentro da caixa, sem aviso).
- **Alteração**:
  - `dict.standfirst` pt: «O que quer dizer cada coluna dos ficheiros. As percentagens vêm em decimal: 0,44 quer dizer 44%. Os ficheiros usam ponto como separador decimal.»; en: «What each column in the files means. Percentages are decimals: 0.44 means 44%.»
  - Glossário curto no topo: pt «**Estimativa ajustada (_eb)**: valor da freguesia puxado para a média do município quando há poucos certificados. **_lo / _hi**: limites do intervalo onde o valor verdadeiro está com 95% de probabilidade. **Período de construção (coorte)**: a época em que a casa foi construída. **Sem máscara**: contagens publicadas mesmo quando são pequenas.»; en análogo.
  - Acima da tabela, no telemóvel: pt «Deslize a tabela para o lado para ver todas as colunas.»; en «Swipe the table sideways to see all columns.»
- **Prioridade**: could.

---

## I. Método

### E33. A página Método é técnica de ponta a ponta, e é para lá que os links «Como foi calculado» levam
- **Onde**: `/metodo/` (cerca de 20 000 px no computador). Contém «Correlação de ordens (ρ de Spearman)», «modelo beta-binomial de Bayes empírico («shrinkage»)», «√(G/(G−1))», «Envolventes fracas», «Verificação da calibração», tabelas «Escolhas em aberto». A secção final «Onde ver» lista ficheiros (`pipeline/stats.py`, `notebooks/…`) sem link. Capturas: `r3/metodo_d.png`, `r3/metodo_m.png`.
- **Problema**: o visitante que clica «Como foi calculado» quer duas ou três frases: o que se contou, em quê, e até onde confiar. Em vez disso cai numa página de investigador. Os nomes de ficheiro não abrem nada.
- **Alteração**:
  - No início de cada pergunta (Q1–Q8, em `methods.pt.md` / `methods.md`), acrescentar um parágrafo «Em resumo» em linguagem corrente. Por exemplo, para Q1, pt: «**Em resumo.** Para cada freguesia, contámos quantos certificados descrevem paredes, janelas ou telhado sem isolamento, entre os que descrevem esse elemento. Nas freguesias com poucos certificados, o valor é puxado para a média do município, para evitar extremos por acaso. As paredes têm dois valores porque um tipo de parede muito comum não diz se tem isolamento.»; en: «**In short.** For each parish we counted how many certificates describe uninsulated walls, single glazing or an uninsulated roof, out of those that describe that element. In parishes with few certificates, the value is pulled toward the municipality's average to avoid chance extremes. Walls have two values because one very common wall type doesn't say whether it is insulated.»
  - Trocar «Envolventes fracas» por pt «Paredes, janelas e telhados fracos nos invernos mais frios»; en «Weak walls, windows and roofs in the coldest winters».
  - «Onde ver»: pôr links para o repositório público, se existir. Se não existir, pt «O código e os cadernos de análise estão disponíveis a pedido»; en «Code and analysis notebooks are available on request».
  - **Option**: separar a página em «Método em resumo» (curta, com os «Em resumo» e as limitações) e «Método técnico» (o texto atual). Trade-off: muito mais legível para este visitante, mas dá duas páginas a manter.
- **Prioridade**: should.

### E34. O glossário «Palavras usadas aqui» só existe no Método
- **Onde**: `/metodo/`, «Palavras usadas aqui» (define certificado, freguesia/município/distrito, zonas climáticas, estimativa ajustada, margem de incerteza). Captura: `r3/metodo_d.png`.
- **Problema**: é o melhor texto explicativo do site e está escondido onde o visitante não chega. As páginas de mapas usam estes termos sem link para ele.
- **Alteração**: **Option**:
  (a) uma página «Glossário» própria, no menu, e um link «O que quer dizer?» junto a cada «Como ler este mapa». Ajuda quem procura um termo, mas é mais uma página;
  (b) mostrar cada termo como texto sublinhado a ponteado que abre a definição ao toque (não só ao passar o rato, ver E37). Explica no sítio onde o termo aparece, mas obriga a mexer em componentes;
  (c) manter no Método e só pôr links diretos `/metodo/#palavras` a partir das notas dos mapas. É o mais barato, mas obriga o visitante a sair da página.
- **Prioridade**: should.

---

## J. Mapas, leitor e tabelas (componentes comuns)

### E35. O leitor mostra dois números diferentes sem dizer porquê
- **Onde**: leitor de freguesia em todos os mapas feitos com certificados. Exemplo (vidro simples): «ESTIMATIVA AJUSTADA 49% · Muito provavelmente entre 34% e 65% · Média do município 37% · Portugal 44% · Nos certificados da freguesia: 65% de 17 certificados que registam janelas». Captura: `r3/home_click0.png`; texto em `r3/tables.py` (saída) e `r3/tbl_indicadores_vidro-simples.png`.
- **Problema**: o visitante vê que a sua freguesia tem 65% nos seus certificados, mas o mapa diz 49%. Pensa que o mapa está errado ou que alguém mexeu nos números. A explicação está numa nota longe do leitor. «Estimativa ajustada», em maiúsculas, soa a jargão.
- **Alteração**:
  - `map.estimated` pt: «Valor no mapa»; en: «Value on the map».
  - Acrescentar, por baixo do valor observado, quando a diferença for de 3 pontos ou mais (chave nova `map.shrunk`): pt «Com só {n} certificados, o valor da freguesia é puxado para a média do município ({mun}), para que o acaso não crie extremos.»; en «With only {n} certificates, the parish value is pulled toward the municipality average ({mun}), so chance doesn't create extremes.»
  - `map.observed` pt: «Valor real nos certificados da freguesia: {raw} {n}»; en: «Actual value in the parish's certificates: {raw} {n}».
- **Prioridade**: must.

### E36. A barra do leitor não está explicada
- **Onde**: barra horizontal no leitor, com marcas «| município ¦ Portugal» e uma faixa mais clara. Capturas: `r3/home_click0.png`, `r3/tbl_dados.png`.
- **Problema**: o visitante não sabe se a faixa clara é o intervalo, o que é a barra escura, nem qual é a escala (0–100%?). As duas marcas são quase iguais (contínua e tracejada).
- **Alteração**: pôr rótulos «0%» e «100%» nas pontas; uma legenda de uma linha por baixo, pt «Barra: valor da freguesia · faixa clara: intervalo provável · | município · ¦ Portugal»; en «Bar: parish value · light band: likely range · | municipality · ¦ Portugal». **Option**: tirar a barra e deixar só o texto, que já diz tudo. Trade-off: menos peso visual contra perder a comparação rápida.
- **Prioridade**: should.

### E37. A explicação do intervalo só aparece ao passar o rato
- **Onde**: «Muito provavelmente entre 54% e 64%» sublinhado a ponteado; o `title` diz «Margem de incerteza de 95%…» (`map.ci.help`). Captura: `r3/home_click0.png`.
- **Problema**: no telemóvel não há rato, e o sublinhado não faz nada ao toque. O visitante não sabe porque é que há um intervalo. No modo «Face à idade», quando o intervalo atravessa o zero («entre -9 p.p. e +10 p.p.»), não se diz que isso quer dizer «não se distingue do esperado».
- **Alteração**: mostrar a explicação como texto pequeno sempre visível, por baixo do intervalo: pt «Com {n} certificados, o valor verdadeiro está muito provavelmente neste intervalo.»; en «With {n} certificates, the true value very probably lies in this range.» Quando o intervalo de uma diferença inclui zero: pt «Pode não haver diferença face ao esperado.»; en «There may be no difference from what age predicts.»
- **Prioridade**: should.

### E38. Uma linha da tabela não leva à freguesia no mapa
- **Onde**: «Procure a sua freguesia na tabela» → pesquisa → linha (ex.: «Arroios · Lisboa · 75%»). Ao clicar na linha, nada acontece; o leitor continua «Toque ou clique…». Captura: `r3/search.png`.
- **Problema**: o visitante encontrou a sua freguesia e quer vê-la no mapa e comparar com os vizinhos. A tabela e o mapa não estão ligados. Para quem procura a sua freguesia (o uso mais provável do site), é o caminho principal.
- **Alteração**: tornar o nome da freguesia na tabela um botão que a seleciona no mapa (destaca, aproxima e preenche o leitor) e desliza até ao mapa. **Option**: em alternativa, pôr uma caixa de pesquisa «Procurar a minha freguesia» por cima do mapa, com sugestões. Trade-off: é o mais direto para o residente, mas obriga a um componente novo.
- **Prioridade**: should.

### E39. Coluna «Observado» e «poucos dados» na tabela
- **Onde**: cabeçalhos «Vidro simples, estimativa ajustada · Observado · Certificados»; linhas com «poucos dados» e a coluna «Observado» vazia. Na página do clima, «Certificados» são só os avaliáveis. Captura: `r3/home_click.png`.
- **Problema**: «Observado» não diz «observado onde». O vazio ao lado de «poucos dados» parece um erro (o valor existe). Na página do clima, a coluna «Certificados» mostra números diferentes do total da freguesia sem dizer porquê.
- **Alteração**: `fig.table.estimated` pt «{name}, valor no mapa»; `fig.table.observed` pt «Valor real nos certificados»; en «Actual value in certificates». Mostrar o valor observado mesmo com poucos dados, em cinzento. `fig.table.thin` pt «poucos certificados para o mapa»; en «too few certificates to map». Cabeçalho `ind.heat_risk.ncol` pt «Certificados avaliáveis»; en «Assessable certificates».
- **Prioridade**: could.

### E40. Ao aproximar Lisboa ou Porto, o mapa não tem nomes e as formas são grosseiras
- **Onde**: botão «Lisboa». Captura: `r3/lisboa.png` (formas com linhas retas e só o rótulo «Lisboa»).
- **Problema**: o residente de Lisboa não reconhece a sua freguesia: não há nomes de freguesias nem de municípios, e os limites simplificados não lembram o desenho real. Tem de tocar em cada forma.
- **Alteração**: nos níveis de aproximação, mostrar nomes de municípios (e de freguesias quando cabem), e usar uma geometria menos simplificada para esses níveis. Se não for possível, uma nota pt «Limites simplificados; toque numa freguesia para ver o nome.»; en «Simplified boundaries; tap a parish to see its name.»
- **Prioridade**: could.

### E41. No telemóvel, a caixa da Madeira fica cortada à esquerda
- **Onde**: página «Vidro simples» no telemóvel, caixa «Madeira» no canto inferior esquerdo, cortada pela margem do ecrã. Captura: `r3/indicadores_vidro-simples_m.png`.
- **Problema**: parte da ilha e o contorno da caixa não se veem.
- **Alteração**: dar à caixa uma margem interior mínima igual à do texto (16 px) em ecrãs estreitos.
- **Prioridade**: could.

### E42. Erro de concordância: «Só 1 certificados»
- **Onde**: leitor, `ind.*.thin` («Só 1 certificados das zonas I2 e I3: poucos para dar um valor fiável»). Saída do teste em `r3/selclick.py` (clima, São Luís).
- **Alteração**: tratar o singular: pt «Só 1 certificado …»; en «Only 1 certificate …». Aplicar a todas as chaves `.thin` e a «de {n} certificados» quando n = 1.
- **Prioridade**: could.

---

## K. Textos em inglês

### E43. Termos portugueses sem explicação e incoerências no inglês
- **Onde**: `/en/…`: «parish», «district», «municipality» sem explicar; botão «Lisbon» e rótulo do mapa «Lisboa» (`r3/en_d.png`); «Allowing for age»; «assessable»; «tenth 9»; «fifth of parishes»; «€14,000» sem «a year».
- **Problema**: um leitor inglês não sabe o tamanho de uma freguesia nem de um distrito. A mesma cidade aparece com dois nomes no mesmo ecrã.
- **Alteração**:
  - Juntar ao bloco E1, em inglês: «Parishes (*freguesias*) are Portugal's smallest local authorities, about 2,900 on the mainland and Madeira; they group into 289 municipalities and, on the mainland, 18 districts.»
  - Usar o mesmo nome no botão e no rótulo do mapa: «Lisbon» nos dois (e «Oporto» ou «Porto» nos dois, à escolha). **Option**: «Lisbon/Porto» (forma inglesa corrente) ou «Lisboa/Porto» nos dois sítios (coerente com os nomes nas tabelas).
  - Aplicar ao inglês as versões en dadas em E17, E21, E22, E25, E26.
- **Prioridade**: should.

---

## L. Acessibilidade e controlos

### E44. O botão de tema tem três estados e o primeiro clique parece não fazer nada
- **Onde**: botão ◑ no cabeçalho. Estado inicial «Tema: sistema. Mudar para tema claro». Num sistema claro, o primeiro clique passa para «claro» e não muda nada no ecrã. Só o segundo clique escurece. Capturas: `r3/dark.png` (depois de 1 clique, igual), `r3/dark2.png` (depois de 2).
- **Problema**: o visitante clica, nada muda, e conclui que o botão não funciona. O ícone sem texto também não diz para que serve.
- **Alteração**: alternar só entre claro e escuro, partindo do tema atual do sistema (o primeiro clique muda sempre o aspeto). Juntar um rótulo visível no computador: pt «Escuro»/«Claro»; en «Dark»/«Light». **Option**: manter os três estados mas mostrar um pequeno menu «Sistema · Claro · Escuro». Trade-off: dá mais controlo, mas é mais um menu.
- **Prioridade**: could.

### E45. Os botões de aproximar tapam parte do mapa no telemóvel
- **Onde**: botões +, −, ⌂ no canto superior direito do mapa no telemóvel; tapam freguesias de Trás-os-Montes. Captura: `r3/m_home_tap.png`.
- **Problema**: as freguesias por baixo dos botões não se podem tocar, e os botões parecem fazer parte do mapa.
- **Alteração**: no telemóvel, pôr os botões numa fila por baixo do mapa, ou fora da área do desenho, com o mapa recuado à direita.
- **Prioridade**: could.

---

Fontes consultadas para E8:
- [Lei n.º 25-A/2025 (Diário da República)](https://diariodarepublica.pt/dr/detalhe/lei/25-a-2025-910933580)
- [Parlamento aprova reposição de 302 freguesias (DN)](https://www.dn.pt/pol%C3%ADtica/il-sozinha-no-voto-contra-a-reposi%C3%A7%C3%A3o-de-freguesias)
- [PR aprova reposição de freguesias – mas eleições travam alterações (idealista)](https://www.idealista.pt/news/imobiliario/habitacao/2025/03/13/68653-pr-aprova-reposicao-de-freguesias-mas-eleicoes-travam-alteracoes)
