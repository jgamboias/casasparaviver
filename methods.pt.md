# Como o atlas responde às suas perguntas

Esta página explica como se responde a cada pergunta do atlas. As perguntas, e onde está cada uma no atlas:

| Pergunta | Onde está no atlas |
|---|---|
| P1. Onde estão as casas mal isoladas? · P2. Quanto explica a idade das casas? | 1 As casas (e as páginas das paredes, janelas e coberturas) |
| Classes energéticas | 1 As casas (página das classes energéticas) |
| Arrendatários, rendas e preços | 1 As casas |
| P3. Até onde se pode confiar nos certificados? | 5 O que os dados veem |

Cada pergunta começa com um resumo curto em palavras simples. O pormenor vem a seguir, e as alternativas consideradas estão recolhidas em «Alternativas consideradas».

Para cada pergunta, a página diz:

- o que se mede;
- como se calcula, e porquê assim;
- que outros métodos se podiam ter usado, e qual foi seguido;
- os limites da resposta.

Cada alternativa tem um **estado**:
- **em aberto**: escolhas que ainda podem mudar; os valores publicados usam o método descrito;
- **mantida como verificação**: calculada e publicada ao lado do resultado principal;
- **posta de parte**: considerada e não usada, com a razão.

Todos os números são da versão `20261202T230000`. Os ficheiros de código estão listados, com ligações, no fim. Os termos usados no atlas estão explicados no glossário.

> **Palavras usadas aqui**
> - **Certificado**: um certificado energético (Sistema de Certificação Energética, SCE, gerido pela ADENE) de uma casa ou de um edifício inteiro. «Casas» quer sempre dizer casas *certificadas*, e as contagens são de certificados, exceto as **casas habitadas** (P2, passo 8), que são os alojamentos de residência habitual dos Censos.
> - **Freguesia, município, distrito**: os três níveis administrativos usados. O atlas usa as 2936 freguesias de Portugal continental e da Madeira (limites de 2013), em 289 municípios (278 no continente, 11 na Madeira). O continente tem 18 distritos; a Madeira e o Porto Santo contam como mais dois.
> - **Percentagem**: de todos os certificados de uma freguesia que descrevem um elemento (por exemplo, as janelas), quantos em cada 100 têm uma dada característica (por exemplo, vidro simples).
> - **Estimativa ajustada**: a percentagem de uma freguesia, protegida do acaso. Nas freguesias com poucos certificados é puxada para a percentagem do município, para que o acaso não crie extremos (ver «Freguesias pequenas», abaixo).
> - **Margem de incerteza (intervalo de 95%)**: o intervalo onde o valor verdadeiro muito provavelmente está, dado o número de certificados.
> - **Correlação de ordens (ρ de Spearman)**: de −1 a +1. Mede quanto duas ordenações de freguesias concordam: 0 é nenhuma relação, e ±0,5 é uma relação clara mas solta.

---

## Antes das perguntas: aquilo em que todas as respostas assentam

### Os dados

- **Certificados energéticos.** 1 711 592 certificados de habitação válidos (dados de fevereiro de 2026). Cada um descreve uma casa, ou um edifício inteiro, tal como o perito a encontrou:
  - as paredes, a cobertura e as janelas;
  - o período de construção;
  - a zona climática.

  Só há certificados de casas vendidas, arrendadas, construídas ou renovadas, ou certificadas por vontade própria. **Não são um recenseamento das casas.** A pergunta P3 mede que parte do parque cobrem.
- **Censos 2021 (INE, subsecções estatísticas).** Por pequena área: alojamentos, residentes, idades e edifícios por período de construção.
- **Quadros do INE.** Rendimento médio por contribuinte (2021 e 2024).
- **Estatísticas mensais de certificados (ADENE).** Certificados emitidos por mês, município e classe energética, 2014–2026. Usadas só nas classes energéticas e na pergunta P3.

### De um certificado a uma freguesia

O ficheiro de certificados dá a freguesia em texto livre. Esse texto é associado à lista oficial de freguesias de 2013 de Portugal continental e da Madeira (2936 freguesias; não há certificados publicados para os Açores), por esta ordem:

1. uma tabela feita à mão com nomes antigos ou variantes (1,1% dos certificados);
2. nome exato (93%);
3. o nome de uma das freguesias agregadas numa união de 2013 (1,2%);
4. o início de um nome mais longo (menos de 0,1%);
5. uma lista de várias freguesias antigas que pertencem todas à mesma união (4,2%);
6. grafia próxima (0,3%).

São associados 99,8% dos certificados. Os outros 2886 contam nos valores do município e do país, mas não nos das freguesias.

Os limites são os de 2013, os da geografia dos Censos (BGRI 2021). As freguesias repostas pela Lei n.º 25-A/2025, com efeitos desde a instalação dos órgãos eleitos nas autárquicas de 2025, aparecem dentro das uniões de que faziam parte: as contagens e os limites dos Censos em que o atlas assenta seguem o mapa de 2013.

### O que conta como elemento «fraco»

