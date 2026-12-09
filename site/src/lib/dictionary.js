// The public data dictionary: what each column of the downloadable parish files means, in plain words.
// One row per column or column family (`<x>` stands for an indicator name). Shares are 0–1.
// The technical notes for re-users stay in static/data/README.md.
const share = { pt: 'proporção (0–1; 0,25 = 25%)', en: 'share (0–1; 0.25 = 25%)' };
const pp = { pt: 'diferença de proporções (0,05 = 5 pontos percentuais)', en: 'difference of shares (0.05 = 5 percentage points)' };
const count = { pt: 'número', en: 'count' };
const flag = { pt: 'verdadeiro/falso', en: 'true/false' };
const text = { pt: 'texto', en: 'text' };
const eur = { pt: 'euros', en: 'euros' };

const COMMON = [
  ['code', 'código INE da freguesia (2013, 6 caracteres)', 'INE parish code (2013, 6 characters)', text],
  ['name', 'nome da freguesia', 'parish name', text],
  ['mun_code', 'código do município (os 4 primeiros caracteres de code)', 'municipality code (the first 4 characters of code)', text]
];

const ADJUSTED = [
  ['<x>_eb', 'a mesma percentagem, estimativa ajustada: nas freguesias com poucos certificados, puxada para a do município (ver Método)',
    'the same share, adjusted estimate: in parishes with few certificates, pulled toward the municipality’s (see Method)', share],
  ['<x>_lo, <x>_hi', 'margem de incerteza de 95% da estimativa ajustada', '95% uncertainty range of the adjusted estimate', share],
  ['show_<x>_eb', 'verdadeiro se a freguesia tem certificados suficientes para o mapa (15 ou mais)',
    'true if the parish has enough certificates for the map (15 or more)', flag],
  ['show_<x>', 'verdadeiro se a percentagem observada, sozinha, é utilizável (30 certificados ou mais)',
    'true if the observed share is usable on its own (30 certificates or more)', flag]
];

