# Dicionário e fórmulas

Os CSV usam UTF-8, vírgula separadora e ponto decimal; valores vazios representam ausências. Não substituir vazios por zero ao abrir no Excel. A temporada é a edição, diferente do ano civil nos jogos da edição 2020 disputados em 2021.

## Tabela principal: `partidas_tratadas.csv`

Uma linha por jogo disputado. Chave técnica `partida_id`; chave entre fontes: `temporada + mandante + visitante`.

| Campo | Significado / unidade |
|---|---|
| `partida_id` | Temporada e clubes normalizados; estável neste snapshot |
| `temporada`, `data` | Edição e data da base de resultados; 2026 parcial |
| `mandante`, `visitante` | Nomes canônicos; mando nominal, não prova de estádio habitual |
| `gols_mandante`, `gols_visitante` | Placar inteiro, gols |
| `resultado` | Mandante / Empate / Visitante |
| `vitoria_mandante`, `empate` | Indicadores booleanos |
| `pontos_mandante`, `pontos_visitante` | Pontos em campo: 3/1/0, sem sanções administrativas |
| `saldo_mandante` | Gols mandante menos gols visitante |
| `fonte_resultado`, `data_fonte_resultado`, `id_adao`, `rodada` | Rastreabilidade; ID/rodada podem faltar no complemento recente |
| `periodo` | Contexto da edição: até 2019, 2020–21, depois; não determina portões de um jogo |
| `publico_transfermarkt`, `publico_2024` | Valores de origem; campo 2024 já suspende formato ambíguo |
| `publico_texto_2024` | Texto original preservado, inclusive `7,4`, `50` etc. |
| `formato_ambiguo_2024` | Identifica os 28 textos encurtados; não autoriza multiplicar por 1.000 |
| `publico_original` | Valor selecionado antes da curadoria; para ambíguos, consultar texto original |
| `publico` | Pessoas, depois da curadoria; ausências e suspeitas permanecem vazias |
| `tipo_publico` | `presente_fonte`, `informado_2024`, `ausente`; a tabela 2025 separada usa `pagante` |
| `fonte_publico` | Fornecedor de origem; correções têm fonte própria no log documental |
| `status_publico` | Positivo informado/corrigido, zero documental/contexto, ausência ou quarentena |
| `capacidade_cadastrada` | “Público máximo” da fonte; sem vigência histórica comprovada |
| `ocupacao_referencia` | Público/capacidade >0, somente intervalo 0–1; aproximação |
| `capacidade_historica_confirmada` | Sempre falso neste estudo: proíbe apresentar o indicador como oficial |
| `estadio`, `estadio_padronizado` | Nome selecionado e aliases normalizados; não geocodificados |
| `estadio_transfermarkt`, `estadio_resultados`, `estadio_2024` | Nomes preservados por fornecedor |
| `data_transfermarkt`, `rodada_transfermarkt`, `gols_tm_m/v`, `gol_n_m/v` | Campos de conferência; não substituem o resultado principal |
| `juncao_publico` | Resultado do merge; `both` não garante público válido |
| `outlier_publico_iqr` | Público positivo acima de Q3 + 1,5 IQR na temporada; preservado |

## Tabela `equipes_partidas.csv`

Duas linhas por partida. Reproduz campos do jogo e acrescenta:

| Campo | Significado |
|---|---|
| `clube`, `adversario`, `mando` | Perspectiva da equipe (Casa/Fora) |
| `gols_pro`, `gols_contra`, `pontos` | Estatísticas da equipe, orientadas pelo mando |
| `chutes_validos` | Finalizações totais; 2015–2023 e complemento 2024–2026; faltantes preservados |
| `alvo_valido` | Finalizações no alvo utilizáveis, 2017–2023 |
| `fonte_stats` | Adão Duque / espelho Sofascore |
| `pontos_ultimos5` | Soma dos cinco jogos anteriores do clube na edição; primeiros cinco sem valor |
| `fase` | Baixa: 0–5; intermediária: 6–9; alta: 10–15 pontos anteriores |

