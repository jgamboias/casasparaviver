# Como o atlas responde às suas perguntas

Esta página explica como se responde a cada pergunta do atlas. As nove perguntas, e onde está cada uma no atlas:

| Pergunta | Onde está no atlas |
|---|---|
| P1. Onde estão as casas mal isoladas? · P2. Quanto explica a idade das casas? | 1 As casas (e as páginas das paredes, janelas e coberturas) |
| P3. As casas das zonas mais frias estão mais isoladas? · P4. Onde estão as casas em risco de sobreaquecimento? · P5. E se os verões subirem uma classe? | 2 O clima |
| P6. O rendimento conta na renovação das casas? · P7. Quem está exposto? | 3 As pessoas |
| P9. As casas certificadas de novo estão a melhorar? | 4 A mudança |
| P8. Até onde se pode confiar nos certificados? | 5 O que os dados veem |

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

Todos os números são da versão `20261130T145725`. Os ficheiros de código estão listados, com ligações, no fim. Os termos usados no atlas estão explicados no glossário.

> **Palavras usadas aqui**
> - **Certificado**: um certificado energético (Sistema de Certificação Energética, SCE, gerido pela ADENE) de uma casa ou de um edifício inteiro. «Casas» quer sempre dizer casas *certificadas*, e as contagens são de certificados.
> - **Freguesia, município, distrito**: os três níveis administrativos usados. O atlas usa as 2936 freguesias de Portugal continental e da Madeira (limites de 2013), em 289 municípios (278 no continente, 11 na Madeira). O continente tem 18 distritos; a Madeira e o Porto Santo contam como mais dois.
> - **Zonas climáticas**: o regulamento dos edifícios põe cada lugar numa zona de inverno, de I1 (mais amena) a I3 (mais fria), e numa zona de verão, de V1 (mais amena) a V3 (mais quente). A zona depende do lugar e da altitude.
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

  Só há certificados de casas vendidas, arrendadas, construídas ou renovadas, ou certificadas por vontade própria. **Não são um recenseamento das casas.** A pergunta P8 mede que parte do parque cobrem.
- **Censos 2021 (INE, subsecções estatísticas).** Por pequena área: alojamentos, residentes, idades e edifícios por período de construção.
- **Quadros do INE.** Rendimento médio por contribuinte (2021 e 2024), sobrelotação e divisões por pessoa.
- **Estatísticas mensais de certificados (ADENE).** Certificados emitidos por mês, município e classe energética, 2014–2026. Usadas só na pergunta P9.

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

Cada certificado recebe **uma classe por elemento**: a da sua parede, cobertura ou janela principal, ou seja, o tipo que ocupa a maior área. Os empates vão para a classe pior, para que um certificado nunca conte como melhor do que os seus dados mostram.

| Elemento | Fraco quando | Nota |
|---|---|---|
| Paredes | sem isolamento | Um tipo de parede da lista dos certificados, «simples ou dupla rebocada, posterior a 1960», não diz se tem isolamento. É a parede principal de 55% dos certificados. Por isso as paredes aparecem sempre como um **intervalo**: a leitura mínima conta esse tipo como isolado, a máxima como sem isolamento. |
| Janelas | vidro simples | 23% dos certificados não descrevem janelas, mais vezes nos edifícios antigos. |
| Cobertura | sem isolamento | Só 31% dos certificados descrevem a cobertura, sobretudo moradias e últimos andares. |

Cada percentagem conta só os certificados que descrevem esse elemento. Por exemplo, o vidro simples é uma percentagem dos certificados com janelas, não de todos os certificados.

### Freguesias pequenas: estimativas ajustadas e margens de incerteza

**A ideia.** Uma freguesia com 20 certificados dá uma percentagem muito instável: o valor verdadeiro pode estar cerca de 20 pontos acima ou abaixo, o suficiente para mudar duas classes de cor no mapa. Por isso cada mapa feito a partir de certificados mostra uma **estimativa ajustada** em vez da percentagem observada.

- A estimativa é uma média ponderada da percentagem da própria freguesia e da do seu município.
- A percentagem do município pesa como se fossem cerca de 15 a 25 certificados a mais (cerca de 50 nos mapas de calor).
- Uma freguesia com 20 certificados fica, por isso, mais ou menos a meio caminho entre a sua percentagem e a do município. Uma com 2000 muda cerca de 1%.
- Tecnicamente, é um modelo beta-binomial de Bayes empírico («shrinkage»).