Cada certificado recebe **uma classe por elemento**: a da sua parede, cobertura ou janela principal, ou seja, o tipo que ocupa a maior área (pela área de cada tipo de elemento no ficheiro, não pela perda de calor). Os empates vão para a classe pior, para que um certificado nunca conte como melhor do que os seus dados mostram.

As paredes e coberturas leem-se **como o certificado as lê**: o isolamento que o perito não conseguiu documentar conta como nenhum, como no próprio cálculo do certificado (Manual SCE, Despacho 6476-H/2021, §7–8 e Tabelas 25–26: as paredes e coberturas por defeito são todas sem isolamento).

| Elemento | Fraco quando | Nota |
|---|---|---|
| Paredes | sem isolamento no certificado | Registada sem isolamento, ou do **tipo de parede por defeito**, «simples ou dupla rebocada, posterior a 1960». Esse tipo é uma linha da tabela de valores por defeito do manual (Tabela 25, U = 0,96–2,20 W/m²·°C, todas sem isolamento): o tipo para as paredes cuja constituição e isolamento o perito não consegue apurar. É a parede principal de 55% dos certificados. O atlas mostrava as paredes como um intervalo entre duas leituras (esse tipo contado como isolado, ou como sem isolamento); agora usa a leitura do próprio certificado, e dá à parte uma estimativa de quantas destas paredes não têm mesmo isolamento (pergunta P1). |
| Janelas | vidro simples | 23% dos certificados não descrevem janelas. Concentram-se nos certificados emitidos em 2016–17 (43% descrevem janelas, contra 84% depois; a data de emissão aproxima-se pelo número do certificado) e nas casas construídas antes de 1961. Todas as casas têm janelas, por isso são falhas do ficheiro. |
| Cobertura | sem isolamento no certificado | Só 31% dos certificados descrevem a cobertura. Num apartamento a meio do prédio a cobertura não faz parte da casa, mas também só cerca de metade dos certificados de moradias descreve a cobertura, em todas as datas de emissão; o ficheiro não mostra porquê. Uma cobertura em falta é uma falha do ficheiro, não uma casa sem telhado. |

Cada percentagem conta só os certificados que descrevem esse elemento. Por exemplo, o vidro simples é uma percentagem dos certificados com janelas, não de todos os certificados.

Os pavimentos, a ventilação e a estanquidade ao ar, e as pontes térmicas também aumentam as necessidades de aquecimento, nas casas antigas tanto como qualquer um destes elementos. O atlas não os mapeia; os pavimentos estão no ficheiro dos certificados e poderiam juntar-se da mesma forma que as coberturas.

### Freguesias pequenas: estimativas ajustadas e margens de incerteza

**A ideia.** Uma freguesia com 20 certificados dá uma percentagem muito instável: o valor verdadeiro pode estar cerca de 20 pontos acima ou abaixo, o suficiente para mudar duas classes de cor no mapa. Por isso cada mapa feito a partir de certificados mostra uma **estimativa ajustada** em vez da percentagem observada.

- A estimativa é uma média ponderada da percentagem da própria freguesia e da do seu município.
- A percentagem do município pesa como se fossem cerca de 15 a 25 certificados a mais.
- Uma freguesia com 20 certificados fica, por isso, mais ou menos a meio caminho entre a sua percentagem e a do município. Uma com 2000 muda cerca de 1%.
- Tecnicamente, é um modelo beta-binomial de Bayes empírico («shrinkage»).

Os mapas que não vêm de certificados (cobertura) não são ajustados.

**Pormenores.**

- **Municípios pequenos.** Num município com menos de 3 freguesias com dados para o mapa, a percentagem do município seria quase só a da própria freguesia, e o ajuste não levaria a lado nenhum. Essas freguesias são puxadas para o seu **distrito**. O Porto Santo, um distrito de uma só freguesia, usa o da Madeira.
- **A margem de incerteza.** Cada estimativa tem um intervalo de 95%. Ele tem em conta três coisas:
  - o número de certificados da freguesia;
  - a incerteza sobre a força do ajuste;
  - a incerteza sobre a própria percentagem do município.
- **Verificação da calibração.** Simulam-se percentagens a partir do modelo estimado, com os tamanhos reais das freguesias e a estrutura real dos municípios, e aplica-se o método a essas simulações.
  - Os intervalos de 95% continham o valor verdadeiro 95% das vezes.
  - Quando as percentagens são em geral baixas, 94,5%, e 93,5% quando a percentagem verdadeira é inferior a 3%.
  - Os municípios pequenos têm poucas freguesias para esta verificação dizer muito: 6 freguesias, com 97% num cenário e 87% no outro.
- **Regra de apresentação.** O atlas mostra a estimativa a partir de 15 certificados, com a percentagem observada ao lado. A percentagem observada, sozinha, considera-se utilizável a partir de 30 certificados.

::: details Alternativas consideradas: escolhas em aberto nas estimativas ajustadas

