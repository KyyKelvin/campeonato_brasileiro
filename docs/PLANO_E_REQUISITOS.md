# Plano de pesquisa e aderência ao enunciado

## Decisão de pesquisa

**Título:** Brasileirão além do placar: mando de campo, torcida e desempenho na era dos pontos corridos.

**Objetivo geral:** investigar associações entre mando, público e desempenho ofensivo e os resultados do Campeonato Brasileiro Série A, usando fontes públicas integradas e métricas auditáveis.

**Recorte:** resultados de 2003 até 25/11/2026; demais variáveis apenas nos intervalos efetivamente cobertos. Manter 2026 separado como parcial. Não reduzir toda a pesquisa ao período mais curto, mas também não preencher lacunas para aparentar cobertura total. Clima fora do escopo por decisão da dupla. Artigo revisado em `artigo_sbc/`.

O PDF contém o enunciado e uma lista de sugestões de fontes/colunas. Os requisitos obrigatórios são os do item 3. Os links genéricos Kaggle/FBref não são bases já validadas. Foram substituídos por arquivos específicos disponíveis, com procedência registrada. A chave sugerida no documento inclui data; a implementação justifica retirá-la porque há 2.013 datas divergentes no espelho de público, preservando temporada e o confronto orientado e conferindo os placares.

## Objetivos específicos e hipóteses

| Objetivo | Pergunta / hipótese exploratória | Análise |
|---|---|---|
| Quantificar a vantagem do mando | O aproveitamento é maior em casa? | Taxas de resultado; diferença casa–fora por clube; permutação pareada |
| Descrever a evolução ofensiva | Os mandantes marcam mais por jogo? | Média anual de gols de cada lado |
| Examinar torcida e desempenho | Público médio maior se associa a aproveitamento maior? | Spearman agregado por clube; bootstrap; sensibilidade de cobertura |
| Examinar ocupação aproximada | A taxa observada de vitória muda por faixa de ocupação? | Público/capacidade cadastrada; faixas de 20 p.p.; números de jogos |
| Examinar produção ofensiva | Mais finalizações no alvo se associam a mais gols? | Médias nos mesmos jogos válidos; Spearman e intervalo |
| Comparar períodos de restrição | A distribuição de resultados varia entre 2017–19, 2020–21 e 2022–24? | Comparação descritiva e tabela zero/positivo em 2020–21 |
| Transformar resultados em perguntas acessíveis | Quem ganha pela arquibancada? Quem depende mais de casa? A torcida comparece após fase ruim? | Rankings com critérios, cobertura e limites explícitos |

As hipóteses não são conclusões prévias. O desenho é observacional; força do elenco, preço, adversário, estádio, distância e calendário não foram isolados. O foco é associação e descrição, não previsão nem causalidade. Gols geralmente contam como finalizações no alvo, criando associação parcialmente esperada por definição.

## Entregáveis e requisitos

| Requisito do professor | Implementação / evidência | Situação |
|---|---|---|
| ≥2 bases públicas distintas | Adão Duque + Base dos Dados/Transfermarkt; Football-Data e outros complementos | Atendido |
| Merge com chave justificada | Temporada + mandante + visitante; aliases; unicidade e placares; `validate=` | Atendido |
| Python/Pandas central | `scripts/pesquisa.py` e todas as células do notebook | Atendido |
| ETL documentado | Seções 1–4; CSV de erros/exclusões, correções, hashes e dicionário | Atendido |
| Faltantes/outliers/normalização | Zeros diferenciados, quarentena 2024, IQR por temporada, nomes explícitos | Atendido |
| ≥5 visualizações | 11 gráficos explicados + explorador interativo + tabelas com escudos | Atendido |
| ≥2 técnicas estatísticas | Spearman e teste de permutação pareada; bootstrap complementar | Atendido |
| Interpretação crítica | Recortes, denominadores, IC, sensibilidade e limites junto aos gráficos | Atendido |
| Código reprodutível com README | Notebook autossuficiente executado; scripts, snapshots, dependências e verificações | Atendido localmente |
| Repositório no GitHub | Código, README, curadoria e artigo publicados neste repositório | Atendido |
| Artigo SBC com seis seções | `artigo_sbc/artigo.pdf`: seis seções, seis figuras, três tabelas | Atendido; autoria e revisão final pendentes |
| Professores como últimos autores | Deve ser aplicado na futura autoria; nomes não fornecidos | Pendente no artigo |
| Apresentação final | Slides/PDF e roteiro com divisão de 15 minutos | Preparada; ensaio/apresentação pela dupla |

O cronograma exato de entrega final não está no PDF: está referido como “conforme plano didático”. Não inventar uma data. Confirmá-la na disciplina.

## O que fazer a partir desta entrega

1. Executar o notebook na conta da dupla e conferir a última célula e os relatórios.
2. Ler as limitações e decidir quais 7–8 resultados entrarão na fala; não mostrar todos os gráficos em 15 minutos.
3. Ensaiar o roteiro e a troca entre os integrantes; usar os slides/PDF offline e o notebook para perguntas.
4. Publicar o código/README no GitHub, com atribuição e conferência dos termos de redistribuição dos dados.
5. Revisar o manuscrito preparado em `artigo_sbc/`, no template oficial SBC: **introdução**, **trabalhos relacionados**, **metodologia**, **resultados**, **discussão** e **conclusão**. Transferir tabelas e gráficos com recortes e fontes, sem confundir resultados preliminares com evidência causal.
6. Inserir os integrantes e, por último, os professores; revisar com eles antes de qualquer submissão.

No artigo, priorizar mando, público e finalizações. Os rankings de curiosidade ajudam na comunicação e podem ficar como análise exploratória/apêndice. O estudo de portões fechados de 2023 citado na curadoria é um ponto de partida para trabalhos relacionados, não uma revisão bibliográfica completa.