Os mapas que não vêm de certificados (rendimento, idade, cobertura) não são ajustados.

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
| **B. Que alvo se usa quando o distrito tem menos de 3 freguesias com dados?** *Em aberto.* | A percentagem nacional. Hoje isto afeta uma freguesia num mapa: Bacelo e Senhora da Saúde (Évora), em «Se a V2 aquecer». É a única freguesia do seu distrito com casas avaliáveis na zona de verão V2. A sua estimativa é 0,05% (intervalo 0,03–0,07%); a percentagem observada é 0,17% (1 de 573 casas avaliáveis). | (1) Usar a percentagem da própria freguesia: o valor passa a 0,17%, o que quebra a regra de que uma freguesia nunca é puxada para si própria. (2) Usar um distrito vizinho: precisa de uma regra para escolher qual. (3) Marcar a freguesia como «não se aplica»: deixa em branco uma freguesia que tem dados. |
| **C. Quanta incerteza se admite na percentagem do município?** *Em aberto.* | A percentagem do município é recalculada muitas vezes a partir das suas freguesias, sorteadas de novo. Com poucas freguesias, isso faz a percentagem parecer menos incerta do que é: com 3 freguesias, cerca de um quinto menos. Por isso a dispersão é aumentada por √(G/(G−1)), em que G é o número de freguesias com dados no município (ou no distrito, quando é esse o alvo). Só alarga os intervalos nos municípios com poucas freguesias; o efeito nos mapas é pequeno. | Retirar este aumento e aceitar intervalos um pouco mais estreitos nos municípios com poucas freguesias. |
| **D. Com que frequência se testa o método?** *Em aberto.* | Uma verificação da calibração, para o vidro simples. | **Uma verificação por mapa** feito a partir de certificados: paredes, coberturas, elemento fraco, paredes nas zonas frias e os três mapas de calor. Verifica que os intervalos são honestos *se o modelo estiver certo*; não pode mostrar que o modelo está errado para um indicador. O problema dos mapas de calor (pergunta P4) era deste segundo tipo, e foi detetado comparando as estimativas com os limites das zonas. |

:::

---

## P1. Onde estão as casas mal isoladas?

**Em resumo.** Para cada freguesia, contámos quantos certificados descrevem paredes sem isolamento, vidro simples ou cobertura sem isolamento, entre os que descrevem esse elemento. Nas freguesias com poucos certificados, o valor é puxado para o do município, para evitar extremos por acaso. As paredes têm dois valores porque um tipo de parede muito comum não diz se tem isolamento.

**O que se mede.** Por freguesia, quatro percentagens de certificados:

- paredes sem isolamento (leitura mínima e máxima);
- vidro simples;
- cobertura sem isolamento;
- pelo menos um elemento fraco.

**Como, e porquê.**

1. Cada percentagem conta só os certificados que descrevem esse elemento.
2. Os mapas mostram a estimativa ajustada com a sua margem de incerteza (intervalo de 95%). A percentagem observada de cada freguesia está nos dados para descarregar; considera-se fiável a partir de 30 certificados.
3. No país:
   - vidro simples 44%;
   - coberturas sem isolamento 62%;
   - paredes sem isolamento de 21% (leitura mínima) a 75% (leitura máxima);
   - pelo menos um elemento fraco 55–77%.
4. **Uma classe por certificado: o tipo de elemento com maior área.** Para o vidro simples calcularam-se outras duas leituras: pela área (44,4%, igual) e «alguma janela de vidro simples» (46,8%). Não foram calculadas para paredes nem coberturas.
5. **As janelas em falta não são preenchidas.** Preenchê-las a partir de certificados da mesma freguesia e período muda o vidro simples em menos de 0,1 pontos.
6. **A Madeira é um caso à parte nas paredes.** Os seus peritos quase não usam o tipo de parede ambíguo, o que faz a sua leitura mínima parecer pior. O texto do atlas di-lo.

::: details Alternativas consideradas

| Método seguido | Alternativas |
|---|---|
| Classe do elemento com maior área | Para o vidro simples: percentagem ponderada pela área, e «alguma janela de vidro simples». *Mantidas como verificação.* |
| Janelas em falta deixadas de fora | Janelas em falta preenchidas por freguesia × período (publicado numa coluna à parte). *Mantida como verificação.* |