| Pergunta | Método seguido | Alternativas |
|---|---|---|
| **A. Os certificados da própria freguesia devem contar no valor para onde ela é puxada?** *Em aberto.* | Sim, a freguesia é incluída. Onde uma freguesia tem a maior parte dos certificados de um município, o seu alvo é sobretudo a sua própria percentagem. | **Deixar a freguesia de fora**: o alvo passa a ser a percentagem do município sem essa freguesia (nos municípios com 3 ou mais freguesias). Os valores mudam pouco: 0,04 pontos na mediana e no máximo cerca de 2 pontos no mapa do vidro. As maiores mudanças são em freguesias médias que têm metade ou mais dos certificados de um município pequeno. As vizinhas pequenas de uma freguesia dominante quase não mudam: sem elas próprias, o alvo continua a ser sobretudo a freguesia dominante. |
| **B. Quanta incerteza se admite na percentagem do município?** *Em aberto.* | A percentagem do município é recalculada muitas vezes a partir das suas freguesias, sorteadas de novo. Com poucas freguesias, isso faz a percentagem parecer menos incerta do que é: com 3 freguesias, cerca de um quinto menos. Por isso a dispersão é aumentada por √(G/(G−1)), em que G é o número de freguesias com dados no município (ou no distrito, quando é esse o alvo). Só alarga os intervalos nos municípios com poucas freguesias; o efeito nos mapas é pequeno. | Retirar este aumento e aceitar intervalos um pouco mais estreitos nos municípios com poucas freguesias. |
| **C. Com que frequência se testa o método?** *Em aberto.* | Uma verificação da calibração, para o vidro simples. | **Uma verificação por mapa** feito a partir de certificados: paredes, coberturas e elemento fraco. Verifica que os intervalos são honestos *se o modelo estiver certo*; não pode mostrar que o modelo está errado para um indicador. |

:::

---

## P1. Onde estão as casas mal isoladas?

**Em resumo.** Para cada freguesia, contámos quantos certificados descrevem paredes sem isolamento, vidro simples ou cobertura sem isolamento, entre os que descrevem esse elemento. Nas freguesias com poucos certificados, o valor é puxado para o do município, para evitar extremos por acaso. As paredes contam como sem isolamento quando o certificado não lhes atribui isolamento, como no seu próprio cálculo; uma estimativa à parte diz quantas não têm mesmo isolamento.

**O que se mede.** Por freguesia, quatro percentagens de certificados:

- paredes sem isolamento no certificado;
- vidro simples;
- cobertura sem isolamento;
- pelo menos um elemento fraco.

**Como, e porquê.**

1. Cada percentagem conta só os certificados que descrevem esse elemento.
2. Os mapas mostram a estimativa ajustada com a sua margem de incerteza (intervalo de 95%). A percentagem observada de cada freguesia está nos dados para descarregar; considera-se fiável a partir de 30 certificados.
3. No país:
   - vidro simples 44%;
   - coberturas sem isolamento 62%;
   - paredes sem isolamento no certificado 75%: 21% registadas sem isolamento e 55% do tipo por defeito;
   - pelo menos um elemento fraco 77% (55% contando só as paredes registadas sem isolamento).
4. **Uma classe por certificado: o tipo de elemento com maior área.** Para o vidro simples calcularam-se outras duas leituras: pela área (44,4%, igual) e «alguma janela de vidro simples» (46,8%). Não foram calculadas para paredes nem coberturas.
5. **As janelas em falta não são preenchidas.** Preenchê-las a partir de certificados da mesma freguesia, período e faixa de data de emissão muda o vidro simples em 0,3 pontos (44,7% contra 44,4%).
6. **Quantas paredes do tipo por defeito não têm mesmo isolamento?** O ficheiro não o diz parede a parede, mas os outros elementos das mesmas casas dizem. Em todos os períodos anteriores a 1991, as casas com parede do tipo por defeito têm vidro simples e cobertura sem isolamento tantas vezes como as casas com parede registada sem isolamento, e muito mais do que as casas com paredes isoladas (1981–90: 75% de vidro simples e 93% de coberturas sem isolamento, contra 76% e 92% com paredes registadas sem isolamento, e 34% e 36% com paredes isoladas; ver `figures/q1_wall_default_evidence.csv`). Antes de 1991 não havia regras térmicas. Assim:
   - contando as paredes do tipo por defeito como sem isolamento só antes de 1991, 49% das paredes não têm mesmo isolamento;
   - contando-as como sem isolamento até 2005 (as casas de 1991–2005 parecem-se com as sem isolamento nas janelas, mas não nas coberturas), 72%;
   - ou seja, entre cerca de metade e três quartos das paredes não têm mesmo isolamento. Os 75% do certificado ficam perto do topo desse intervalo.
   Isto assume que os certificados emitidos antes de julho de 2021, com manuais anteriores, usavam o tipo por defeito da mesma maneira; esses manuais não estão disponíveis.
7. **Madeira.** Os seus peritos quase não usam o tipo de parede por defeito (7% das suas paredes, contra 55% no país); em 1961–2005 registam 88% das paredes explicitamente sem isolamento. Com a leitura do certificado, as suas paredes (80% sem isolamento) comparam-se com as do continente, e o atlas deixou de as assinalar.
8. **Tipos de parede que contradizem o período.** 29 512 certificados (1,7%) têm a parede principal descrita como «anterior a 1960» numa casa construída depois, ou «posterior a 1960» numa casa construída antes; em 1946–1960 o tipo «posterior a 1960» é 13%. Ambos os tipos são sem isolamento, por isso a classe da parede não muda.

