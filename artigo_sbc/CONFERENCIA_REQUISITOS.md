# Conferência das exigências — 29/11/2026

Base da conferência: página 1, item 3 do PDF «Campeonato brasileiro», e instruções do template SBC fornecido pela dupla. As páginas seguintes do enunciado sugerem fontes e variáveis; não tornam clima obrigatório. A dupla retirou clima do escopo.

## Requisitos do professor

| Exigência | Evidência nesta entrega | Situação |
|---|---|---|
| Análise original com Python/Pandas | Integração, tratamento e métricas implementados em `reproducao/scripts/pesquisa.py`; resultados interpretados nas seções 4–5 | Atendido no material local |
| Junção de pelo menos duas bases públicas distintas | Duque + Base dos Dados/Transfermarkt, com complementos Football-Data; seção 3.1 | Atendido |
| Justificar as chaves | Temporada + mandante + visitante, aliases, cardinalidade, validação de placares e justificativa para não usar data; seção 3.2 | Atendido |
| ETL documentado | Faltantes distintos de zero, quarentena, correções documentadas, nomes normalizados, IQR e sensibilidade; seção 3.2 e código | Atendido |
| Pelo menos cinco visualizações relevantes | Seis figuras: resultados; gols; público–aproveitamento; finalizações–gols; janelas da pandemia; líderes anuais de público | Atendido |
| Pelo menos duas técnicas estatísticas | Spearman e teste por inversão de sinais; bootstrap e análises de sensibilidade complementares; seção 3.4 | Atendido |
| Interpretação crítica | Magnitudes, intervalos, dependência entre clubes, cobertura, denominadores e limites de causalidade; seções 4–5 | Atendido |
| Código reprodutível com README | Scripts, snapshot, manifesto com hashes, dependências e instruções de execução no suplemento | Atendido localmente; publicação é um item separado |
| Repositório disponibilizado no GitHub | `https://github.com/KyyKelvin/campeonato_brasileiro` | Atendido após publicação |
| Artigo no template oficial SBC | `sbc-template.sty` e `sbc.bst` originais; PDF compilado | Atendido |
| Introdução, trabalhos relacionados, metodologia, resultados, discussão e conclusão | Seções 1 a 6 do artigo | Atendido |
| Professores como últimos autores | A posição está reservada no cabeçalho, mas nomes, ordem e afiliações não foram fornecidos | Pendente de identificação e aprovação da autoria |
| Apresentação final | Já há notebook/roteiro no projeto; realizar a apresentação depende da dupla e do calendário | Material preparado em entrega anterior |

## Formato SBC conferido

O modelo aplicado é A4, uma coluna, corpo Times 12, título 16 em negrito, seções 13, subseções 12, margens laterais de 3 cm, superior de 3,5 cm e inferior de 2,5 cm. Os arquivos de estilo originais foram preservados; seus hashes são comparados pelo validador. O PDF não tem cabeçalhos ou paginação. Abstract e resumo estão na primeira página, com até dez linhas cada. As legendas seguem o estilo SBC, e as legendas de tabelas ficam acima delas. Figuras são vetoriais e em tons de cinza. Citações e referências usam o estilo autor–ano SBC, sem referências indefinidas.

O relatório `validacao_artigo.json` registra as verificações automáticas. A inspeção visual complementa o relatório, especialmente para títulos, legendas, tabelas e referências. O limite de páginas não foi definido pelo enunciado nem pelo template genérico; as 14 páginas do PDF atual não são um limite autorizado pelo evento. [PENDENTE: chamada da trilha e limite de páginas, caso haja submissão externa.]

## Atualização empírica e rastreabilidade

- A comparação histórica usa 22 líderes publicados entre 2003 e 2025, sem 2020. Flamengo aparece em nove edições. Os títulos oficiais têm colunas distintas até 2025 e até 2026: quatro e cinco para o Flamengo, respectivamente.
- A CBF confirma o título de 2026, mas a temporada ainda não estava encerrada no corte das partidas. Nenhum líder anual de público foi atribuído a 2026.
- Os dados complementares de 2003–2006 informam líderes e médias anuais; não fornecem médias de todos os clubes nem público por partida. Não houve preenchimento artificial dessas lacunas.
- A compilação UOL de 2003–2016 não explicita pagantes versus presentes; seu CSV registra `definicao_nao_explicitada`. O artigo documenta a heterogeneidade e não usa essa série na correlação principal.
- Em 2004 há conflito entre fontes sobre Corinthians e São Paulo. A sensibilidade está descrita no texto. [PENDENTE: recontagem por borderôs para resolver a divergência.]
- Seguidados foi consultada, mas seu indicador pode excluir visitantes. RSSSF informa denominadores mistos. As limitações explicam por que esses registros não foram fundidos à base principal.
- Borderôs completos de 2003–2006 não foram reconstruídos. O artigo não atribui às fontes uma auditoria documental que não foi realizada.
- A reexecução integral reproduziu 13 tabelas e as estimativas/intervalos a partir dos arquivos brutos. Corrigiu-se na tabela auxiliar `lideres_publico.csv` um valor de 2025 que ainda era 62.313 presentes, substituído por 62.287 conforme a fonte revisada; o manuscrito já usava 62.287. O relatório está em `validacao_reproducao.json`.

## As dez etapas solicitadas pela dupla

1. Tema, pergunta, objetivo, hipóteses exploratórias e recortes: definidos na introdução e metodologia.
2. Autoria e revisão: campos reservados; [PENDENTE: nomes completos, ordem, contribuições e datas de revisão humana].
3. Dados e referências: catalogados em `evidencias/`, `referencias.bib` e `PLANO_E_EVIDENCIAS.md`.
4. Figuras e tabelas: seis figuras e três tabelas com unidades, recortes e fontes.
5. Resultados: derivados das tabelas exportadas, com conferência numérica e limitações explícitas.
6. Métodos: descrevem integração, exclusões, agregação, estatística, parâmetros, versões e reprodução.
7. Introdução: contexto, literatura, problema de integração, pergunta e objetivo.
8. Discussão e conclusão: associações, explicações alternativas, comparação com literatura e limites.
9. Resumos, palavras-chave e título: alinhados ao corpo e aos valores conferidos.
10. Revisão: checagens de compilação, números e apresentação realizadas; revisão dos autores/professores ainda necessária.

A autoria final continua pendente antes da entrega formal. Essas pendências não foram substituídas por nomes, links ou aprovações inventados.