:::

**Limites.**

- São certificados, não casas.
- A cobertura só está descrita em um terço dos certificados.
- Os certificados sem janelas também têm paredes piores do que os outros da mesma idade (1961–2005: 16–34% sem isolamento contra 12–19%). Se as janelas também forem piores, o vidro simples está subestimado. Preenchê-las muda o valor em menos de 0,1 pontos, mas isso pressupõe que são como as descritas.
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
   - O tipo de parede ambíguo fica de fora em ambos.
6. **Os quatro grupos de idade dos edifícios aguentam-se?** Os grupos são: alvenaria antes de 1960, estrutura de betão 1961–80, parede dupla 1981–2005, e depois de 2005.
   - Os quatro grupos explicam 60% das diferenças entre períodos no vidro e 90% nas coberturas.
   - As paredes não os podem testar, porque os tipos de parede são definidos pela idade.
   - Os certificados não confirmam o grupo «parede dupla» de 1981–2005: 60–80% das suas paredes estão descritas com o tipo ambíguo, e o vidro simples muda muito dentro dele (67% em 1991–95, 15% em 2001–05).
7. **Reponderar pelo parque dos Censos.** Os certificados representam mais as casas recentes. Por isso a taxa de cada freguesia por período é reponderada pelo número de edifícios dos Censos em cada um dos seus cinco períodos, usando a taxa do município ou do distrito quando a freguesia tem poucos certificados num período.
   - O vidro simples nos certificados que descrevem as janelas e o período de construção, de casas construídas antes dos Censos, é 47% (44% em todos os certificados que descrevem as janelas).
   - Reponderado pela idade do parque dos Censos é 57%: 56,6% por edifícios, 56,3% por alojamentos.
   - Da diferença face aos 44% do valor nacional, 2,6 pontos vêm de deixar de fora as casas posteriores aos Censos, 9,3 de que períodos são certificados, e 0,3 de contar edifícios em vez de alojamentos.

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

## P3. As casas das zonas mais frias estão mais isoladas?

**Em resumo.** Comparámos as paredes nas zonas de inverno mais frio com as da zona amena, em casas da mesma idade. As paredes estão sem isolamento quase tantas vezes nas zonas frias como na zona amena: as casas certificadas das zonas frias não estão mais isoladas.

**O que se mede.** Paredes sem isolamento nos certificados da zona de inverno I3, a mais fria. Junta-se também I2 + I3, porque a I3 tem só 2,7% dos certificados (45 969).

**Como, e porquê.**

1. **O parque adaptou-se ao frio?** Comparam-se as percentagens por zona de inverno. As taxas de cada zona são reponderadas para a mesma mistura nacional de períodos de construção, para que o parque mais antigo do interior não comande a comparação. A Madeira fica de fora pela forma como os seus peritos descrevem as paredes.
   - Resposta: no continente, as casas certificadas não estão mais isoladas nas zonas frias.
   - As paredes não têm isolamento em 20–74% das casas em I2 + I3, contra 19–76% em I1.
2. **Por freguesia.** O mapa mostra a percentagem de paredes sem isolamento nos certificados das zonas I2 ou I3 (leitura máxima: o tipo de parede ambíguo conta como sem isolamento), ajustada como os mapas da pergunta 1.
   - A I3 sozinha tem poucos certificados para um mapa: 298 freguesias têm 30 ou mais.
   - As freguesias sem certificados nas zonas frias são **«não se aplica»** e ficam em branco, o que é diferente de «poucos dados».

**Nota.** Se um dia se acrescentar um mapa só da I3, deve ser feito como os mapas de calor (pergunta P4), porque aí a zona limitaria o valor.

**Limites.** Uma freguesia pode ter duas zonas, por causa da altitude.

---

## P4. Onde estão as casas em risco de sobreaquecimento?

**Em resumo.** Uma casa conta como em risco de sobreaquecimento quando junta cobertura sem isolamento, mais vidro virado ao sol do que metade das casas do mesmo tipo e uma zona de verão quente. Só se pode avaliar nos certificados que descrevem a cobertura e para onde estão viradas as janelas, sobretudo moradias e últimos andares. O resultado depende muito do que conta como «muito vidro».