::: details Alternativas consideradas

| Método seguido | Alternativas |
|---|---|
| Classe do elemento com maior área | Para o vidro simples: percentagem ponderada pela área, e «alguma janela de vidro simples». *Mantidas como verificação.* |
| Janelas em falta deixadas de fora | Janelas em falta preenchidas por freguesia × período (publicado numa coluna à parte). *Mantida como verificação.* |

:::

**Limites.**

- São certificados, não casas.
- A cobertura só está descrita em um terço dos certificados, e só em cerca de metade dos de moradias.
- Os certificados sem janelas também têm paredes piores do que os outros da mesma idade (1961–2005: 16–34% sem isolamento contra 12–19%). Se as janelas também forem piores, o vidro simples está subestimado. Preenchê-las muda o valor em 0,3 pontos, mas isso pressupõe que são como as descritas.
- «Fraco» é sim ou não: uma parede sem isolamento pode perder duas ou três vezes mais calor do que outra parede sem isolamento, e o vidro simples cerca do dobro do vidro duplo; os tipos não dão os valores de U.
- «Pelo menos um elemento fraco» só pode contar os elementos descritos, por isso é um mínimo onde faltam coberturas ou janelas.

---

## P2. Quanto explica a idade das casas?

**Em resumo.** As casas antigas foram construídas sem isolamento, por isso parte de cada mapa é só a idade das casas. Calculámos o que cada freguesia teria se as suas casas, época a época, fossem como a média do país, e mapeámos a diferença («face à idade»). A idade explica a maior parte das diferenças entre freguesias, mas não todas: dentro do mesmo período de construção, as freguesias diferem mais do que o acaso daria.

**O que se mede.** As casas antigas foram construídas sem isolamento, por isso um mapa de elementos fracos é em parte um mapa da idade das casas. A pergunta P2 vê quanto sobra quando se desconta a idade, e onde as casas antigas foram melhoradas ou as recentes têm elementos fracos.

**Como, e porquê.**

1. **Taxas por período de construção**, no país. O vidro simples está entre 63% e 72% em todos os períodos anteriores a 1981, e em 3% depois de 2006.
2. **Diferenças entre freguesias dentro de um período**, comparadas com as que o acaso daria. Dentro de um período, as diferenças entre freguesias são 1,5 a 3 vezes maiores do que o acaso produziria.
3. **Esperado e observado.** A percentagem esperada de uma freguesia é a que ela teria se cada casa tivesse a taxa nacional do seu período de construção.
   - A mistura de idades explica 63% das diferenças entre freguesias no vidro e 78% nas coberturas.
   - O resto, observado menos esperado, é a parte que a idade não explica. Também é ajustado, aqui para o valor esperado. O atlas mostra-o na vista **«face à idade»** dos mapas de paredes, janelas e coberturas.
4. **Um modelo que separa as diferenças entre municípios das diferenças entre freguesias.** É uma versão simplificada do modelo habitual para isto (um modelo logístico «misto»), verificada por simulação. Também tem em conta o tipo de edifício (moradia ou apartamento).
   - Duas freguesias com a mesma mistura de idades e tipos de edifício: tipicamente, as chances de vidro simples na pior são 1,6 vezes as da melhor (1,4 vezes se estiverem no mesmo município).
   - Para uma percentagem perto de 45%, chances 1,6 vezes maiores são mais ou menos 45% contra 57%.
   - Na simulação, os intervalos de 95% continham o valor verdadeiro cerca de 93% das vezes.
5. **Casas antigas melhoradas, casas recentes com elementos fracos.** Três percentagens à parte em cada caso.
   - Nos certificados anteriores a 1961: vidro duplo ou triplo 36%, paredes com isolamento declarado 9%, cobertura isolada 21%. Estas casas foram construídas sem isolamento, por isso são renovações.
   - Nos certificados posteriores a 1990: vidro simples 23%, paredes declaradamente sem isolamento 19%, cobertura sem isolamento 46%.
   - O tipo de parede por defeito fica de fora em ambos.
6. **Os grupos de idade aguentam-se?** Os grupos seguem as mudanças do regulamento térmico, não os métodos de construção: antes de 1961; 1961–1990 (sem regras térmicas); 1991–2005 (primeiro regulamento, RCCTE, Decreto-Lei n.º 40/90); 2006–2013 (RCCTE 2006); 2014 em diante (REH 2013 e as regras de 2021). O próprio regulamento trata de forma diferente os edifícios de antes de 1960, de 1960–1990 e de depois de 1990 (Portaria 349-B/2013, Tabela I.04). O período «após 2006» dos certificados é aberto (de 2006 até hoje) e fica de fora.
   - Os cinco grupos explicam 79% das diferenças entre períodos no vidro e 97% nas coberturas.
   - As paredes não os podem testar, porque os tipos de parede se dividem pela idade.
   - Entre as paredes de tipo explícito, as isoladas passam de 20% em 1981–90 para 31% em 1991–95, 45% em 1996–2000 e 68% em 2001–05: o primeiro regulamento é uma quebra. O vidro simples também muda dentro de 1991–2005 (67% em 1991–95, 15% em 2001–05).
   - Substituem os grupos anteriores (alvenaria antes de 1960, estrutura de betão 1961–80, parede dupla 1981–2005, depois de 2005), que explicavam 60% e 90%: «parede dupla» designava um método de construção que atravessa a quebra de 1990.
