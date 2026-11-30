// The public data dictionary: what each column of the downloadable parish files means, in plain words.
// One row per column or column family (`<x>` stands for an indicator name). Shares are 0–1.
// The technical notes for re-users stay in static/data/README.md.
const share = { pt: 'percentagem (0–1)', en: 'share (0–1)' };
const pp = { pt: 'diferença de percentagens (0–1 = 0–100 pontos)', en: 'difference of shares (0–1 = 0–100 points)' };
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
    file: 'parish_q1q2.csv',
    pt: 'Isolamento por freguesia (perguntas 1 e 2)',
    en: 'Insulation by parish (questions 1 and 2)',
    rows: [
      ...COMMON,
      ['wall_uninsulated_low', 'percentagem de certificados cuja parede principal não tem isolamento, leitura mínima (o tipo de parede ambíguo conta como isolado)',
        'share of certificates whose main wall is uninsulated, lower reading (the ambiguous wall type counts as insulated)', share],
      ['wall_uninsulated_high', 'a mesma, leitura máxima (o tipo de parede ambíguo conta como sem isolamento)',
        'the same, upper reading (the ambiguous wall type counts as uninsulated)', share],
      ['wall_uninsulated_known', 'a mesma, só entre as paredes de tipo conhecido', 'the same, among walls of a known type only', share],
      ['wall_ambiguous', 'percentagem de certificados com o tipo de parede ambíguo', 'share of certificates with the ambiguous wall type', share],
      ['glass_single', 'percentagem de certificados com vidro simples na janela principal, entre os que registam janelas',
        'share of certificates with single glazing in the main window, among those that record windows', share],
      ['roof_uninsulated', 'percentagem de certificados com a cobertura principal sem isolamento, entre os que registam a cobertura',
        'share of certificates with an uninsulated main roof, among those that record a roof', share],
      ['any_weak_low, any_weak_high', 'percentagem de certificados com pelo menos um elemento fraco (paredes na leitura mínima ou máxima)',
        'share of certificates with at least one weak element (walls on the lower or upper reading)', share],
      ['glass_coverage, roof_coverage', 'percentagem de certificados que registam janelas / cobertura', 'share of certificates that record windows / a roof', share],
      ['n', 'certificados da freguesia', 'certificates in the parish', count],
      ['n_wall, n_glass, n_roof, n_any', 'certificados que registam paredes, janelas, cobertura, algum destes', 'certificates that record walls, windows, a roof, any of these', count],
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
      ['new_poor_<e>', 'casas posteriores a 1990 com o elemento ainda fraco', 'post-1990 homes with the element still weak', share],
      ['k_*, n_* (coortes)', 'contagens por coorte, sem máscara, para agregar', 'cohort counts, unmasked, for pooling', count]
    ]
  },
  {
    file: 'parish_q3q5.csv',
    pt: 'Clima: frio e sobreaquecimento (perguntas 3 a 5)',
    en: 'Climate: cold and overheating (questions 3 to 5)',
    rows: [
      ...COMMON,
      ['zone_winter, zone_summer', 'zona climática de inverno (I1–I3) e de verão (V1–V3) mais comum na freguesia', 'most common winter (I1–I3) and summer (V1–V3) zone in the parish', text],
      ['zone_winter_share, zone_summer_share', 'percentagem de certificados nessa zona', 'share of certificates in that zone', share],
      ['share_i3, share_i2i3, share_v3, share_v1', 'percentagem de certificados nas zonas indicadas', 'share of certificates in the zones named', share],
      ['i3_*, i23_*', 'paredes sem isolamento (leitura mínima e máxima) e vidro simples, só nos certificados das zonas I3 / I2 e I3',
        'uninsulated walls (lower and upper reading) and single glazing, only among certificates in zone I3 / zones I2 and I3', share],
      ['na_i3, na_i23', 'verdadeiro se a freguesia não tem certificados nessas zonas (não se aplica)', 'true if the parish has no certificates in those zones (not applicable)', flag],
      ['heat_risk', 'percentagem de certificados em risco de sobreaquecimento (cobertura sem isolamento, muito vidro a sul e poente, zona V2 ou V3), entre os que registam cobertura e janelas orientadas',
        'share of certificates at risk of overheating (uninsulated roof, a lot of south- and west-facing glass, zone V2 or V3), among those that record a roof and oriented windows', share],
      ['heat_risk_strict', 'o mesmo, só na zona V3', 'the same, zone V3 only', share],
      ['heat_v2_exposed', 'certificados da zona V2 que passariam ao risco mais alto se os verões da V2 aquecessem', 'zone V2 certificates that would move to the highest risk if V2 summers warmed', share],
      ['*_count, n_heat_risk', 'contagens de certificados em risco e certificados avaliáveis', 'counts of certificates at risk and of assessable certificates', count],
      ...ADJUSTED,
      ['n_zone_*', 'certificados avaliáveis nas zonas que contam para cada indicador', 'assessable certificates in the zones each indicator counts', count],
      ['na_heat_risk, na_heat_v2, na_heat_v3', 'verdadeiro quando o indicador não se aplica (por exemplo, todas as casas avaliáveis na V1)', 'true when the indicator does not apply (e.g. every assessable home in V1)', flag]
    ]
  },
  {
    file: 'parish_q6q7.csv',
    pt: 'Pessoas: rendimento, idade e sobrelotação (perguntas 6 e 7)',
    en: 'People: income, age and overcrowding (questions 6 and 7)',
    rows: [
      ...COMMON,
      ['income_2021, income_2024', 'rendimento bruto declarado por contribuinte, média da freguesia', 'gross declared income per taxpayer, parish mean', eur],
      ['households, overcrowded, overcrowded_share', 'alojamentos de residência habitual, os sobrelotados e a sua percentagem (Censos 2021)', 'main homes, those overcrowded, and their share (2021 census)', count],
      ['under1_room_share', 'residentes em casas com menos de uma divisão por pessoa', 'residents in homes with less than one room per person', share],
      ['residents, residents_65, over65_share', 'residentes, residentes com 65 ou mais anos e a sua percentagem (Censos 2021)', 'residents, residents aged 65 or over, and their share (2021 census)', count],
      ['bivar_income_glass', 'classe 0–8: terço de rendimento × 3 + terço de vidro simples', 'class 0–8: income third × 3 + single-glazing third', count],
      ['bivar_income_glass_sure', 'a mesma, só quando o terço de vidro simples é certo a 95%', 'the same, only when the glazing third is certain at 95%', count],
      ['bivar_65_heat', 'classe 0–8: terço de residentes com 65+ × 3 + terço de risco de sobreaquecimento', 'class 0–8: aged-65+ third × 3 + overheating-risk third', count]
    ]
  },
  {
    file: 'parish_q8.csv',
    pt: 'Cobertura dos certificados (pergunta 8)',
    en: 'Certificate coverage (question 8)',
    rows: [
      ...COMMON,
      ['certificates, certificates_all', 'certificados válidos sem e com as casas construídas depois dos Censos', 'valid certificates without and with homes built after the census', count],
      ['dwellings, dwellings_usual', 'alojamentos familiares e de residência habitual (Censos 2021)', 'family dwellings and main homes (2021 census)', count],
      ['coverage', 'certificados por alojamento familiar (pode passar de 1)', 'certificates per family dwelling (can exceed 1)', { pt: 'rácio', en: 'ratio' }],
      ['coverage_all, coverage_usual', 'a mesma, com as casas posteriores aos Censos / só por residência habitual', 'the same, with post-census homes / per main home only', { pt: 'rácio', en: 'ratio' }],
      ['show_coverage', 'verdadeiro se pelo menos um certificado foi associado à freguesia', 'true if at least one certificate was matched to the parish', flag],
      ['income_2021, rented, new_buildings, flats, vacant_second, density_log', 'características da freguesia usadas para explicar a cobertura', 'parish characteristics used to explain coverage', share],
      ['D, D_houses', 'diferença entre a idade das casas certificadas e a dos Censos (0 = igual, 1 = totalmente diferente)',
        'difference between the age of certified homes and the census (0 = same, 1 = completely different)', { pt: 'índice 0–1', en: 'index 0–1' }],
      ['newer_than_stock, newer_than_stock_houses', 'quanto mais pesam os dois períodos mais recentes nos certificados do que nos Censos', 'how much more the two newest periods weigh among certificates than in the census', pp]
    ]
  }
];