**O que se mede.** Um certificado está **em risco** quando se juntam as três coisas:

- a cobertura principal não tem isolamento;
- o vidro virado a sul, sudoeste e poente é igual ou superior à mediana do seu tipo de edifício (4,9 m² nas moradias, 3,6 m² nos apartamentos);
- está numa zona de verão quente: V2 ou V3 (só V3, na versão estrita).

O risco só se pode avaliar quando estão descritas a cobertura e janelas orientadas: 22% dos certificados, sobretudo moradias e últimos andares. Destes, 28% estão em risco no país, e 13% na V3.

**Como, e porquê.**

1. **O «vidro acima do típico» depende do tipo de edifício.** As moradias têm mais vidro do que os apartamentos, por isso um limiar nacional único apanharia sobretudo moradias. As janelas sem orientação são tratadas escalando a parte orientada a sul e poente para o total de vidro do certificado.
2. **Sensibilidade.** As freguesias com muitas coberturas sem isolamento (antigas, rurais) costumam ter janelas pequenas. As freguesias com janelas grandes (recentes) costumam ter a cobertura isolada (ρ −0,71).
   - Um critério que exige as duas coisas apanha as freguesias do meio, e pequenas mudanças no limiar mudam quais.
   - Em cinco variantes do limiar, a percentagem nacional vai de 20% a 30%, e as ordenações das freguesias concordam com a principal com ρ de 0,50 a 0,96.
3. **Por freguesia, respeitando a zona climática.** A zona é dada pelo lugar e pela altitude, não pelo acaso, por isso uma freguesia cujas casas avaliáveis estão todas na zona amena V1 não pode ter risco. A percentagem é por isso dividida em duas:
   - (parte das casas avaliáveis em V2/V3) × (parte em risco entre elas);
   - só a segunda parte é ajustada para o município, e a parte da zona é a observada;
   - nenhuma freguesia pode mostrar mais risco do que a sua mistura de zonas permite;
   - as freguesias com todas as casas avaliáveis na V1 (por exemplo Folgosinho e Sabugueiro) são **«não se aplica»**.

::: details Alternativas consideradas

| | Método seguido | Alternativas |
|---|---|---|
| Limiar de «muito vidro» | Mediana do tipo de edifício, sobre a área escalada | Mediana nacional (bruta ou escalada), terço superior, «metade de todo o vidro virado a sul ou poente». *Mantidas como verificação.* |
| Freguesias com muito poucos certificados na zona. *Em aberto.* | Quando uma freguesia tem um só certificado na zona e a taxa do seu município está perto de 0% ou de 100%, a distribuição da estimativa é tão assimétrica que a sua média (o valor publicado) fica fora do seu próprio intervalo de 95%. O intervalo é **alargado para conter a estimativa**. Freguesias afetadas: 3 visíveis em «Se a V2 aquecer», e 6 na versão estrita (que não tem mapa); todos os valores abaixo de 0,25%. Quatro freguesias da versão estrita, todas em Vila Nova de Gaia, têm um intervalo de largura zero. | (1) Publicar a **mediana** em vez da média como estimativa, para todas as freguesias. A mediana está sempre dentro do intervalo, mas todos os valores mudariam um pouco, e as estimativas deixariam de somar exatamente as contagens de certificados. (2) Esconder as freguesias com poucos certificados na zona: com um limiar de 5, desapareceriam 120 das 1563 freguesias agora visíveis em «Se a V2 aquecer». (3) Aliviar a regra do atlas «estimativa dentro do seu intervalo»: o atlas mostraria então uma estimativa fora do seu próprio intervalo nestas freguesias. |

:::

**Limites.**

- O critério descreve só moradias e últimos andares.
- As sombras não são utilizáveis nos dados.
- O critério é sensível ao seu limiar.

---

## P5. E se os verões subirem uma classe?

**Em resumo.** Passámos cada casa para a zona de verão seguinte e voltámos a contar. É um exercício sobre as zonas de hoje, não uma previsão do clima.

**O que se mede.** A zona de verão de cada certificado sobe uma classe (V1→V2, V2→V3; a V3 fica V3), e recalcula-se o critério da pergunta P4.

