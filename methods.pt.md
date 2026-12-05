# Como o atlas responde às suas perguntas

Esta página explica como se responde a cada pergunta do atlas. As perguntas, e onde está cada uma no atlas:

| Pergunta | Onde está no atlas |
|---|---|
| P1. Onde estão as casas mal isoladas? · P2. Quanto explica a idade das casas? | 1 As casas (e as páginas das paredes, janelas e coberturas) |
| Classes energéticas | 1 As casas (página das classes energéticas) |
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
> - **Certificado**: um certificado energético (Sistema de Certificação Energética, SCE, gerido pela ADENE) de uma casa ou de um edifício inteiro. «Casas» quer sempre dizer casas *certificadas*, e as contagens são de certificados.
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

- Os certificados de habitação valem 10 anos (Decreto-Lei n.º 101-D/2020, art. 23.º, n.º 1, alínea b)); o atlas usa só os válidos.
- Os edifícios unifamiliares autónomos com 50 m² de área útil ou menos estão isentos de certificação (art. 18.º, n.º 2, alínea a), que remete para o art. 9.º, n.º 1), por isso as casas muito pequenas podem estar sub-representadas.
- O ficheiro não traz a data de emissão de cada certificado. O número do certificado cresce com a data de emissão: calibrado com as estatísticas mensais, os números abaixo de 25 milhões são de cerca de 2016–17 e os números a partir de 30 milhões de cerca de julho de 2021 em diante. O atlas usa-o só para agrupar certificados (janelas em falta, pergunta P1).
- Os certificados também são exigidos para financiamentos e benefícios fiscais (art. 18.º, n.º 1, alíneas f) e g)), por isso parte da cobertura vem de obras apoiadas.
- **Contagens que não batem certo.** O ficheiro tem 1 711 592 certificados de habitação válidos. As estatísticas mensais contam 1 510 306 emitidos para habitação (existente, e nova ou renovada concluída) nos 10 anos até setembro de 2026. Um ficheiro de certificados válidos não devia ter mais do que os emitidos no prazo de validade. A razão não se conhece (atualizações, unidades diferentes ou validade prolongada são possíveis); não muda nenhuma percentagem, mas pesa na cobertura. A perguntar à ADENE.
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

## Onde ver

| Tema | Ficheiro |
|---|---|
| Todos os números desta página | os notebooks: [q1_q2_insulation](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q1_q2_insulation.py), [q8_q9_coverage_flow](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q8_q9_coverage_flow.py), e [scripts/class_mix.py](https://github.com/jgamboias/casasparaviver/blob/main/scripts/class_mix.py) para as classes energéticas |
| Todos os números citados no atlas | [site/static/data/](https://github.com/jgamboias/casasparaviver/tree/main/site/static/data) (`facts*.json`) |
| Associação dos certificados às freguesias | [pipeline/parishes.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/parishes.py), [pipeline/crosswalk_manual.csv](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/crosswalk_manual.csv) |
| Classes dos elementos | [pipeline/envelope.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/envelope.py) |
| Estimativas ajustadas, intervalos, calibração | [pipeline/stats.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/stats.py) (`eb_shares`, `eb_calibration`) |
| Cada escolha de método e o seu efeito | [sensitivity.csv](https://github.com/jgamboias/casasparaviver/blob/main/site/static/data/figures/sensitivity.csv) |
| Colunas publicadas | o dicionário de dados no atlas; notas técnicas em [README.md](https://github.com/jgamboias/casasparaviver/blob/main/site/static/data/README.md) (em inglês) |
| Reconstrução completa | [scripts/build_data.sh](https://github.com/jgamboias/casasparaviver/blob/main/scripts/build_data.sh) |