7. **Reponderar pelo parque dos Censos.** Os certificados representam mais as casas recentes. Por isso a taxa de cada freguesia por período é reponderada pelo número de edifícios dos Censos em cada um dos seus cinco períodos, usando a taxa do município ou do distrito quando a freguesia tem poucos certificados num período.
   - Os certificados do período «após 2006» são repartidos pelos períodos dos Censos 2001–2010 e 2011–2021, e pela parte posterior aos Censos, na proporção dos certificados do seu município em 2006–2010, 2011–2013, 2014–2020 e «após 2021» (`pipeline/census.py`, `band_weights`). Antes iam todos para 2001–2010.
   - O vidro simples nos certificados que descrevem as janelas e o período de construção, de casas construídas antes dos Censos, é 48% (44% em todos os certificados que descrevem as janelas).
   - Reponderado pela idade do parque dos Censos é 57%: 56,9% por edifícios, 56,5% por alojamentos.
   - Da diferença face aos 44% do valor nacional, 3,5 pontos vêm de deixar de fora as casas posteriores aos Censos, 9,0 de que períodos são certificados, e 0,4 de contar edifícios em vez de alojamentos.
8. **Casas, não certificados.** «2,3 milhões de casas» percebe-se melhor do que uma percentagem de certificados, por isso o atlas conta também as **casas habitadas**: os alojamentos de residência habitual dos Censos (alojamentos familiares clássicos onde alguém vive habitualmente, 4 057 507 em 2021). Ficam de fora as casas vagas e as de uso secundário, onde ninguém vive.
   - As casas habitadas de cada pequena área dos Censos são repartidas pelos períodos de construção dos seus edifícios, e a taxa da freguesia em cada período (passo 7) é-lhes aplicada. Supõe que as casas se distribuem por igual pelos edifícios de uma pequena área: é uma aproximação.
   - Casas com o problema = essa percentagem reponderada × as casas habitadas da freguesia. O número da freguesia é publicado quando a percentagem reponderada o é (pelo menos 80% das casas em períodos com taxa, e pelo menos 30 certificados que descrevem o elemento). Os números dos municípios e o nacional são somas dos das freguesias, por isso batem certo.
   - No país: vidro simples em cerca de 2,29 milhões de casas habitadas (56%; intervalo de 95% de 2,22 a 2,35 milhões); paredes entre 1,14 milhões (registadas sem isolamento) e 3,52 milhões (sem isolamento considerado); coberturas sem isolamento 3,20 milhões (79%); pelo menos um elemento fraco 3,61 milhões (89%). Estas percentagens são mais altas do que as dos certificados porque o parque dos Censos é mais antigo do que as casas certificadas.
   - Intervalos. No país: os municípios são reamostrados 1000 vezes (bootstrap por grupos); cada reamostragem dá uma percentagem de casas com o problema, aplicada a todas as casas habitadas. Na freguesia: o intervalo de 95% da estimativa ajustada, deslocado pela reponderação (percentagem reponderada menos estimativa ajustada), vezes as suas casas. No município: o mesmo, com o intervalo simples (Wilson) dos seus certificados. Os intervalos das freguesias e dos municípios são aproximados.
   - Limites: as casas construídas depois dos Censos de 2021 não contam; muitos certificados não descrevem as janelas nem a cobertura, por isso cada taxa usa os certificados que descrevem esse elemento. Nas coberturas, a taxa dos certificados que descrevem a cobertura é aplicada a todas as casas, por isso o número lê-se como casas em edifícios com a cobertura sem isolamento: um apartamento a meio do prédio não fica por baixo dela.