**No que dá.** Subir todas as zonas uma classe transforma a V2 em V3. Por isso as casas que passariam a contar como «em risco na zona mais quente» são exatamente as casas em risco hoje na V2: 59 356 certificados, que se juntariam aos 48 232 já em risco na V3. Na definição mais larga (V2 ou V3), só podem entrar casas que hoje estão na V1: 1345 certificados. O atlas apresenta-o assim: um exercício sobre as zonas de hoje, não uma previsão.

::: details Alternativas consideradas

| Método seguido | Alternativas |
|---|---|
| Subir uma classe as zonas de hoje | Um cenário de aquecimento real: mudar as temperaturas de verão de referência do regulamento (+1 °C, +2 °C, por região e altitude) e medir a distância de cada lugar a cada limiar. *Posto de parte:* esses quadros não estão disponíveis. |

:::

**Limites.** A V3 não tem classe acima, por isso os sítios mais quentes não podem piorar neste exercício.

---

## P6. O rendimento conta na renovação das casas?

**Em resumo.** Comparámos o rendimento das freguesias com o número de elementos fracos das casas e com o número de casas antigas melhoradas. As freguesias mais ricas têm quase tantos elementos fracos como as mais pobres, mas mais casas antigas com um elemento melhorado (um máximo).

**O que se mede.** O rendimento médio por contribuinte da freguesia (2021) face a duas coisas:

- o **nível** de elementos fracos;
- as **melhorias das casas antigas**: casas anteriores a 1961 com um elemento melhorado, que é o que quer dizer «ser arranjada».

**Como, e porquê.**

1. **Correlações de ordens**, no país e dentro de cada distrito. A versão dentro do distrito retira os contrastes norte/sul e litoral/interior. Os intervalos vêm de sortear municípios inteiros, porque as freguesias vizinhas se parecem.
   - Os níveis quase não seguem o rendimento: vidro simples −0,08.
   - As melhorias seguem: janelas +0,22, paredes +0,25, coberturas +0,47.
2. **Uma regressão** das melhorias das janelas sobre o rendimento.
   - Compara freguesias do mesmo distrito e de densidade semelhante.
   - Usa as 593 freguesias com pelo menos 30 certificados anteriores a 1961 com janelas.
   - **Pesos.** As grandes freguesias urbanas têm muitos certificados. Pesadas pelo número de certificados, as 21 freguesias de Lisboa tinham um terço do peso. Por isso nenhuma freguesia conta mais do que a freguesia no percentil 95 do número de certificados.
   - **Resultado.** Mais 10% de rendimento andam com cerca de mais 2 pontos percentuais de casas antigas com janelas melhoradas, por exemplo 36% em vez de 34% (intervalo de 95% de 1,0 a 2,4). Com outros pesos dá entre 1,3 e 2,1 pontos. O sentido mantém-se em todas as versões; o tamanho depende de quanto pesam as cidades.
3. **Décimos de rendimento dos residentes.** As freguesias são ordenadas pelo rendimento e cortadas em dez grupos com a mesma população, juntando todos os seus certificados.
   - As melhorias das janelas ficam em 29–35% nos oito décimos mais pobres, e chegam a 38% e 50% nos dois mais ricos.
   - As melhorias das coberturas vão de 13% a 30% (37% no nono décimo).
4. **Exceções.** Freguesias ricas com vidro fraco (144) e freguesias pobres com bom vidro (62). Uma freguesia só conta quando todo o seu intervalo está no seu terço de vidro.
5. **Residentes em freguesias com muito vidro simples, por quarto de rendimento** (do mais baixo ao mais alto): 30%, 32%, 47% e 24%, com intervalos.

::: details Alternativas consideradas

| | Método seguido | Alternativas |
|---|---|---|
| Pesos da regressão. *Em aberto.* | Número de certificados, limitado ao percentil 95. As versões sem pesos, com raiz quadrada, sem limite e sem Lisboa ficam como verificação. | Fazer de outro peso o principal, ou dar só o intervalo de resultados. |
| Ver quanto lugares isolados mexem no resultado. *Em aberto.* | Nesta regressão: a parte do peso do maior município, o resultado sem ele, e o valor do meio dos resultados sorteados. | Mostrar também as 10 freguesias que, sozinhas, mais mexem no resultado (distância de Cook), nesta regressão e no modelo de cobertura da pergunta P8, e o modelo da pergunta P8 sem o seu maior município. |
| Ressalva no texto do atlas | «São máximos: só cerca de metade destes certificados descreve as janelas, e cerca de 40% a cobertura, e as casas antigas que as descrevem podem ser justamente as que foram renovadas.» A parte da cobertura (39,9% dos certificados anteriores a 1961 descrevem a cobertura) é um número publicado. | A versão anterior falava só das janelas. *Substituída.* |

