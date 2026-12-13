# Como o atlas responde às suas perguntas

Esta página descreve o método usado para responder a cada pergunta do atlas. A tabela indica em que parte do atlas cada pergunta é tratada.

| Pergunta | Onde está no atlas |
|---|---|
| [Onde estão as casas mal isoladas?](#q1) · [Quanto explica a idade das casas?](#q2) | [As casas](../as-casas/) (e as páginas das [paredes](../as-casas/paredes/), do [vidro simples](../as-casas/vidro-simples/) e das [coberturas](../as-casas/coberturas/)) |
| [Classes energéticas](#classes) | [As casas: classes energéticas](../as-casas/classes-energeticas/) |
| [Arrendatários, rendas e preços](#rented) | [Os rendimentos: arrendamento](../rendimentos/arrendamento/) |
| [As pessoas: rendimento, idade e óbitos](#people) | [As pessoas](../as-pessoas/) · [Os rendimentos](../rendimentos/) · O clima (óbitos no inverno; em breve) |
| [Até onde se pode confiar nos certificados?](#q3) | [O que os dados veem](../dados/) |

Cada secção abre com um resumo em linguagem corrente. Seguem-se o que se mede, a forma de cálculo e a razão de ter sido escolhida, e as limitações da resposta. Os outros métodos que se podiam ter usado estão reunidos em quadros recolhidos, com o título «Alternativas consideradas», que indicam também qual foi seguido.

Cada alternativa tem um de três estados:

- **em aberto**: a escolha ainda pode mudar; os valores publicados usam o método descrito;
- **mantida como verificação**: a alternativa é calculada e publicada ao lado do resultado principal;
- **posta de parte**: foi considerada e não é usada; indica-se a razão.

Todos os números são da versão de {built}. Os ficheiros de código estão listados, com ligações, no fim da página. Os termos usados no atlas estão explicados no glossário.

> **Termos usados nesta página**
> - **Certificado**: certificado energético de uma casa ou de um edifício inteiro, emitido no âmbito do Sistema de Certificação Energética (SCE), gerido pela ADENE. Nesta página, «casas» designa sempre casas *certificadas*, e as contagens são de certificados. A exceção são as **casas habitadas** ([idade das casas](#q2), passo 8), que são os alojamentos de residência habitual dos Censos.
> - **Freguesia, município, distrito**: os três níveis administrativos usados. O atlas abrange as 2936 freguesias de Portugal continental e da Madeira (limites de 2013), distribuídas por 289 municípios (278 no continente e 11 na Madeira). O continente tem 18 distritos; a Madeira e o Porto Santo contam como mais dois.
> - **Percentagem**: entre os certificados de uma freguesia que descrevem um elemento (por exemplo, as janelas), o número em cada 100 que tem uma dada característica (por exemplo, vidro simples).
> - **Estimativa ajustada**: percentagem de uma freguesia corrigida para reduzir o efeito do acaso. Nas freguesias com poucos certificados, a percentagem é aproximada da do município, para que o acaso não produza valores extremos (ver «Freguesias pequenas», abaixo).
> - **Margem de incerteza (intervalo de 95%)**: intervalo que, dado o número de certificados, contém muito provavelmente o valor verdadeiro.
> - **Correlação de ordens (ρ de Spearman)**: medida, de −1 a +1, da concordância entre duas ordenações de freguesias. O valor 0 indica ausência de relação; ±0,5 indica uma relação clara, mas longe de perfeita.

---

## Antes das perguntas: aquilo em que todas as respostas assentam

### Os dados

- **Certificados energéticos.** 1 711 592 certificados de habitação válidos (dados de fevereiro de 2026). Cada certificado descreve uma casa, ou um edifício inteiro, no estado em que o perito a encontrou: as paredes, a cobertura e as janelas, o período de construção e a zona climática.

  Só existem certificados de casas que foram vendidas, arrendadas, construídas ou renovadas, ou que o proprietário decidiu certificar por iniciativa própria. **Os certificados não são um recenseamento das casas.** A secção [«Até onde se pode confiar nos certificados?»](#q3) mede que parte do parque habitacional abrangem.
- **Censos 2021 (INE, subsecções estatísticas).** Para cada pequena área: alojamentos, residentes, idades e edifícios por período de construção.
- **Quadros do INE.** Rendimento médio por contribuinte (2021 e 2024).
- **Estatísticas mensais de certificados (ADENE).** Número de certificados emitidos por mês, município e classe energética, entre 2014 e 2026. São usadas apenas nas classes energéticas e na secção [«Até onde se pode confiar nos certificados?»](#q3).

### De um certificado a uma freguesia

No ficheiro de certificados, a freguesia está escrita em texto livre. Esse texto é associado à lista oficial de freguesias de 2013 de Portugal continental e da Madeira (2936 freguesias; não há certificados publicados para os Açores). Os critérios de associação aplicam-se por esta ordem, com a parte dos certificados associada por cada um:

1. uma tabela, feita à mão, de nomes antigos ou variantes (1,1% dos certificados);
2. o nome exato (93%);
3. o nome de uma das freguesias agregadas numa união de freguesias em 2013 (1,2%);
4. o início de um nome mais longo (menos de 0,1%);
5. uma lista de várias freguesias antigas que pertencem todas à mesma união (4,2%);
6. uma grafia aproximada (0,3%).

Ficam associados 99,8% dos certificados. Os restantes 2886 entram nos valores dos municípios e do país, mas não nos das freguesias.

Os limites das freguesias são os de 2013, que são os da geografia dos Censos (BGRI 2021). As freguesias repostas pela Lei n.º 25-A/2025, com efeitos a partir da instalação dos órgãos eleitos nas autárquicas de 2025, aparecem dentro das uniões de que faziam parte, porque as contagens e os limites dos Censos em que o atlas assenta seguem o mapa de 2013.

### O que conta como elemento «fraco»

Cada certificado recebe **uma classe por elemento**: a da parede, cobertura ou janela principal, isto é, do tipo que ocupa a maior área. Conta a área de cada tipo de elemento registada no ficheiro, e não a perda de calor. Em caso de empate, fica a classe pior, para que nenhum certificado conte como melhor do que os seus dados mostram.

As paredes e as coberturas são lidas **como o certificado as lê**: o isolamento que o perito não conseguiu documentar conta como inexistente, tal como no cálculo do próprio certificado (Manual SCE, Despacho 6476-H/2021, §7–8 e Tabelas 25–26, onde as paredes e coberturas por defeito são todas sem isolamento).

| Elemento | Fraco quando | Nota |
|---|---|---|
| Paredes | sem isolamento no certificado | A parede está registada sem isolamento ou é do **tipo de parede por defeito**, «simples ou dupla rebocada, posterior a 1960». Este tipo é uma linha da tabela de valores por defeito do manual (Tabela 25, U = 0,96–2,20 W/m²·°C, todas sem isolamento) e aplica-se às paredes cuja constituição e isolamento o perito não consegue apurar. É a parede principal de 55% dos certificados. O atlas mostrava antes as paredes como um intervalo entre duas leituras, com este tipo contado como isolado ou como sem isolamento. Passou a usar a leitura do próprio certificado e apresenta à parte uma estimativa de quantas destas paredes não têm de facto isolamento ([«Onde estão as casas mal isoladas?»](#q1)). |
| Janelas | vidro simples | 23% dos certificados não descrevem as janelas. Estes certificados concentram-se nos emitidos em 2016–17 (só 43% descrevem as janelas, contra 84% nos posteriores; a data de emissão é aproximada pelo número do certificado) e nas casas construídas antes de 1961. Todas as casas têm janelas, por isso trata-se de falhas do ficheiro. |
| Cobertura | sem isolamento no certificado | Só 31% dos certificados descrevem a cobertura. Num apartamento a meio do prédio, a cobertura não faz parte da casa, mas também só cerca de metade dos certificados de moradias descreve a cobertura, qualquer que seja a data de emissão; o ficheiro não permite saber porquê. Uma cobertura em falta é uma falha do ficheiro, não uma casa sem telhado. |

Cada percentagem conta apenas os certificados que descrevem o elemento em causa. Por exemplo, a percentagem de vidro simples é calculada sobre os certificados que descrevem as janelas, e não sobre todos os certificados.

Os pavimentos, a ventilação e a estanquidade ao ar, e as pontes térmicas também aumentam as necessidades de aquecimento de uma casa; nas casas antigas, tanto como qualquer um dos três elementos acima. O atlas não os cartografa. Os pavimentos constam do ficheiro dos certificados e poderiam ser acrescentados da mesma forma que as coberturas.

### Freguesias pequenas: estimativas ajustadas e margens de incerteza

Numa freguesia com 20 certificados, a percentagem observada é muito instável: o valor verdadeiro pode estar cerca de 20 pontos acima ou abaixo, o suficiente para a fazer mudar duas classes de cor no mapa. Por isso, os mapas feitos a partir de certificados mostram uma **estimativa ajustada** em vez da percentagem observada.

A estimativa ajustada é uma média ponderada da percentagem da freguesia e da percentagem do seu município. A do município pesa o equivalente a cerca de 15 a 25 certificados adicionais. Assim, uma freguesia com 20 certificados fica mais ou menos a meio caminho entre a sua percentagem e a do município, enquanto uma freguesia com 2000 certificados muda cerca de 1%. Em termos técnicos, trata-se de um modelo beta-binomial de Bayes empírico («shrinkage»).

Os mapas que não são feitos a partir das percentagens de certificados (o da cobertura, isto é, de certificados por casa) não são ajustados.

**Pormenores.**

- **Municípios pequenos.** Num município com menos de 3 freguesias com dados para o mapa, a percentagem do município seria quase só a da própria freguesia, e o ajuste não teria efeito. Nesses casos, as freguesias são aproximadas da percentagem do **distrito**. O Porto Santo, um distrito com uma só freguesia, usa a da Madeira.
- **Margem de incerteza.** Cada estimativa tem um intervalo de 95%, que tem em conta três fontes de incerteza: o número de certificados da freguesia, a força do ajuste e a própria percentagem do município.
- **Verificação da calibração.** Geraram-se percentagens simuladas a partir do modelo estimado, com as dimensões reais das freguesias e a estrutura real dos municípios, e aplicou-se o método a esses dados. Os intervalos de 95% continham o valor verdadeiro em 95% dos casos. Quando as percentagens são em geral baixas, continham-no em 94,5% dos casos, e em 93,5% quando a percentagem verdadeira é inferior a 3%. Os municípios pequenos têm poucas freguesias para que esta verificação seja conclusiva: 6 freguesias, com 97% num cenário e 87% no outro.
- **Regra de apresentação.** O atlas mostra a estimativa ajustada a partir de 15 certificados, acompanhada da percentagem observada. A percentagem observada, por si só, considera-se utilizável a partir de 30 certificados.

::: details Alternativas consideradas: escolhas em aberto nas estimativas ajustadas

| Pergunta | Método seguido | Alternativas |
|---|---|---|
| **A. Os certificados da própria freguesia devem contar no valor de referência para o qual ela é aproximada?** *Em aberto.* | Sim, a freguesia é incluída. Quando uma freguesia reúne a maior parte dos certificados de um município, o seu valor de referência é sobretudo a sua própria percentagem. | **Excluir a freguesia**: o valor de referência passa a ser a percentagem do município sem essa freguesia (nos municípios com 3 ou mais freguesias). Os valores mudam pouco: 0,04 pontos na mediana e, no máximo, cerca de 2 pontos no mapa do vidro. As maiores mudanças dão-se em freguesias médias que reúnem metade ou mais dos certificados de um município pequeno. As freguesias pequenas vizinhas de uma freguesia dominante quase não mudam, porque, mesmo sem elas, o valor de referência continua a ser sobretudo o da freguesia dominante. |
| **B. Quanta incerteza se atribui à percentagem do município?** *Em aberto.* | A percentagem do município é recalculada muitas vezes a partir das suas freguesias, sorteadas de novo em cada repetição. Com poucas freguesias, este procedimento faz a percentagem parecer menos incerta do que é: com 3 freguesias, cerca de um quinto menos. Por isso, a dispersão é multiplicada por √(G/(G−1)), em que G é o número de freguesias com dados no município (ou no distrito, quando é esse o valor de referência). A correção só alarga os intervalos nos municípios com poucas freguesias e tem pouco efeito nos mapas. | Retirar esta correção e aceitar intervalos um pouco mais estreitos nos municípios com poucas freguesias. |
| **C. Com que frequência se testa o método?** *Em aberto.* | Uma verificação da calibração, para o vidro simples. | **Uma verificação por cada mapa** feito a partir de certificados: paredes, coberturas e elemento fraco. Esta verificação mostra que os intervalos são fiáveis *se o modelo estiver certo*; não pode mostrar que o modelo está errado para um indicador. |

:::

---

## Onde estão as casas mal isoladas? {#q1}

**Em resumo.** Em cada freguesia, contou-se, entre os certificados que descrevem cada elemento, quantos registam paredes sem isolamento, vidro simples ou cobertura sem isolamento. Nas freguesias com poucos certificados, o valor é aproximado do valor do município, para evitar extremos devidos ao acaso. Uma parede conta como sem isolamento quando o certificado não lhe atribui isolamento, como no cálculo do próprio certificado. Uma estimativa à parte indica quantas paredes não têm de facto isolamento.

**O que se mede.** Quatro percentagens de certificados, por freguesia:

- paredes sem isolamento no certificado;
- vidro simples;
- cobertura sem isolamento;
- pelo menos um elemento fraco.

**Como se calcula.**

1. Cada percentagem conta apenas os certificados que descrevem o elemento.
2. Os mapas mostram a estimativa ajustada com a sua margem de incerteza (intervalo de 95%). A percentagem observada de cada freguesia consta dos dados para descarregar e considera-se fiável a partir de 30 certificados.
3. Valores nacionais:
   - vidro simples: 44%;
   - coberturas sem isolamento: 62%;
   - paredes sem isolamento no certificado: 75,2% (20,5% registadas sem isolamento e 54,7% do tipo por defeito);
   - pelo menos um elemento fraco: 77% (55% se se contarem só as paredes registadas sem isolamento).
4. **Uma classe por certificado, a do tipo de elemento com maior área.** Para o vidro simples calcularam-se duas outras leituras: ponderada pela área (44,4%, o mesmo valor) e «pelo menos uma janela de vidro simples» (46,8%). Estas leituras não foram calculadas para as paredes nem para as coberturas.
5. **As janelas em falta não são preenchidas.** Preenchê-las a partir de certificados da mesma freguesia, do mesmo período de construção e do mesmo intervalo de datas de emissão altera o vidro simples em 0,3 pontos (44,7% contra 44,4%).
6. **Quantas paredes do tipo por defeito não têm de facto isolamento?** O ficheiro não o indica parede a parede, mas os outros elementos das mesmas casas permitem estimá-lo. Em todos os períodos anteriores a 1991, as casas com parede do tipo por defeito têm vidro simples e cobertura sem isolamento com a mesma frequência que as casas com parede registada sem isolamento, e com muito maior frequência do que as casas com paredes isoladas. Por exemplo, em 1981–90 têm 75% de vidro simples e 93% de coberturas sem isolamento, contra 76% e 92% nas casas com paredes registadas sem isolamento e 34% e 36% nas casas com paredes isoladas (ver `figures/q1_wall_default_evidence.csv`). Antes de 1991 não havia regras térmicas. Daqui resultam dois valores:
   - se as paredes do tipo por defeito contarem como sem isolamento apenas antes de 1991, 49% das paredes não têm de facto isolamento;
   - se contarem como sem isolamento até 2005, a percentagem sobe para 72% (as casas de 1991–2005 assemelham-se às casas sem isolamento nas janelas, mas não nas coberturas).

   Entre cerca de metade e três quartos das paredes não têm, portanto, isolamento. Os 75% do certificado ficam perto do limite superior deste intervalo. O cálculo pressupõe que os certificados emitidos antes de julho de 2021, ao abrigo de manuais anteriores, usavam o tipo por defeito da mesma forma; esses manuais não estão disponíveis.
7. **Madeira.** Os peritos da Madeira quase não usam o tipo de parede por defeito (7% das paredes da região, contra 55% no país); em 1961–2005 registam explicitamente 88% das paredes como sem isolamento. Com a leitura do certificado, as paredes da Madeira (80% sem isolamento) são comparáveis às do continente, e o atlas deixou de as assinalar.
8. **Tipos de parede incoerentes com o período de construção.** Em 29 512 certificados (1,7%), a parede principal está descrita como «anterior a 1960» numa casa construída depois, ou como «posterior a 1960» numa casa construída antes. Em 1946–1960, o tipo «posterior a 1960» representa 13%. Como ambos os tipos são sem isolamento, a classe da parede não muda.

::: details Alternativas consideradas

| Método seguido | Alternativas |
|---|---|
| Classe do elemento com maior área | Para o vidro simples: percentagem ponderada pela área, e «pelo menos uma janela de vidro simples». *Mantidas como verificação.* |
| Janelas em falta deixadas de fora | Janelas em falta preenchidas por freguesia × período (publicado numa coluna à parte). *Mantida como verificação.* |

:::

**Limitações.**

- Os dados são certificados, não casas.
- A cobertura só está descrita em um terço dos certificados, e só em cerca de metade dos certificados de moradias.
- Os certificados sem janelas têm também paredes piores do que os outros certificados da mesma idade (em 1961–2005, 16–34% sem isolamento, contra 12–19%). Se também as janelas forem piores, a percentagem de vidro simples está subestimada. Preencher as janelas em falta altera o valor em 0,3 pontos, mas pressupõe que são semelhantes às descritas.
- «Fraco» é uma classificação de sim ou não. Uma parede sem isolamento pode perder duas ou três vezes mais calor do que outra parede sem isolamento, e o vidro simples perde cerca do dobro do vidro duplo; os tipos registados não indicam os coeficientes U.
- «Pelo menos um elemento fraco» só pode contar os elementos descritos. Onde faltam coberturas ou janelas, é um valor mínimo.

---

## Quanto explica a idade das casas? {#q2}

**Em resumo.** As casas antigas foram construídas sem isolamento, pelo que cada mapa reflete, em parte, apenas a idade das casas. Calculou-se o valor que cada freguesia teria se as suas casas, período a período, fossem como a média do país, e cartografou-se a diferença (vista «face à idade»). A idade explica a maior parte das diferenças entre freguesias, mas não todas: dentro do mesmo período de construção, as freguesias diferem mais do que o acaso explicaria.

**O que se mede.** Como as casas antigas foram construídas sem isolamento, um mapa de elementos fracos é, em parte, um mapa da idade das casas. A secção [«Quanto explica a idade das casas?»](#q2) avalia quanto resta depois de descontada a idade, e onde há casas antigas melhoradas ou casas recentes com elementos fracos.

**Como se calcula.**

1. **Taxas por período de construção**, a nível nacional. O vidro simples situa-se entre 63% e 72% em todos os períodos anteriores a 1981, e em 3% depois de 2006.
2. **Diferenças entre freguesias dentro de cada período**, comparadas com as que o acaso produziria. Dentro de um mesmo período, as diferenças entre freguesias são 1,5 a 3 vezes maiores do que as que resultariam apenas do acaso.
3. **Valor esperado e valor observado.** A percentagem esperada de uma freguesia é a que ela teria se cada casa tivesse a taxa nacional do seu período de construção.
   - A composição por idades explica 63% das diferenças entre freguesias no vidro e 78% nas coberturas.
   - O resto (observado menos esperado) é a parte que a idade não explica. Também este valor é ajustado, neste caso na direção do valor esperado. O atlas apresenta-o na vista **«face à idade»** dos mapas de paredes, janelas e coberturas.
4. **Um modelo que separa as diferenças entre municípios das diferenças entre freguesias.** Trata-se de uma versão simplificada do modelo habitual para este fim (um modelo logístico «misto»), verificada por simulação. O modelo tem também em conta o tipo de edifício (moradia ou apartamento).
   - Em duas freguesias com a mesma composição por idades e tipos de edifício, as chances de vidro simples na pior são tipicamente 1,6 vezes as da melhor (1,4 vezes se estiverem no mesmo município).
   - Para uma percentagem próxima de 45%, chances 1,6 vezes maiores correspondem aproximadamente a 45% contra 57%.
   - Na simulação, os intervalos de 95% continham o valor verdadeiro em cerca de 93% dos casos.
5. **Casas antigas melhoradas e casas recentes com elementos fracos.** Calculam-se três percentagens em cada caso.
   - Nos certificados de casas anteriores a 1961: vidro duplo ou triplo 36%, paredes com isolamento declarado 9%, cobertura isolada 21%. Como estas casas foram construídas sem isolamento, trata-se de renovações.
   - Nos certificados de casas posteriores a 1990: vidro simples 23%, paredes declaradamente sem isolamento 19%, cobertura sem isolamento 46%.
   - O tipo de parede por defeito fica excluído em ambos os casos.
6. **Os grupos de idade são adequados?** Os grupos acompanham as mudanças da regulamentação térmica, e não os métodos construtivos: antes de 1961; 1961–1990 (sem regras térmicas); 1991–2005 (primeiro regulamento, RCCTE, Decreto-Lei n.º 40/90); 2006–2013 (RCCTE 2006); 2014 em diante (REH 2013 e as regras de 2021). O próprio regulamento trata de forma diferente os edifícios anteriores a 1960, os de 1960–1990 e os posteriores a 1990 (Portaria 349-B/2013, Tabela I.04). O período «após 2006» dos certificados não tem fim (vai de 2006 até hoje) e fica de fora.
   - Os cinco grupos explicam 79% das diferenças entre períodos no vidro e 97% nas coberturas.
   - As paredes não permitem testá-los, porque os próprios tipos de parede estão divididos por idade.
   - Entre as paredes com tipo explícito, a parte das isoladas passa de 20% em 1981–90 para 31% em 1991–95, 45% em 1996–2000 e 68% em 2001–05: o primeiro regulamento marca uma quebra. O vidro simples também muda dentro de 1991–2005 (67% em 1991–95, 15% em 2001–05).
   - Estes grupos substituem os anteriores (alvenaria antes de 1960, estrutura de betão em 1961–80, parede dupla em 1981–2005, depois de 2005), que explicavam 60% e 90%. «Parede dupla» designava um método construtivo que atravessa a quebra de 1990.
7. **Reponderação pelo parque dos Censos.** Os certificados sobrerrepresentam as casas recentes. Por isso, a taxa de cada freguesia em cada período é reponderada pelo número de edifícios que os Censos contam em cada um dos seus cinco períodos. Quando a freguesia tem poucos certificados num período, usa-se a taxa do município ou do distrito.
   - Os certificados do período «após 2006» são repartidos pelos períodos dos Censos 2001–2010 e 2011–2021 e pelo período posterior aos Censos, na proporção dos certificados do seu município em 2006–2010, 2011–2013, 2014–2020 e «após 2021» (`pipeline/census.py`, `band_weights`). Antes, eram todos atribuídos a 2001–2010.
   - Nos certificados de casas construídas antes dos Censos que descrevem as janelas e o período de construção, o vidro simples é 48% (44% em todos os certificados que descrevem as janelas).
   - Reponderado pela idade do parque dos Censos, passa a 57%: 56,9% com pesos por edifício e 56,5% com pesos por alojamento.
   - Da diferença face aos 44% nacionais, 3,5 pontos devem-se à exclusão das casas posteriores aos Censos, 9,0 aos períodos que são mais ou menos certificados, e 0,4 ao facto de se contarem edifícios em vez de alojamentos.
8. **Casas, não certificados.** «2,3 milhões de casas» é mais fácil de entender do que uma percentagem de certificados. Por isso, o atlas conta também as **casas habitadas**: os alojamentos de residência habitual dos Censos, isto é, os alojamentos familiares clássicos onde alguém vive habitualmente (4 057 507 em 2021). Ficam de fora os alojamentos vagos e os de uso secundário, onde ninguém vive.
   - As casas habitadas de cada pequena área dos Censos são repartidas pelos períodos de construção dos seus edifícios, e a cada período aplica-se a taxa da freguesia (passo 7). O cálculo pressupõe que as casas se distribuem por igual pelos edifícios de uma pequena área, o que é uma aproximação.
   - Número de casas com o elemento fraco = percentagem reponderada × casas habitadas da freguesia. O número de uma freguesia é publicado quando a sua percentagem reponderada o é, ou seja, quando pelo menos 80% das casas estão em períodos com taxa e há pelo menos 30 certificados que descrevem o elemento. Os números dos municípios e o nacional são somas dos números das freguesias, pelo que são coerentes entre si.
   - A nível nacional: vidro simples em cerca de 2,29 milhões de casas habitadas (56%; intervalo de 95% de 2,22 a 2,35 milhões); paredes entre 1,14 milhões (registadas sem isolamento) e 3,52 milhões (sem isolamento no certificado); coberturas sem isolamento em 3,20 milhões (79%); pelo menos um elemento fraco em 3,61 milhões (89%). Estas percentagens são mais altas do que as dos certificados porque o parque dos Censos é mais antigo do que as casas certificadas.
   - Intervalos. No país, os municípios são reamostrados 1000 vezes (*bootstrap* por grupos); cada reamostra dá uma percentagem de casas com o elemento fraco, que se aplica a todas as casas habitadas. Na freguesia, usa-se o intervalo de 95% da estimativa ajustada, deslocado pela reponderação (percentagem reponderada menos estimativa ajustada) e multiplicado pelas casas habitadas da freguesia. No município, procede-se da mesma forma com o intervalo simples (de Wilson) dos seus certificados. Os intervalos das freguesias e dos municípios são aproximados.
   - Limitações. As casas construídas depois dos Censos de 2021 não são contadas. Muitos certificados não descrevem as janelas nem a cobertura, pelo que cada taxa usa apenas os certificados que descrevem o elemento. Nas coberturas, a taxa dos certificados que descrevem a cobertura é aplicada a todas as casas; o número deve ler-se como casas em edifícios com a cobertura sem isolamento, já que um apartamento a meio do prédio não fica por baixo dela.
9. **Moradias ou apartamentos?** As obras nas paredes e na cobertura de um prédio com várias casas exigem o acordo do condomínio; as janelas são, em geral, decisão de cada proprietário.
   - O ficheiro indica se foi certificado um edifício inteiro (Edifício, 31%) ou uma fração em propriedade horizontal (Fração, 69%). Uma fração é quase sempre um apartamento, mas nem sempre: 12% dos certificados de frações são de edifícios com 1–2 pisos, possivelmente moradias. A leitura estrita conta apenas as frações em edifícios com 3 ou mais pisos; as duas leituras dão percentagens quase iguais.
   - A parte de frações aumenta com o período de construção: 46–55% dos certificados antes de 1961, 75% em 1981–1990. Em 1961–1990, moradias e apartamentos têm um elemento fraco com a mesma frequência (97%), pelo que o pico de 1961–1990 não se deve aos apartamentos. Antes de 1961, as moradias estão pior (96% contra 90%). Ver `figures/q2_type_period.csv`, com intervalos de Wilson.
   - Casas. Em cada freguesia, as células período × tipo são ajustadas (por ajustamento proporcional iterativo, como na versão ajustada à dimensão dos edifícios) às casas habitadas por período e às casas em edifícios com 1–2 e com 3 ou mais alojamentos. Os Censos contam *edifícios* por dimensão, não casas, por isso o número de casas em edifícios com 3 ou mais alojamentos é um intervalo: todos os alojamentos familiares clássicos menos os dos edifícios com 1–2 alojamentos, que têm entre 1 e 2 alojamentos cada (e os edifícios com 3 ou mais têm pelo menos 3). A nível nacional, são 32% a 49% das casas habitadas; supõe-se a mesma ocupação nos dois tipos de edifício. Os quadros publicados pelo INE consultados até agora não dão este total, pelo que não foi possível compará-lo.
   - Resultado: das 3,61 milhões de casas habitadas com um elemento fraco, entre 32% e 49% (1,17 a 1,77 milhões) estão em edifícios com 3 ou mais casas. A repartição é a mesma nas janelas (32–48%) e nas paredes ou na cobertura (32–49%). As percentagens por freguesia estão nas colunas `share_weak_multi_lo`/`_hi`.

::: details Alternativas consideradas

| | Método seguido | Alternativas |
|---|---|---|
| Modelo do passo 4 | Versão simplificada, estimada pelo método dos momentos e verificada por simulação (cerca de 93%) | (1) O modelo misto completo. *Posto de parte por agora;* a versão simplificada é verificada por simulação. (2) **Quase-verosimilhança penalizada**: a estimativa atual repetida 3 a 5 vezes sobre dados ajustados. Deverá reduzir a subestimação que ainda resta das diferenças entre municípios, mas exigiria uma verificação por simulação própria. Alteraria os efeitos por freguesia nos dados para descarregar e as razões de chances citadas acima; nenhum texto do atlas as cita. *Em aberto.* |
| Pesos dos Censos | Edifícios por período, para os valores das freguesias e para a versão também ajustada à dimensão dos edifícios. Os pesos por alojamento só se calculam a nível nacional. | **Alojamentos por período em todos os níveis.** Os alojamentos de cada pequena área são repartidos pelos períodos dos seus edifícios. Isto elimina a ressalva «edifícios, não alojamentos», mas é também uma aproximação: supõe que os alojamentos se repartem por igual pelos edifícios de uma pequena área. A fonte exata, um quadro do INE de alojamentos por período de construção do edifício, não está disponível. A nível nacional, a diferença é de 0,3 pontos; em freguesias de prédios pode ser maior. *Em aberto.* |

:::

**Limitações.**

- Os tipos de parede dependem em parte da idade, pelo que as paredes não são um bom teste de quanto a idade explica.
- As percentagens de renovação são limites superiores, porque as casas antigas cujos certificados descrevem as janelas ou a cobertura podem ser precisamente as renovadas.

---

## Até onde se pode confiar nos certificados? {#q3}

**Em resumo.** Comparou-se, freguesia a freguesia, o número de certificados com o número de casas dos Censos, e a idade das casas certificadas com a de todas as casas. Os certificados abrangem cerca de um quarto das casas, mais nas zonas com mais arrendamento, mais construção recente e rendimentos mais altos, e sobrerrepresentam as casas recentes. Por isso, os números do atlas tendem a ser otimistas.

**O que se mede.** **Certificados por casa** (cobertura) = certificados válidos ÷ alojamentos familiares (Censos 2021), por freguesia. Os certificados de casas construídas depois dos Censos não entram na contagem.

- No país: 28% dos alojamentos familiares, ou 40% se a divisão for feita apenas pelos alojamentos de residência habitual.
- Na freguesia mediana: 15%.

**Como se calcula.**

1. **Fatores associados ao número de certificados por casa.** O número de certificados por casa é comparado com o rendimento, a parte de casas arrendadas, a construção recente, os prédios, os alojamentos vagos ou de uso secundário e a densidade. A comparação faz-se numa escala de razões: uma freguesia que passa de 10% para 20% conta o mesmo que uma que passa de 20% para 40%.
   - Em conjunto, estas características explicam 64–71% da variação, consoante as freguesias grandes pesem mais ou não (79% se se acrescentar o distrito).
   - As freguesias com mais arrendamento, mais construção recente e rendimentos mais altos têm mais certificados em todas as variantes.
   - Trata-se de associações, não de causas.
2. **O número de certificados por casa enviesa o que os certificados mostram?** Dentro de cada freguesia, comparam-se os períodos de construção dos certificados com os dos Censos.
   - Mesmo contando apenas os certificados de edifícios inteiros (mais próximos da unidade dos Censos), os dois períodos mais recentes dos Censos (2001–2010 e 2011–2021) pesam mais 10–12 pontos nos certificados do que nos Censos, quer haja muitos quer poucos certificados por casa. Os certificados «após 2006» são repartidos pelos períodos como na secção [«Quanto explica a idade das casas?»](#q2).
   - O efeito no vidro simples é apresentado na secção [«Quanto explica a idade das casas?»](#q2) (48% nos certificados com janelas e período descritos; 57% com o peso real de cada período).

::: details Alternativas consideradas

| Método seguido | Alternativas |
|---|---|
| Idade do parque dos Censos medida em edifícios, comparada com os certificados de edifícios inteiros | Idade do parque medida em **alojamentos** (os alojamentos de cada pequena área repartidos pelos períodos dos seus edifícios), comparada com todos os certificados. Elimina a ressalva sobre a unidade, mas é também uma aproximação: supõe que os alojamentos se repartem por igual pelos edifícios de uma pequena área. *Em aberto.* |
| Influência de locais isolados no modelo: não é apresentada para este modelo | Apresentar a parte do peso que cabe ao maior município, o resultado sem ele e as 10 freguesias que, cada uma por si, mais alteram o resultado (distância de Cook). *Em aberto.* |

:::

**Limitações.**

- Os certificados de habitação são válidos por 10 anos (Decreto-Lei n.º 101-D/2020, art. 23.º, n.º 1, alínea b)). O ficheiro inclui os certificados que a ADENE considera válidos. As notas do ficheiro (`Pressupostos.xlsx`) definem-nos como os que não foram substituídos (por uma correção ou por um certificado mais recente) e nada dizem sobre o prazo de 10 anos.
- Os edifícios unifamiliares autónomos com área útil igual ou inferior a 50 m² estão isentos de certificação (art. 18.º, n.º 2, alínea a), que remete para o art. 9.º, n.º 1), pelo que as casas muito pequenas podem estar sub-representadas.
- O ficheiro não indica a data de emissão de cada certificado. O número do certificado cresce com a data de emissão: calibrados com as estatísticas mensais, os números abaixo de 25 milhões correspondem aproximadamente a 2016–17, e os números a partir de 30 milhões a julho de 2021 em diante. O atlas usa esta relação apenas para agrupar certificados (janelas em falta, ver [«Onde estão as casas mal isoladas?»](#q1)).
- Os certificados são também exigidos para financiamentos e benefícios fiscais (art. 18.º, n.º 1, alíneas f) e g)), pelo que parte da cobertura resulta de obras apoiadas.
- **Contagens que não coincidem.** O ficheiro (10 de fevereiro de 2026) tem 1 711 592 certificados de habitação. As estatísticas mensais contam 1 475 893 certificados emitidos para habitação (existente, e nova ou renovada já concluída) nos 120 meses anteriores, de fevereiro de 2016 a janeiro de 2026: o ficheiro tem mais 16%. A diferença surge em 99% dos municípios (mais 8% a 20%, do percentil 10 ao 90) e também no ficheiro de serviços (231 314 contra 195 924, mais 18%). Há duas explicações possíveis: o ficheiro mantém certificados com mais de 10 anos que nunca foram substituídos, ou as duas fontes contam de forma diferente. Um ajustamento, por município, da contagem do ficheiro aos certificados emitidos antes do período e dentro dele não permite distinguir as duas (intervalos de 95%: −0,08 a 1,11 por certificado anterior; 0,94 a 1,16 por certificado do período). A diferença não altera nenhuma percentagem, mas, na primeira explicação, a cobertura fica até 16% acima da real. A questão será colocada à ADENE.
- Não existe uma variável de vendas com a qual comparar o número de certificados.

---

## Classes energéticas {#classes}

**Em resumo.** A página das classes energéticas e o gráfico das classes na página inicial mostram a classe energética dos certificados emitidos para casas existentes desde julho de 2021, quando entraram em vigor as regras de cálculo atuais.

**O que se mede.** A distribuição por classe energética dos certificados emitidos para **casas existentes**, no país e por município, segundo as estatísticas mensais da ADENE: 700 981 certificados de julho de 2021 a setembro de 2026. A página inicial mostra o último ano completo (2025). Trata-se do **fluxo** de novos certificados, não do parque.

**Porquê só desde julho de 2021.** A classe resulta da razão entre a energia da casa e a de uma *versão de referência da mesma casa* (Manual SCE, Eq. 162 e Tabela 108). Uma referência mais exigente piora a classe de uma casa que não mudou; uma referência menos exigente melhora-a. As regras mudaram três vezes desde 2014:

- **Janeiro de 2016 (confirmada).** A classe média mensal dá um salto de +0,64, enquanto a área e o CO₂ por m² se mantêm. A Portaria 349-B/2013, Tabela I.01, fixou valores de U de referência mais exigentes a partir de 31 de dezembro de 2015 (paredes na zona I1: 0,50 → 0,40 W/m²·°C; coberturas: 0,40 → 0,35; janelas: 2,90 → 2,80).
- **Janeiro de 2017 (provável).** Uma descida de 0,19 num só mês; a data coincide com a Portaria 319/2016, cujos quadros não estão disponíveis.
- **Julho de 2021 (conhecida).** O regime de 2020 (Decreto-Lei n.º 101-D/2020, Portaria 138-I/2021, Manual SCE) entrou em vigor a 1 de julho de 2021 e repôs os valores de U de referência de 2013 (Manual SCE, Tabela 96: paredes em I1, 0,50). A classe média melhora cerca de 0,09 entre os trimestres anterior e posterior. Em junho de 2021 houve também uma corrida aos certificados (15 445, contra cerca de 10 000 num mês normal).

Os certificados anteriores a julho de 2021 foram classificados com outras regras e, por isso, não são agregados com os posteriores.

**Limitações.**

- Trata-se de um fluxo, não do parque; a composição das casas que mudam de mãos varia de ano para ano.
- A classe é relativa e nominal. Compara a casa com uma versão de referência de si própria, aquecida a 18 °C durante todo o dia e toda a estação; as casas sem aquecimento são classificadas como se fossem aquecidas com aquecedores elétricos. Não corresponde à energia que a família gasta.

---

## Arrendatários, rendas e preços {#rented}

**Em resumo.** A página do arrendamento (em «Os rendimentos») apresenta duas comparações, ambas entre territórios e não entre casas: as freguesias com mais casas arrendadas face aos seus elementos fracos, e os municípios com mais certificados E e F face às suas rendas e preços. Nenhuma fonte indica se uma casa certificada está arrendada, nem liga um certificado a uma renda ou a um preço.

**Arrendatários ou proprietários (por freguesia).**

- **Parte arrendada**: residências habituais arrendadas ÷ total de residências habituais, por freguesia (Censos 2021, BGRI). No país, 22%.
- **Correlação**: correlação de Spearman entre a parte arrendada e as percentagens ajustadas da freguesia, nas freguesias mostradas nos mapas, ponderada pelo número de certificados; margens de 95% obtidas por reamostragem de municípios. Vidro simples: +0,16 (0,06 a 0,24); pelo menos um elemento fraco: +0,11 (−0,03 a 0,23).
- **Diferença ajustada**: regressão por mínimos quadrados ponderados da percentagem ajustada sobre a parte arrendada, com controlos para a idade dos edifícios da freguesia (partes anteriores a 1946, de 1946–80 e de 1981–2000), a densidade (log) e o rendimento por contribuinte (log, 2021). Os pesos são o número de certificados, limitado ao percentil 95; os erros são agrupados por município. As casas arrendadas concentram-se nas cidades (correlação de Spearman com a densidade: 0,69), pelo que os controlos são importantes. Vidro simples: +2,3 pontos por cada 10 pontos a mais de casas arrendadas sem controlos, −0,6 com controlos (−2,1 a 1,0). Pelo menos um elemento fraco: +1,4 sem controlos, 0,0 com controlos (−1,6 a 1,5).
- **Gráfico**: as freguesias são ordenadas pela parte arrendada e divididas em cinco grupos com o mesmo número de casas habitadas; as percentagens de cada grupo agregam todos os seus certificados.

**Rendas e preços (por município).**

- **Rendas**: INE 0012600, valor mediano das rendas por m² de novos contratos de arrendamento de alojamentos familiares, 2024 (último ano). O INE não publica o valor onde há poucos contratos, o que acontece em 29% dos municípios; ficam 205.
- **Preços**: INE 0012255, valor mediano por m² das vendas de alojamentos familiares existentes, 2024; 285 municípios.
- **Parte E/F**: certificados de casas existentes nas classes E ou F desde julho de 2021 (ver a secção das classes energéticas).
- **Modelo**: regressão do logaritmo da renda (ou do preço) por m² sobre a parte E/F, com controlos para a parte das casas habitadas com um elemento fraco, o rendimento por contribuinte (log, 2024), a densidade (log) e a idade dos edifícios, e com efeitos fixos de região NUTS III, para comparar cada município com os vizinhos; erros agrupados por região NUTS III. Por cada 10 pontos a mais de certificados E/F: rendas −10% (−14% a −6%); preços de casas existentes −13% (−16% a −9%). Sem os efeitos de região: −16% e −24%. Correlações de ordens sem controlos: −0,85 (rendas) e −0,90 (preços).

**Limitações.**

- Trata-se de associações entre territórios. Uma renda municipal mais baixa onde há muitos certificados E e F não demonstra que uma casa E ou F se arrende por menos; podem subsistir outras diferenças entre municípios.
- As rendas dizem respeito apenas a novos contratos e faltam onde há poucos.
- O motivo do certificado (venda ou arrendamento) não é registado, pelo que não é possível separar os certificados de casas arrendadas dos de casas ocupadas pelos proprietários.

---

## As pessoas: rendimento, idade e óbitos {#people}

**Em resumo.** As páginas das pessoas e dos rendimentos comparam freguesias, não pessoas: põem o rendimento, a idade, o regime de ocupação e a sobrelotação ao lado dos elementos fracos das casas. A página do clima, em preparação, vai mostrar os óbitos de pessoas com 65 ou mais anos no inverno; a onda de calor de julho de 2022 também foi medida (passo 7), mas não vai aparecer no atlas. As freguesias mais ricas têm quase tantos elementos fracos como as mais pobres, mas nelas há mais casas antigas com um elemento melhorado (valor que é um limite superior). As pessoas mais velhas e as famílias sobrelotadas vivem nas freguesias com casas mais fracas em proporção quase igual à de toda a população. Os óbitos só são publicados por região, pelo que não é possível relacioná-los com as casas.

**O que se mede.**

- **Rendimento**: rendimento bruto declarado no IRS por sujeito passivo, 2021, por freguesia (INE 0012748). É uma média por contribuinte, não o rendimento das famílias; a mediana (INE 0012757) não é publicada em 74,5% das freguesias.
- **Pessoas**: residentes e residentes com 65 ou mais anos (Censos 2021, BGRI); alojamentos de residência habitual arrendados (BGRI); alojamentos de residência habitual por índice de lotação, para medir a sobrelotação (INE 0011500).
- **Óbitos**: óbitos por semana, local de residência (NUTS III) e grupo etário, desde a semana 1 de 2021 (INE 0012100). Só se usam os óbitos de pessoas com 65 ou mais anos.
- **Contexto**: pessoas que não conseguem manter a casa adequadamente aquecida, em Portugal e na UE-27 (Eurostat `ilc_mdes01`, EU-SILC). O indicador aparece na página das pessoas tal como o Eurostat o publica, em percentagem da população, por ano. Provém de um inquérito por amostragem desenhado para cada país e não tem valores por região.

**Como se calcula.**

1. **Grupos com o mesmo número de residentes.** As freguesias são ordenadas pelo rendimento e divididas em dez grupos com o mesmo número de residentes; cada freguesia fica no grupo onde cai o ponto médio da sua população. Os grupos têm o mesmo número de residentes, não de freguesias: o grupo mais pobre tem 1278 freguesias, o mais rico 40. Em cada grupo, as percentagens agregam todos os certificados ou residentes do grupo.
   - O vidro simples nas casas habitadas (a estimativa da secção [«Quanto explica a idade das casas?»](#q2), passo 8) fica entre 56% e 59% nos oito grupos mais pobres, e depois em 54% e 47%. Nos certificados, é 44% no grupo mais pobre e 40% no mais rico, sem descida regular. A correlação de ordens entre o vidro simples da freguesia e o rendimento é −0,08.
   - A estimativa para as casas habitadas existe em freguesias que reúnem 81% das casas habitadas do grupo mais pobre, e 97% a 100% nos restantes.
   - O número de certificados por 100 residentes sobe com o rendimento: 9,3 no grupo mais pobre, 24,1 no mais rico. Os locais mais pobres são, por isso, observados através de muito menos certificados.
2. **Quem vive em cada grupo.** No grupo mais pobre, 29% dos residentes têm 65 ou mais anos (21% a 24% nos grupos 6 a 10), 8% das casas habitadas são arrendadas (32% no mais rico) e 10% das famílias vivem em sobrelotação, a percentagem mais baixa de todos os grupos.
3. **Obras nas casas antigas.** Contam-se os certificados de casas anteriores a 1961 com um elemento melhorado, somados por grupo a partir das contagens de todas as freguesias. Vidro duplo ou triplo: 29% a 35% nos oito grupos mais pobres, 38% e 50% nos dois mais ricos. Cobertura isolada: de 13% a 30% (37% no nono grupo). Estes valores são limites superiores: só 52% destes certificados descrevem as janelas e 40% a cobertura, e os que as descrevem podem ser os das casas renovadas. Correlações de ordens com o rendimento: janelas +0,22, paredes +0,25, coberturas +0,47.
4. **O quinto pior.** Para cada indicador, considera-se o quinto das freguesias mostradas com o valor ajustado mais alto (usa-se o valor ajustado para que as freguesias pequenas não ocupem o topo). A parte das pessoas com 65 ou mais anos (ou das famílias sobrelotadas) que aí vive é dividida pela parte dos residentes (ou das famílias); o valor 1 indica a mesma proporção. Os intervalos de 95% obtêm-se reamostrando municípios inteiros. Vidro simples: 18,5% dos residentes e 19,9% das pessoas com 65 ou mais anos, razão de 1,08 (1,00–1,17); famílias sobrelotadas, 1,14. Risco de calor: 0,98 para as pessoas com 65 ou mais anos.
5. **Onde vivem as pessoas com 65 ou mais anos.** Destas pessoas, 59% vivem em freguesias onde menos de um quarto dos residentes tem essa idade; as 629 freguesias onde são 40% ou mais reúnem 5% delas. Por isso, o mapa das percentagens tem uma vista em número: um círculo por freguesia, com área proporcional ao número de pessoas com 65 ou mais anos.
6. **Óbitos a mais no inverno** (definição do ONS britânico): óbitos por semana de dezembro a março ÷ óbitos por semana nos quatro meses anteriores (agosto a novembro) e posteriores (abril a julho) − 1. Cada semana conta no mês da respetiva quinta-feira. Agregando os cinco invernos de 2021/22 a 2025/26: 23,8% (intervalo de 95% de 16,3% a 31,8%, calculado a partir da variação entre invernos). Por inverno, de 14,9% a 31,2%. O valor mais baixo, o de 2021/22, resulta da comparação com um período de abril a julho de 2022 com mais óbitos do que o habitual (2018 por semana, contra 1624 a 1871 nos outros anos), que incluiu uma vaga de COVID-19 (Ómicron BA.5) em maio e junho e a onda de calor de julho. Por região NUTS III, de 11,8% a 27,2%; mas 23 dos 25 intervalos regionais incluem o valor do país, pelo que as regiões aparecem num gráfico com os respetivos intervalos, e não num mapa.
7. **A onda de calor de julho de 2022.** Óbitos nas semanas ISO 28 e 29 de 2022 (11 a 24 de julho), comparados com as mesmas semanas de todos os outros anos em que as duas semanas estão publicadas (2021 e 2023 a 2026): 4348 contra 3272 a 3697, ou seja, mais 24,7% (18,0% a 31,9%, a partir do ruído de Poisson e da variação entre os outros anos).

::: details Alternativas consideradas

| | Método seguido | Alternativas |
|---|---|---|
| Óbitos e casas, por região | Não se comparam. Nas 25 regiões, a parte das casas habitadas com um elemento fraco varia apenas entre 83% e 94%, não há dados de temperatura por região e os intervalos das regiões sobrepõem-se. *Posta de parte.* | Correlações de ordens e uma regressão entre regiões, com o rendimento e as zonas de inverno mais frias como controlos; mantidas como verificação em `figures/q7_health_nuts3.csv` e `facts_q6q7.json`. Para o calor, a correlação simples é −0,04 e a inclinação ajustada é positiva: o sinal vem dos controlos. |
| Óbitos no inverno por região | Um gráfico das 25 regiões com os seus intervalos de 95% e o valor do país. | Um mapa que pinta cada município com o valor da sua região. *Posta de parte:* sugere um pormenor local que os dados não têm. |
| Base de comparação da onda de calor | Todos os outros anos com as semanas 28 e 29 publicadas (2021, 2023–2026). | Só 2021 e 2023–2025 (versão anterior: 26,7%). *Substituída.* |
| Rendimento e obras | Grupos com o mesmo número de residentes. | Uma regressão das janelas melhoradas sobre o rendimento (593 freguesias com pelo menos 30 certificados de casas anteriores a 1961 que descrevem as janelas; controlos de distrito e densidade; pesos limitados ao percentil 95): +2,0 pontos por cada 10% a mais de rendimento (1,0–2,4); de 1,3 a 2,1 consoante a ponderação. *Mantida como verificação* (`figures/q6_upgrades_income.csv`). |
| Mapas de duas variáveis (rendimento × vidro simples, 65+ × risco de calor); residentes em freguesias com muito vidro simples, por quarto de rendimento | Não se apresentam. As duas variáveis quase não se relacionam, e os mapas espalham-se por nove cores; os valores por quarto de rendimento têm intervalos que se sobrepõem e nenhuma ordem. *Postos de parte;* as colunas mantêm-se em `parish_q6q7.csv` e `figures/q6_income_quartiles.csv`. | |

:::

**Limitações.**

- Trata-se de coincidências entre áreas; não provam que sejam as mesmas pessoas que vivem nas casas com elementos fracos.
- O rendimento é uma média por contribuinte: mostra onde os rendimentos são baixos, não quem pode pagar obras.
- Os certificados abrangem menos as freguesias mais pobres, e possivelmente casas diferentes.
- As percentagens de obras são limites superiores. Os certificados são também exigidos para apoios à renovação e benefícios fiscais (Decreto-Lei 101-D/2020, art. 18.º, n.º 1, alíneas f) e g)), pelo que parte das obras pode ter sido apoiada.
- Os óbitos são contados por região de residência, sem causa de morte e sem padronização por idade dentro do grupo de 65 ou mais anos. Comparar cada região consigo própria ao longo do ano neutraliza a maior parte do efeito da sua estrutura etária.
- Não há números oficiais de pobreza energética (casas frias, dívidas) abaixo do nível nacional.

---

## Onde ver

| Tema | Ficheiro |
|---|---|
| Todos os números desta página | os notebooks: [q1_q2_insulation](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q1_q2_insulation.py), [q6_q7_people](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q6_q7_people.py) (as pessoas; arrendatários, rendas e preços), [q8_q9_coverage_flow](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q8_q9_coverage_flow.py), e [scripts/class_mix.py](https://github.com/jgamboias/casasparaviver/blob/main/scripts/class_mix.py) para as classes energéticas |
| Todos os números citados no atlas | [site/static/data/](https://github.com/jgamboias/casasparaviver/tree/main/site/static/data) (`facts*.json`) |
| Associação dos certificados às freguesias | [pipeline/parishes.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/parishes.py), [pipeline/crosswalk_manual.csv](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/crosswalk_manual.csv) |
| Classes dos elementos | [pipeline/envelope.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/envelope.py) |
| Estimativas ajustadas, intervalos, calibração | [pipeline/stats.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/stats.py) (`eb_shares`, `eb_calibration`) |
| Cada escolha de método e o seu efeito | [sensitivity.csv](https://github.com/jgamboias/casasparaviver/blob/main/site/static/data/figures/sensitivity.csv) |
| Colunas publicadas | o dicionário de dados no atlas; notas técnicas em [README.md](https://github.com/jgamboias/casasparaviver/blob/main/site/static/data/README.md) (em inglês) |
| Reconstrução completa | [scripts/build_data.sh](https://github.com/jgamboias/casasparaviver/blob/main/scripts/build_data.sh) |