9. **Moradias ou apartamentos?** Obras nas paredes e na cobertura de um prédio com várias casas precisam do acordo do condomínio; as janelas são, em geral, decisão de cada proprietário.
   - O ficheiro diz se foi certificado um edifício inteiro (Edifício, 31%) ou uma fração em propriedade horizontal (Fração, 69%). Uma fração é quase sempre um apartamento, mas nem sempre: 12% dos certificados de frações são de edifícios com 1–2 pisos, possivelmente moradias. A leitura estrita conta só as frações em edifícios com 3 ou mais pisos; as duas leituras dão percentagens quase iguais.
   - A parte de frações cresce com o período: 46–55% dos certificados antes de 1961, 75% em 1981–1990. Em 1961–1990, moradias e apartamentos têm um elemento fraco com a mesma frequência (97%), por isso o pico de 1961–1990 não é um efeito dos apartamentos; antes de 1961, as moradias estão pior (96% contra 90%). Ver `figures/q2_type_period.csv`, com intervalos de Wilson.
   - Casas: em cada freguesia, as células período × tipo são ajustadas (ajustamento proporcional iterativo, como na versão ajustada ao tamanho dos edifícios) às suas casas habitadas por período e às suas casas em edifícios com 1–2 e com 3 ou mais alojamentos. Os Censos contam *edifícios* por tamanho, não casas, por isso as casas em edifícios com 3 ou mais alojamentos são um intervalo: todos os alojamentos familiares clássicos menos os dos edifícios com 1–2 alojamentos, que são entre 1 e 2 por edifício (e pelo menos 3 por edifício com 3 ou mais). No país, são 32% a 49% das casas habitadas; supõe-se a mesma ocupação nos dois tipos de edifício. Os quadros publicados pelo INE vistos até agora não dão este total para comparação.
   - Resultado: das 3,61 milhões de casas habitadas com um elemento fraco, entre 32% e 49% (1,17 a 1,77 milhões) estão em edifícios com 3 ou mais casas. A divisão é a mesma nas janelas (32–48%) e nas paredes ou cobertura (32–49%). As percentagens por freguesia estão em `share_weak_multi_lo`/`_hi`.

::: details Alternativas consideradas

| | Método seguido | Alternativas |
|---|---|---|
| Modelo do passo 4 | Versão simplificada por momentos, verificada por simulação (cerca de 93%) | (1) O modelo misto completo. *Posto de parte por agora;* a versão simplificada é verificada por simulação. (2) **Quase-verosimilhança penalizada**: a estimativa atual repetida 3 a 5 vezes sobre dados ajustados. Deve reduzir a subestimação que ainda resta das diferenças entre municípios, mas precisaria da sua própria verificação por simulação. Mudaria os efeitos por freguesia nos dados para descarregar e as razões de chances citadas acima; nenhum texto do atlas as cita. *Em aberto.* |
| Pesos dos Censos | Edifícios por período para os valores das freguesias, e para a versão também ajustada ao tamanho dos edifícios. Os pesos por alojamento só se calculam para o país. | **Alojamentos por período em todo o lado.** Os alojamentos de cada pequena área são repartidos pelos períodos dos seus edifícios. Isto retira a ressalva «edifícios, não alojamentos». É também uma aproximação: supõe que os alojamentos se repartem por igual pelos edifícios de uma pequena área. A fonte exata, um quadro do INE de alojamentos por período do edifício, não está disponível. No país a diferença é 0,3 pontos; em freguesias de prédios pode ser maior. *Em aberto.* |

:::

**Limites.**

- Os tipos de parede dependem em parte da idade, por isso as paredes testam mal quanto explica a idade.
- As percentagens de renovação são máximos, porque as casas antigas que descrevem janelas ou coberturas podem ser justamente as renovadas.

---

## P3. Até onde se pode confiar nos certificados?

**Em resumo.** Comparámos o número de certificados com o número de casas dos Censos, freguesia a freguesia, e a idade das casas certificadas com a de todas as casas. Os certificados chegam a cerca de um quarto das casas, mais nas zonas com mais arrendamento, mais construção recente e mais rendimento, e mostram mais casas recentes do que as que existem; por isso os números do atlas tendem a ser otimistas.

**O que se mede.** **Certificados por casa** (cobertura) = certificados válidos ÷ alojamentos familiares (Censos 2021), por freguesia. Os certificados de casas construídas depois dos Censos ficam fora da contagem.

- No país: 28% dos alojamentos familiares, ou 40% se divididos só pelos de residência habitual.
- Freguesia mediana: 15%.

**Como, e porquê.**

1. **O que anda com o número de certificados por casa.** Compara-se com o rendimento, a parte de casas arrendadas, a construção recente, os prédios, os alojamentos vagos ou de uso secundário e a densidade. A comparação é numa escala de razões, por isso uma freguesia que passa de 10% para 20% conta o mesmo que uma que passa de 20% para 40%.
   - Juntas, estas características explicam 64–71% da variação, conforme as freguesias grandes pesem mais ou não (79% juntando o distrito).
   - As freguesias com mais arrendamento, mais construção recente e mais rendimento têm mais certificados em todas as versões.
   - Isto descreve associações, não causas.
2. **O número de certificados por casa enviesa o que os certificados mostram?** Dentro de cada freguesia, comparam-se os períodos de construção dos certificados com os dos Censos.
   - Mesmo contando só os certificados de edifícios inteiros (mais perto da unidade dos Censos), os dois períodos mais recentes dos Censos (2001–2010 e 2011–2021) pesam 10–12 pontos mais nos certificados do que nos Censos, sejam muitos ou poucos os certificados por casa. Os certificados «após 2006» são repartidos pelos períodos como na pergunta P2.
   - O efeito no vidro simples está na pergunta P2 (48% nos certificados com janelas e período descritos → 57% com o peso real de cada período).

::: details Alternativas consideradas