:::

**Limites.**

- São coincidências no território, não prova de que sejam as mesmas pessoas a viver nestas casas.
- O rendimento é uma média por contribuinte, não por família; a mediana está em segredo estatístico na maioria das freguesias.
- As percentagens de melhoria são máximos.

---

## P7. Quem está exposto?

**Em resumo.** Verificámos se as pessoas mais velhas e as famílias em casas sobrelotadas vivem sobretudo nas freguesias com as casas mais fracas. Vivem lá quase na mesma proporção que o resto da população, talvez um pouco mais.

**O que se mede.** As pessoas com 65 ou mais anos, e os agregados sobrelotados, concentram-se onde as casas estão mais mal isoladas (frio) ou têm mais risco de sobreaquecer (calor)?

**Como, e porquê.**

1. **Correlações de ordens** de cada camada da população com cada indicador, no país e dentro do distrito. Os residentes mais velhos vivem em edifícios mais velhos: a percentagem de pessoas com 65 ou mais anos tem ρ 0,60 com o vidro simples *esperado pela idade dos edifícios*, contra 0,46 com o observado.
2. **Mais ou menos representados no quinto mais alto.** As freguesias são ordenadas pela estimativa ajustada, para que as pequenas não encham o topo.
   - O quinto de freguesias com mais vidro simples estimado tem 18,5% de todos os residentes e 19,9% das pessoas com mais de 65 anos. A razão é 1,08 (intervalo de 95% de 1,00 a 1,17): quase o mesmo, ou um pouco mais.
   - Agregados sobrelotados: razão 1,14.
   - No risco de calor, as pessoas com mais de 65 anos distribuem-se como as outras: razão 0,99.
3. **Mapas de duas variáveis** (terços × terços): 65+ × risco de calor, e rendimento × vidro simples.

::: details Alternativas consideradas

| Método seguido | Alternativas |
|---|---|
| Quinto mais alto das freguesias visíveis, ordenadas pelas estimativas | Outros cortes (décimo mais alto, terço mais alto). *Em aberto.* Ordenar pelas percentagens observadas. *Posto de parte:* era o método anterior, e as freguesias pequenas enchiam o topo. |

:::

**Limites.**

- São coincidências no território, não prova de que sejam as mesmas pessoas a viver nas casas menos isoladas.
- As freguesias vizinhas são parecidas (uma verificação espacial confirma-o com força), por isso os intervalos vêm de sortear municípios inteiros.

---

## P8. Até onde se pode confiar nos certificados?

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
   - Mesmo contando só os certificados de edifícios inteiros (mais perto da unidade dos Censos), os dois períodos mais recentes dos Censos (2001–2010 e 2011–2021) pesam 12–13 pontos mais nos certificados do que nos Censos, sejam muitos ou poucos os certificados por casa.
   - O efeito no vidro simples está na pergunta P2 (47% nos certificados com janelas e período descritos → 57% com o peso real de cada período).

::: details Alternativas consideradas

| Método seguido | Alternativas |
|---|---|
| Idade do parque dos Censos por edifícios, comparada com certificados de edifícios inteiros | Idade do parque por **alojamentos** (os alojamentos de cada pequena área repartidos pelos períodos dos seus edifícios), comparada com todos os certificados. Retira a ressalva da unidade, mas é também uma aproximação: supõe que os alojamentos se repartem por igual pelos edifícios de uma pequena área. *Em aberto.* |
| Quanto lugares isolados mexem no modelo: não mostrado para este modelo | Ver pergunta P6. *Em aberto.* |

:::

**Limites.**

- Os certificados de habitação valem 10 anos (Decreto-Lei n.º 101-D/2020, art. 23.º, n.º 1, alínea b)); o atlas usa só os válidos.
- Os edifícios unifamiliares autónomos com 50 m² de área útil ou menos estão isentos de certificação (art. 18.º, n.º 2, alínea a), que remete para o art. 9.º, n.º 1), por isso as casas muito pequenas podem estar sub-representadas.
- O ficheiro não traz a data de emissão de cada certificado.
- Não há uma variável de vendas com que comparar o número de certificados.