export const DICTIONARY = [
  {
    file: 'parish_q1q2.csv', key: 'q1q2',
    pt: 'Isolamento por freguesia (As casas)',
    en: 'Insulation by parish (The homes)',
    rows: [
      ...COMMON,
      ['wall_uninsulated_high', 'percentagem de certificados cuja parede principal não tem isolamento considerado no certificado (registada sem isolamento ou com o tipo de parede por defeito, que o Manual SCE trata como sem isolamento)',
        'share of certificates whose main wall has no insulation credited in the certificate (recorded as uninsulated, or the default wall type, which the Manual SCE treats as uninsulated)', share],
      ['wall_uninsulated_low', 'parte da anterior: paredes registadas explicitamente sem isolamento', 'part of the above: walls recorded explicitly as uninsulated', share],
      ['wall_ambiguous', 'parte da anterior: paredes com o tipo por defeito («simples ou dupla», sem isolamento)', 'part of the above: walls of the default type ("single or double", uninsulated)', share],
      ['wall_uninsulated_known', 'paredes sem isolamento, só entre as paredes de tipo explícito', 'uninsulated walls, among walls of an explicit type only', share],
      ['glass_single', 'percentagem de certificados com vidro simples na janela principal, entre os que descrevem janelas',
        'share of certificates with single glazing in the main window, among those that describe windows', share],
      ['roof_uninsulated', 'percentagem de certificados com a cobertura principal sem isolamento, entre os que descrevem a cobertura',
        'share of certificates with an uninsulated main roof, among those that describe a roof', share],
      ['any_weak_high', 'percentagem de certificados com pelo menos um elemento fraco (parede sem isolamento considerado, vidro simples ou cobertura sem isolamento)',
        'share of certificates with at least one weak element (wall without credited insulation, single glazing or uninsulated roof)', share],
      ['any_weak_low', 'o mesmo, contando só as paredes registadas explicitamente sem isolamento', 'the same, counting only walls recorded explicitly as uninsulated', share],
      ['glass_coverage, roof_coverage', 'percentagem de certificados que descrevem janelas / cobertura', 'share of certificates that describe windows / a roof', share],
      ['n', 'certificados da freguesia', 'certificates in the parish', count],
      ['n_wall, n_glass, n_roof, n_any', 'certificados que descrevem paredes, janelas, cobertura, algum destes', 'certificates that describe walls, windows, a roof, any of these', count],
      ...ADJUSTED,
      ['glass_single_imputed', 'vidro simples com as janelas em falta preenchidas pela freguesia e período (verificação)',
        'single glazing with missing windows filled in by parish and period (a check)', share],
      ['<x>_stock', 'a percentagem reponderada pela idade dos edifícios dos Censos (em branco se a cobertura dos períodos for inferior a 80%)',
        're-weighted to the age of the census buildings (blank when period coverage is under 80%)', share],
      ['<x>_stock_coverage', 'parte dos edifícios dos Censos com uma taxa por período disponível', 'share of census buildings with a rate per period available', share],
      ['glass_single_raked', 'vidro simples ajustado à idade e ao tamanho dos edifícios dos Censos', 'single glazing adjusted to the census age and building size', share],
      ['<x>_expected', 'o que a freguesia teria se cada casa tivesse a taxa nacional do seu período de construção',
        'what the parish would have if every home had the national rate for its construction period', share],
      ['<x>_resid', 'observado menos esperado pela idade («face à idade»)', 'observed minus expected from age ("allowing for age")', pp],
      ['<x>_resid_eb, <x>_resid_lo, <x>_resid_hi', 'a mesma diferença, estimativa ajustada (puxada para zero nas freguesias pequenas) e margem de incerteza de 95%',
        'the same difference, adjusted estimate (pulled toward zero in small parishes) and 95% uncertainty range', pp],
      ['n_<x>_resid, show_<x>_resid_eb', 'certificados com o elemento e o período de construção; verdadeiro a partir de 15',
        'certificates with the element and construction period; true from 15', count],
      ['<x>_age_effect_pp, _lo, _hi', 'diferença da freguesia face ao que o período e o tipo de edifício preveem, modelo com município e freguesia (pontos percentuais)',
        'the parish’s difference from what period and building type predict, model with municipality and parish (percentage points)', { pt: 'pontos percentuais', en: 'percentage points' }],
      ['old_upgraded_<e>', 'casas anteriores a 1961 com o elemento melhorado (vidro duplo, parede ou cobertura isolada); máximos', 'pre-1961 homes with an upgraded element; upper bounds', share],
      ['new_poor_<e>', 'casas posteriores a 1990 em que esse elemento é fraco', 'post-1990 homes where that element is weak', share],
      ['k_*, n_* (coortes)', 'contagens por coorte, sem máscara, para agregar', 'cohort counts, unmasked, for pooling', count],
      ['homes_rh', 'casas habitadas (alojamentos de residência habitual, Censos 2021)', 'homes lived in (habitual residences, 2021 census)', count],
      ['homes_<x>', 'estimativa do número de casas habitadas com o problema: a percentagem reponderada pela idade das casas dos Censos × as casas habitadas (em branco quando a percentagem reponderada não é publicada); para glass_single, wall_uninsulated_high, wall_uninsulated_low, roof_uninsulated, any_weak_high, any_weak_low',
        'estimated number of homes lived in with the problem: the share re-weighted to the age of the census homes × the homes lived in (blank where the re-weighted share is not published); for glass_single, wall_uninsulated_high, wall_uninsulated_low, roof_uninsulated, any_weak_high, any_weak_low', count],
      ['homes_<x>_lo, homes_<x>_hi', 'margem de incerteza aproximada de 95% desse número', 'approximate 95% uncertainty range of that number', count],
      ['share_weak_multi_lo, share_weak_multi_hi', 'das casas habitadas com pelo menos um elemento fraco, a parte em edifícios com 3 ou mais alojamentos (mínimo e máximo: os Censos contam os edifícios por tamanho, não as casas)',
        'of the homes lived in with at least one weak element, the share in buildings with 3 or more dwellings (lowest and highest: the census counts buildings by size, not homes)', share],
      ['homes_any_weak_multi_lo, homes_any_weak_multi_hi', 'o mesmo, em número de casas', 'the same, as a number of homes', count]
    ]
  },
  {
    file: 'parish_q3q5.csv', key: 'q3q5',
    pt: 'Clima: frio e sobreaquecimento (O clima)',
    en: 'Climate: cold and overheating (The climate)',
    rows: [
      ...COMMON,
      ['zone_winter, zone_summer', 'zona climática de inverno (I1–I3) e de verão (V1–V3) mais comum na freguesia', 'most common winter (I1–I3) and summer (V1–V3) zone in the parish', text],
      ['zone_winter_share, zone_summer_share', 'percentagem de certificados nessa zona', 'share of certificates in that zone', share],
      ['share_i3, share_i2i3, share_v3, share_v1', 'percentagem de certificados nas zonas indicadas', 'share of certificates in the zones named', share],
      ['i3_*, i23_*', 'paredes sem isolamento (_wall_high: no certificado, com o tipo por defeito; _wall_low: registadas sem isolamento) e vidro simples, só nos certificados das zonas I3 / I2 e I3',
        'uninsulated walls (_wall_high: in the certificate, with the default type; _wall_low: recorded as uninsulated) and single glazing, only among certificates in zone I3 / zones I2 and I3', share],
      ['na_i3, na_i23', 'verdadeiro se a freguesia não tem certificados nessas zonas (não se aplica)', 'true if the parish has no certificates in those zones (not applicable)', flag],
      ['heat_risk', 'percentagem de certificados em risco de sobreaquecimento (cobertura sem isolamento, janelas com exposição solar de verão alta, zona V2 ou V3), entre os que descrevem cobertura e janelas orientadas',
        'share of certificates at risk of overheating (uninsulated roof, windows with high summer solar exposure, zone V2 or V3), among those that describe a roof and oriented windows', share],
      ['heat_risk_strict', 'o mesmo, só na zona V3', 'the same, zone V3 only', share],
      ['heat_v2_exposed', 'certificados da zona V2 que passariam ao risco mais alto se os verões da V2 aquecessem', 'zone V2 certificates that would move to the highest risk if V2 summers warmed', share],
      ['*_count, n_heat_risk', 'contagens de certificados em risco e certificados avaliáveis', 'counts of certificates at risk and of assessable certificates', count],
      ...ADJUSTED,
      ['n_zone_*', 'certificados avaliáveis nas zonas que contam para cada indicador', 'assessable certificates in the zones each indicator counts', count],
      ['na_heat_risk, na_heat_v2, na_heat_v3', 'verdadeiro quando o indicador não se aplica (por exemplo, todas as casas avaliáveis na V1)', 'true when the indicator does not apply (e.g. every assessable home in V1)', flag]
    ]
  },
  {
    file: 'parish_q6q7.csv', key: 'q6q7',
    pt: 'Pessoas: rendimento, idade e sobrelotação (As pessoas)',
    en: 'People: income, age and overcrowding (The people)',
    rows: [
      ...COMMON,
      ['income_2021, income_2024', 'rendimento bruto declarado por contribuinte, média da freguesia', 'gross declared income per taxpayer, parish mean', eur],
      ['households, overcrowded', 'alojamentos de residência habitual e os sobrelotados (Censos 2021)', 'main homes and overcrowded ones (2021 census)', count],
      ['overcrowded_share', 'parte dos alojamentos de residência habitual sobrelotados', 'share of main homes that are overcrowded', share],
      ['under1_room_share', 'residentes em casas com menos de uma divisão por pessoa', 'residents in homes with less than one room per person', share],
      ['residents, residents_65', 'residentes e residentes com 65 ou mais anos (Censos 2021)', 'residents and residents aged 65 or over (2021 census)', count],
      ['over65_share', 'parte dos residentes com 65 ou mais anos', 'share of residents aged 65 or over', share],
      ['bivar_income_glass', 'classe 0–8: terço de rendimento × 3 + terço de vidro simples', 'class 0–8: income third × 3 + single-glazing third', count],
      ['bivar_income_glass_sure', 'a mesma, só quando o terço de vidro simples é certo a 95%', 'the same, only when the glazing third is certain at 95%', count],
      ['bivar_65_heat', 'classe 0–8: terço de residentes com 65+ × 3 + terço de risco de sobreaquecimento', 'class 0–8: aged-65+ third × 3 + overheating-risk third', count],
      ['rented_share', 'parte das casas de residência habitual que são arrendadas (Censos 2021)', 'share of main homes that are rented (2021 census)', share],
      ['bivar_rent_glass', 'classe 0–8: terço de casas arrendadas × 3 + terço de vidro simples', 'class 0–8: rented-homes third × 3 + single-glazing third', count]
    ]
  },
  {
    file: 'parish_q8.csv', key: 'q8',
    pt: 'Certificados por casa (O que os dados veem)',
    en: 'Certificates per home (What the data see)',
    rows: [
      ...COMMON,
      ['certificates, certificates_all', 'certificados válidos sem e com as casas construídas depois dos Censos', 'valid certificates without and with homes built after the census', count],
      ['dwellings, dwellings_usual', 'alojamentos familiares e de residência habitual (Censos 2021)', 'family dwellings and main homes (2021 census)', count],
      ['coverage', 'certificados por alojamento familiar (pode passar de 1; 0,28 = 28 por cada 100 casas)', 'certificates per family dwelling (can exceed 1; 0.28 = 28 per 100 homes)', { pt: 'rácio', en: 'ratio' }],
      ['coverage_all, coverage_usual', 'a mesma, com as casas posteriores aos Censos / só por residência habitual', 'the same, with post-census homes / per main home only', { pt: 'rácio', en: 'ratio' }],
      ['show_coverage', 'verdadeiro se pelo menos um certificado foi associado à freguesia', 'true if at least one certificate was matched to the parish', flag],
      ['income_2021', 'rendimento bruto declarado por contribuinte, média da freguesia', 'gross declared income per taxpayer, parish mean', eur],
      ['rented', 'parte das casas de residência habitual que são arrendadas', 'share of main homes that are rented', share],
      ['new_buildings', 'parte dos edifícios construídos de 2001 a 2021', 'share of buildings built 2001–2021', share],
      ['flats', 'parte dos edifícios com 3 ou mais alojamentos (prédios)', 'share of buildings with 3 or more dwellings (blocks of flats)', share],
      ['vacant_second', 'parte dos alojamentos vagos ou de residência secundária', 'share of dwellings that are vacant or second homes', share],
      ['density_log', 'log₁₀ dos residentes por km²', 'log₁₀ of residents per km²', { pt: 'logaritmo', en: 'logarithm' }],
      ['D, D_houses', 'diferença entre a idade das casas certificadas e a dos Censos (0 = igual, 1 = totalmente diferente)',
        'difference between the age of certified homes and the census (0 = same, 1 = completely different)', { pt: 'índice 0–1', en: 'index 0–1' }],
      ['newer_than_stock, newer_than_stock_houses', 'quanto mais pesam os dois períodos mais recentes nos certificados do que nos Censos', 'how much more the two newest periods weigh among certificates than in the census', pp]
    ]
  },
  {
    file: 'municipio_q9.csv', key: 'q9',
    pt: 'Tendência das classes por município (A mudança)',
    en: 'Class trend by municipality (The change)',
    rows: [
      ['mun_code', 'código do município (4 caracteres)', 'municipality code (4 characters)', text],
      ['name', 'nome do município', 'municipality name', text],
      ['n_<ano>', 'certificados de casas existentes emitidos nesse ano', 'certificates for existing homes issued that year', count],
      ['score_<ano>', 'classe energética média dos certificados do ano (A+ = 1 … F = 8; mais baixo é melhor)', 'average energy class of the year\u2019s certificates (A+ = 1 … F = 8; lower is better)', { pt: 'classe (1–8)', en: 'class (1–8)' }],
      ['poor_<ano>', 'parte dos certificados do ano nas classes E e F', 'share of the year\u2019s certificates in classes E and F', share],
      ['slope, slope_se, slope_lo, slope_hi', 'variação anual da classe média desde 2017, descontado o salto das regras de julho de 2021, o seu erro e a margem de incerteza de 95% (negativo = classes melhores)',
        'yearly change in the average class since 2017, net of the step at the July 2021 rule change, its error and 95% uncertainty range (negative = better classes)', { pt: 'classes por ano', en: 'classes per year' }],
      ['trend_class, trend', 'a melhorar, sem tendência clara ou a piorar (−1, 0, +1): «claramente» quando a margem de 95% não inclui zero',
        'improving, no clear trend or getting worse (−1, 0, +1): \u201cclearly\u201d when the 95% range excludes zero', text],
      ['slope_eb', 'a mesma variação, estimativa ajustada (puxada para a tendência nacional)', 'the same change, adjusted estimate (pulled toward the national trend)', { pt: 'classes por ano', en: 'classes per year' }],
      ['n_trend', 'certificados por trás da tendência', 'certificates behind the trend', count],
      ['slope_decade, slope_decade_lo, slope_decade_hi', 'a variação e a sua margem, por década', 'the change and its range, per decade', { pt: 'classes por década', en: 'classes per decade' }],
      ['step', 'salto da classe média em julho de 2021 (mudança de regras)', 'step in the average class at July 2021 (rule change)', { pt: 'classes', en: 'classes' }],
      ['poor_slope', 'variação anual da parte de certificados nas classes E e F', 'yearly change in the share of certificates in classes E and F', pp]
    ]
  },
  {
    file: 'municipio_classes.csv', key: 'classes',
    pt: 'Classes energéticas por município (As casas · Classes energéticas)',
    en: 'Energy ratings by municipality (The homes · Energy ratings)',
    rows: [
      ['mun_code', 'código do município (4 caracteres)', 'municipality code (4 characters)', text],
      ['name', 'nome do município', 'municipality name', text],
      ['certificates', 'certificados de casas existentes emitidos de julho de 2021 ao último mês publicado', 'certificates for existing homes issued from July 2021 to the last month published', count],
      ['cls_Ap, cls_A, cls_B, cls_Bm, cls_C, cls_D, cls_E, cls_F', 'certificados em cada classe (Ap = A+, Bm = B-)', 'certificates in each class (Ap = A+, Bm = B-)', count],
      ['good', 'parte dos certificados nas classes A+ a B-', 'share of certificates in classes A+ to B-', share],
      ['poor', 'parte dos certificados nas classes E e F (o mapa)', 'share of certificates in classes E and F (the map)', share],
      ['mean_class', 'classe média (A+ = 1 … F = 8; mais baixo é melhor)', 'average class (A+ = 1 … F = 8; lower is better)', { pt: 'classe (1–8)', en: 'class (1–8)' }]
    ]
  },
  {
    file: 'municipio_health.csv', key: 'health',
    pt: 'Óbitos no inverno e no calor, por região NUTS III (As pessoas)',
    en: 'Winter and heat deaths, by NUTS III region (The people)',
    rows: [
      ['mun_code', 'código do município (4 caracteres)', 'municipality code (4 characters)', text],
      ['nuts3, nuts3_name', 'código e nome da região NUTS III (2024) do município: todos os valores seguintes são da região', 'code and name of the municipality\u2019s NUTS III region (2024): every value that follows is the region\u2019s', text],
      ['ewm, ewm_lo, ewm_hi', 'excesso de óbitos no inverno de pessoas com 65 ou mais anos: óbitos por semana de dezembro a março ÷ os dos quatro meses antes e depois − 1, nos invernos de 2021/22 a 2025/26, e a margem de incerteza de 95%',
        'excess winter deaths of people aged 65 or over: deaths per week from December to March ÷ those of the four months before and after − 1, winters 2021/22 to 2025/26, and the 95% uncertainty range', share],
      ['winters, deaths_65_winter', 'invernos completos e óbitos de pessoas com 65+ nesses invernos', 'complete winters and deaths of people aged 65+ in those winters', count],
      ['heat_excess, heat_lo, heat_hi', 'óbitos de pessoas com 65+ nas semanas 28–29 de 2022 (onda de calor de julho) acima das mesmas semanas de 2021, 2023, 2024 e 2025, e a margem de 95%',
        'deaths of people aged 65+ in weeks 28–29 of 2022 (July heatwave) above the same weeks of 2021, 2023, 2024 and 2025, and the 95% range', share]
    ]
  }
];