| Método seguido | Alternativas |
|---|---|
| Idade do parque dos Censos por edifícios, comparada com certificados de edifícios inteiros | Idade do parque por **alojamentos** (os alojamentos de cada pequena área repartidos pelos períodos dos seus edifícios), comparada com todos os certificados. Retira a ressalva da unidade, mas é também uma aproximação: supõe que os alojamentos se repartem por igual pelos edifícios de uma pequena área. *Em aberto.* |
| Quanto lugares isolados mexem no modelo: não mostrado para este modelo | Mostrar a parte do peso do maior município, o resultado sem ele, e as 10 freguesias que, sozinhas, mais mexem no resultado (distância de Cook). *Em aberto.* |

:::

**Limites.**

- Os certificados de habitação valem 10 anos (Decreto-Lei n.º 101-D/2020, art. 23.º, n.º 1, alínea b)). O ficheiro traz os certificados que a ADENE considera válidos: as notas do ficheiro (`Pressupostos.xlsx`) definem-nos como os que não foram substituídos (por correção ou por um certificado mais recente). Não dizem nada sobre o prazo de 10 anos.
- Os edifícios unifamiliares autónomos com 50 m² de área útil ou menos estão isentos de certificação (art. 18.º, n.º 2, alínea a), que remete para o art. 9.º, n.º 1), por isso as casas muito pequenas podem estar sub-representadas.
- O ficheiro não traz a data de emissão de cada certificado. O número do certificado cresce com a data de emissão: calibrado com as estatísticas mensais, os números abaixo de 25 milhões são de cerca de 2016–17 e os números a partir de 30 milhões de cerca de julho de 2021 em diante. O atlas usa-o só para agrupar certificados (janelas em falta, pergunta P1).
- Os certificados também são exigidos para financiamentos e benefícios fiscais (art. 18.º, n.º 1, alíneas f) e g)), por isso parte da cobertura vem de obras apoiadas.
- **Contagens que não batem certo.** O ficheiro (10 de fevereiro de 2026) tem 1 711 592 certificados de habitação. As estatísticas mensais contam 1 475 893 emitidos para habitação (existente, e nova ou renovada concluída) nos 120 meses anteriores, de fevereiro de 2016 a janeiro de 2026: o ficheiro tem mais 16%. A diferença aparece em 99% dos municípios (mais 8% a 20%, do percentil 10 ao 90) e também no ficheiro de serviços (231 314 contra 195 924, mais 18%). Há duas leituras possíveis: o ficheiro guarda certificados com mais de 10 anos que não foram substituídos, ou as duas fontes contam de maneira diferente. Um ajuste por município da contagem do ficheiro aos certificados emitidos antes e dentro do período não as distingue (intervalos de 95%: −0,08 a 1,11 por certificado anterior, 0,94 a 1,16 por certificado do período). Não muda nenhuma percentagem, mas na primeira leitura a cobertura fica até 16% acima da real. A perguntar à ADENE.
- Não há uma variável de vendas com que comparar o número de certificados.

---

## Classes energéticas

**Em resumo.** A página das classes energéticas e o gráfico das classes na página inicial mostram a classe energética dos certificados emitidos para casas já existentes desde julho de 2021, quando entraram em vigor as regras de cálculo atuais.

**O que se mede.** A mistura de classes energéticas dos certificados emitidos para **casas existentes**, no país e por município, a partir das estatísticas mensais da ADENE: 700 981 certificados de julho de 2021 a setembro de 2026. A página inicial mostra o último ano completo (2025). É o **fluxo** de novos certificados, não o parque.

**Porquê só desde julho de 2021.** A classe vem da razão entre a energia da casa e a de uma *versão de referência da mesma casa* (Manual SCE, Eq. 162 e Tabela 108). Uma referência mais exigente piora a classe de uma casa igual; uma menos exigente melhora-a. As regras mudaram três vezes desde 2014:

- **Janeiro de 2016, confirmada.** A classe média mensal salta +0,64 enquanto a área e o CO₂ por m² não mudam. A Portaria 349-B/2013, Tabela I.01, marcou valores de U de referência mais exigentes a partir de 31 de dezembro de 2015 (paredes na zona I1 0,50 → 0,40 W/m²·°C, coberturas 0,40 → 0,35, janelas 2,90 → 2,80).
- **Janeiro de 2017, provável.** Uma descida de 0,19 num mês; a data coincide com a Portaria 319/2016, cujos quadros não estão disponíveis.
- **Julho de 2021, conhecida.** O regime de 2020 (Decreto-Lei n.º 101-D/2020, Portaria 138-I/2021, Manual SCE) entrou em vigor a 1 de julho de 2021 e repôs os valores de U de referência de 2013 (Manual SCE, Tabela 96: paredes em I1 0,50). A classe média melhora cerca de 0,09 entre os trimestres de um e outro lado. Junho de 2021 tem também uma corrida aos certificados (15 445, contra cerca de 10 000 num mês normal).

Os certificados de antes de julho de 2021 foram classificados com outras regras, por isso não se juntam aos de depois.

**Limites.**