---

## P9. As casas certificadas de novo estão a melhorar?

**Em resumo.** Seguimos a classe energética dos certificados emitidos em cada ano para casas já existentes. A classe média melhora cerca de 0,027 classes por ano: a este ritmo, uma classe em cerca de 37 anos. A maior parte dos municípios não mostra uma tendência clara.

**O que se mede.** A mistura de classes energéticas dos certificados emitidos em cada ano para **casas existentes**, 2014–2026, no país e por município. As classes valem A+ = 1 … F = 8. É o **fluxo** de novos certificados, não o parque.

**Como, e porquê.**

1. **Quebras na série.** A classe média mensal salta em janeiro de 2016 e em janeiro de 2017, enquanto a área e o CO₂ por m² não mudam.
   - As datas coincidem com duas alterações das regras de cálculo do regulamento (Portaria 379-A/2015 e Portaria 319/2016).
   - Por isso são provavelmente mudanças de método, não das casas. É provável, não confirmado.
   - As tendências só se calculam depois da última quebra: 2017–2025.
2. **Tendência no país.**
   - Entre 2017 e 2025, os certificados nas classes boas (A+ a B-) passaram de 10% para 13%, e os das classes fracas (E–F) de 33% para 30%.
   - A classe média melhorou cerca de 0,027 classes por ano, mais ou menos uma classe em 37 anos.
   - Ter em conta o tamanho menor das casas certificadas nos últimos anos, e a região, quase não muda isto.
3. **Por município.** Uma tendência linear ponderada da classe média anual.
   - A sua incerteza é a maior de duas estimativas: uma pelos tamanhos das amostras, outra pela dispersão de ano para ano.
   - Os municípios precisam de pelo menos 30 certificados em todos os anos.
   - Um município só está «a melhorar» ou «a piorar» quando o seu intervalo de 95% exclui o zero: 64 a melhorar, 6 a piorar, 184 sem tendência clara. Cerca de 13 seriam assinalados só por acaso.
   - O mapa mostra a classe de cada município (a melhorar, a piorar, sem tendência clara). A tendência ajustada para a nacional está no ficheiro de dados (`slope_eb`).

::: details Alternativas consideradas

| Método seguido | Alternativas |
|---|---|
| Tendência linear ponderada da classe média, com incerteza conservadora | Um **modelo ordinal**, que trata as classes como categorias ordenadas em vez de números de 1 a 8; é o modelo habitual para contagens por classe. Precisa de bastante código novo. As frases sobre o país mudariam pouco; o mapa por município teria tendências mais bem fundadas. *Em aberto.* |

:::

**Limites.**

- É um fluxo, não o parque; a mistura de casas que mudam de mãos varia de ano para ano.
- A causa das duas quebras ainda tem de ser confirmada nas alterações.
- 2026 está incompleto.

---

## Onde ver

| Tema | Ficheiro |
|---|---|
| Todos os números desta página | os quatro notebooks: [q1_q2_insulation](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q1_q2_insulation.py), [q3_q5_climate](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q3_q5_climate.py), [q6_q7_people](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q6_q7_people.py), [q8_q9_coverage_flow](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q8_q9_coverage_flow.py) |
| Todos os números citados no atlas | [site/static/data/](https://github.com/jgamboias/casasparaviver/tree/main/site/static/data) (`facts*.json`) |
| Associação dos certificados às freguesias | [pipeline/parishes.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/parishes.py), [pipeline/crosswalk_manual.csv](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/crosswalk_manual.csv) |
| Classes dos elementos | [pipeline/envelope.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/envelope.py) |
| Estimativas ajustadas, intervalos, calibração | [pipeline/stats.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/stats.py) (`eb_shares`, `eb_calibration`) |
| Cada escolha de método e o seu efeito | [sensitivity.csv](https://github.com/jgamboias/casasparaviver/blob/main/site/static/data/figures/sensitivity.csv) |
| Colunas publicadas | o dicionário de dados no atlas; notas técnicas em [README.md](https://github.com/jgamboias/casasparaviver/blob/main/site/static/data/README.md) (em inglês) |
| Reconstrução completa | [scripts/build_data.sh](https://github.com/jgamboias/casasparaviver/blob/main/scripts/build_data.sh) |