A contagem de linhas da tabela de equipes é o dobro da tabela de jogos: não contar as duas linhas como dois públicos diferentes. Um gol contra pode produzir gols sem finalização no alvo do beneficiado; esses casos ficam sinalizados, não excluídos automaticamente.

## Agregados e métricas

- **Aproveitamento:** `pontos / (3 × jogos)`. Proporção 0–1 nos CSV; multiplicada por 100 em gráficos percentuais. Casa − fora é diferença em **pontos percentuais**, não percentual relativo.
- **Taxa de vitória:** número de vitórias / jogos do grupo. Empates e vitórias de cada lado somam 100%.
- **Público médio:** soma do público válido / número de jogos com público válido. Zeros confirmados entram. `cobertura = n_publico / jogos`. Média parcial é média da amostra, não estimativa imputada da temporada.
- **`publico_clube_temporada.csv`:** clube mandante × temporada, público médio/mediano/total, jogos válidos, cobertura e aproveitamento em casa.
- **`clubes_temporadas.csv`:** clube × temporada × mando, jogos, pontos, gols, médias de chutes e aproveitamento.
- **`fortalezas.csv`:** média das taxas anuais casa/fora e da diferença; cada temporada do clube tem peso igual. O teste usa 45 clubes; a visualização exige cinco temporadas.
- **`ranking_mandantes.csv`:** mesmos valores, ordenados pelo aproveitamento em casa, mínimo de cinco temporadas. Não confundir com “fortalezas”, ordenado pela diferença.
- **`classificacao_pontos_em_campo.csv`:** pontos obtidos, sem deduções administrativas; não reproduz automaticamente classificação oficial.
- **`lideres_publico.csv`:** máximo da média anual, status/cobertura e campeão oficial externo. A regra do título simbólico exige cobertura mínima de 90% por clube-temporada; médias agregadas de 2003–2006 e referências agregadas de 2025–2026 ficam identificadas como contexto e não entram no ranking comparável.
- **`publico_pagante_2025.csv`:** total anual do ge dividido por 19 mandos; uma linha por clube, nunca expandida em partidas fictícias.
- **`torcida_fase.csv`:** médias de público positivo por clube/edição após fase baixa e alta; pelo menos três jogos em cada fase. Razão baixa/alta; ranking exige duas edições e cobertura de público ≥90%.
- **`finalizacoes_clubes.csv`:** médias por clube de médias anuais; gols e finalizações calculados nos mesmos jogos com alvo válido e ≥90% de cobertura anual.
- **`ocupacao_faixas.csv`:** jogos, vitórias e taxa por faixa de ocupação aproximada, sem afirmar probabilidade causal.
- **`estadios.csv`:** média observada de jogos com público positivo, com número de jogos, clubes mandantes e temporadas. Não é ranking de tamanho de torcida: estádios compartilhados, como Maracanã, misturam clubes e torcidas; a tabela deve ser lida como descrição da base observada.
- **`correlacoes.csv`:** Spearman ρ e IC95% por bootstrap de clubes, 5.000 reamostragens.
- **`teste_permutacao.csv`:** média das diferenças por clube, IC95% bootstrap e p exploratório bilateral, 50.000 inversões de sinal, correção +1.
- **`sensibilidade.csv`:** como ρ varia ao mudar cobertura, excluir/incluir pandemia ou retirar extremos apenas na análise alternativa.

## Variáveis deliberadamente fora das conclusões

Clima foi retirado. Capacidade histórica, cidade/UF e coordenadas não foram inventadas; utilizou-se gráfico de estádios, não mapa. Posse, escanteios, faltas e passes permanecem nos arquivos brutos e alguns ajudam a detectar blocos zerados, mas não sustentam conclusões do projeto: ampliar essas análises exige auditoria de cobertura e definição equivalente. Chutes totais recentes foram tratados/exportados, mas a análise principal usa chutes no alvo no período comparável. Não há xG nem modelo de “chance de gol”: número de finalizações não representa qualidade individual da chance.