- É um fluxo, não o parque; a mistura de casas que mudam de mãos varia de ano para ano.
- A classe é relativa e nominal: compara a casa com uma versão de referência de si mesma, aquecida a 18 °C todo o dia durante toda a estação; as casas sem aquecimento são classificadas como se fossem aquecidas com aquecedores elétricos. Não é a energia que a família gasta.

---

## Arrendatários, rendas e preços

**Em resumo.** Duas comparações na página das casas, ambas entre territórios, não entre casas: freguesias com mais casas arrendadas face aos seus elementos fracos, e municípios com mais certificados E e F face às suas rendas e preços. Nenhuma fonte diz se uma casa certificada está arrendada, nem liga um certificado a uma renda ou a um preço.

**Arrendatários ou donos (por freguesia).**

- **Parte arrendada**: residências habituais arrendadas ÷ todas as residências habituais, por freguesia (Censos 2021, BGRI). No país, 22%.
- **Correlação**: Spearman ponderada da parte arrendada com as percentagens ajustadas da freguesia, nas freguesias mostradas nos mapas, ponderada pelos certificados; margens de 95% por reamostragem de municípios. Vidro simples: +0,16 (0,06 a 0,24); pelo menos um elemento fraco: +0,11 (−0,03 a 0,23).
- **Diferença ajustada**: mínimos quadrados ponderados da percentagem ajustada sobre a parte arrendada, com a idade dos edifícios da freguesia (partes antes de 1946, 1946–80, 1981–2000), a densidade (log) e o rendimento por contribuinte (log, 2021) como controlos; pesos = certificados, limitados ao percentil 95; erros agrupados por município. As casas arrendadas concentram-se nas cidades (Spearman com a densidade 0,69), por isso os controlos contam. Vidro simples: +2,3 pontos por cada 10 pontos a mais de casas arrendadas sem controlos, −0,6 com eles (−2,1 a 1,0). Pelo menos um elemento fraco: +1,4 sem, 0,0 com (−1,6 a 1,5).
- **Gráfico**: freguesias ordenadas pela parte arrendada e divididas em cinco grupos com o mesmo número de casas habitadas; as percentagens de cada grupo juntam todos os seus certificados.

**Rendas e preços (por município).**

- **Rendas**: INE 0012600, valor mediano das rendas por m² de novos contratos de arrendamento de alojamentos familiares, 2024 (último ano). O INE não o publica onde há poucos contratos: 29% dos municípios; ficam 205.
- **Preços**: INE 0012255, valor mediano por m² das vendas de alojamentos familiares existentes, 2024; 285 municípios.
- **Parte E/F**: certificados de casas existentes nas classes E ou F desde julho de 2021 (secção das classes energéticas).
- **Modelo**: log da renda (ou do preço) por m² sobre a parte E/F, com a parte das casas habitadas com um elemento fraco, o rendimento por contribuinte (log, 2024), a densidade (log), a idade dos edifícios e efeitos fixos de região NUTS III, para comparar cada município com os vizinhos; erros agrupados por região NUTS III. Por cada 10 pontos a mais de certificados E/F: rendas −10% (−14% a −6%), preços de casas existentes −13% (−16% a −9%). Sem os efeitos de região: −16% e −24%. Correlações de ordem sem controlos: −0,85 (rendas), −0,90 (preços).

**Limites.**

- São associações entre territórios. Uma renda municipal mais baixa onde há muitos E e F não mostra que uma casa E ou F se arrende por menos; podem restar outras diferenças entre municípios.
- As rendas são só de novos contratos e faltam onde há poucos.
- O motivo do certificado (venda ou arrendamento) não é registado, por isso não se podem separar os certificados de casas arrendadas e de casas dos donos.

---

## Onde ver

| Tema | Ficheiro |
|---|---|
| Todos os números desta página | os notebooks: [q1_q2_insulation](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q1_q2_insulation.py), [q6_q7_people](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q6_q7_people.py) (arrendatários, rendas e preços), [q8_q9_coverage_flow](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q8_q9_coverage_flow.py), e [scripts/class_mix.py](https://github.com/jgamboias/casasparaviver/blob/main/scripts/class_mix.py) para as classes energéticas |
| Todos os números citados no atlas | [site/static/data/](https://github.com/jgamboias/casasparaviver/tree/main/site/static/data) (`facts*.json`) |
| Associação dos certificados às freguesias | [pipeline/parishes.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/parishes.py), [pipeline/crosswalk_manual.csv](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/crosswalk_manual.csv) |
| Classes dos elementos | [pipeline/envelope.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/envelope.py) |
| Estimativas ajustadas, intervalos, calibração | [pipeline/stats.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/stats.py) (`eb_shares`, `eb_calibration`) |
| Cada escolha de método e o seu efeito | [sensitivity.csv](https://github.com/jgamboias/casasparaviver/blob/main/site/static/data/figures/sensitivity.csv) |
| Colunas publicadas | o dicionário de dados no atlas; notas técnicas em [README.md](https://github.com/jgamboias/casasparaviver/blob/main/site/static/data/README.md) (em inglês) |
| Reconstrução completa | [scripts/build_data.sh](https://github.com/jgamboias/casasparaviver/blob/main/scripts/build_data.sh) |
