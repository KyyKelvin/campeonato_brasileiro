# Artigo SBC — versão para revisão dos autores

O manuscrito `artigo.pdf` está compilado; `artigo.tex` é a versão editável e `referencias.bib` contém as referências. O texto reúne introdução, trabalhos relacionados, metodologia, resultados, discussão e conclusão, seis figuras e três tabelas. A revisão histórica usa duas tabelas CSV em `evidencias/`: líderes anuais de público e campeões oficiais. Não está pronto para submissão externa enquanto houver marcadores [PENDENTE].

## Escopo confirmado a partir dos materiais

Tema: mando, público e desempenho ofensivo no Brasileirão Série A. Pergunta: como essas variáveis se associam ao aproveitamento e aos gols? Objetivo secundário: comparar a liderança anual de público com os campeões oficiais, sem atribuir causalidade. Estágio: estudo empírico exploratório com análise executada e manuscrito para revisão. Evidências: snapshots versionados, saídas tabulares, código, relatórios de cobertura, auditoria e fontes anuais identificadas por URL. Universo descritivo: 2003–2026, corte da base por partida em 25/11/2026; 2026 ainda não entra na contagem de líderes anuais de público. Inferências limitadas aos recortes válidos. Clima fora do escopo.

## Exigências do professor

Lidas diretamente do PDF “Campeonato brasileiro”, seção 3: integrar ao menos duas bases públicas, justificar chaves; documentar ETL/faltantes/outliers/normalização; ao menos cinco visualizações e duas técnicas estatísticas; discussão crítica; código reproduzível no GitHub com README; seis seções do artigo; professores como últimos autores. Não há limite de páginas ou data final explícitos: o enunciado remete ao plano didático. O potencial de submissão ao CSBC 2027 não equivale a uma chamada de artigos já escolhida.

## Template aplicado

O ZIP é o modelo geral SBC, não uma chamada exclusiva de uma trilha de Manaus. Foram usados `sbc-template.sty` e `sbc.bst` do próprio arquivo fornecido, sem edição. A4, uma coluna, margens superior 3,5 cm, inferior 2,5 cm e laterais 3 cm; corpo Times 12; título 16 em negrito; seções 13 em negrito; subseções 12; parágrafos com 6 pt; recuo 1,27 cm após o primeiro parágrafo. Abstract e resumo de até dez linhas na primeira página, recuos laterais de 0,8 cm. Legendas em Helvetica 10 negrito; tabela com legenda acima; referências autor–ano via estilo SBC; sem paginação ou cabeçalhos. Figuras vetoriais em escala de cinza para impressão.

O arquivo de exemplo do ZIP carrega UTF-8 e Latin-1 simultaneamente; o manuscrito usa somente UTF-8. A distribuição local não contém o arquivo antigo `brazil.ldf`; foi usada a interface de idioma portuguesa do Babel (`babelprovide`) disponível no ambiente. As definições centrais do estilo SBC permanecem intactas. As diferenças históricas de espaçamento entre o PDF de instruções e o `.sty` fornecido não foram resolvidas por alterações arbitrárias: o arquivo de estilo é a referência executável aplicada. O PDF final deve ser reconferido após inserir os nomes reais.

O atendimento de cada obrigação está documentado em `CONFERENCIA_REQUISITOS.md`. O relatório `validacao_artigo.json` registra a estrutura/formatação, e `validacao_reproducao.json` registra a reexecução das análises a partir dos brutos.

## Pendências essenciais

- [PENDENTE: nomes completos da dupla, inclusive Júlia, ordem acordada, contribuições, afiliações e e-mails.]
- [PENDENTE: nomes dos professores, ordem entre eles e aprovação; devem ocupar as últimas posições.]
- [PENDENTE: revisores humanos, data da leitura, prazo de retorno e aceite da versão final.]
- [PENDENTE: trilha/evento específico, chamada oficial, limite de páginas, eventual anonimização e política sobre IA.]
- [PENDENTE: prazo da disciplina conforme plano didático.]
- [PENDENTE: URL pública e licença do repositório, revisão dos termos de redistribuição de cada fonte.]
- [PENDENTE: declaração institucional aplicável a ética e uso de IA. Não há alegação de aprovação por comitê.]
- [PENDENTE: conciliação documental da diferença de um jogo em 2021 em relação à literatura.]
- [PENDENTE: reconstrução dos públicos de todos os clubes em 2003–2006 a partir dos borderôs da CBF; até lá, o levantamento histórico registra somente o líder anual e sua média publicada.]
- [PENDENTE: resolver a liderança de 2004 por recontagem dos borderôs. Rodolfo Rodrigues/UOL aponta Corinthians; a tabela específica da Wikipédia aponta São Paulo.]

O artigo revisado possui 14 páginas na compilação atual; o número conferido está em `validacao_artigo.json`. Esse tamanho é uma escolha de manuscrito completo, não um limite confirmado do evento. Não se adotou a regra de páginas de outro congresso encontrado na busca.

## Plano de revisão proposto, ainda a combinar

1. A dupla confere a pergunta, as interpretações e cada resultado no mapa de evidências; registra comentários com seção e frase.
2. Uma pessoa confere números/fontes e outra clareza/encadeamento; ambas leem o artigo integral. A atribuição nominal permanece pendente.
3. Professores revisam método, contribuição científica, escolha de trilha, autoria e conclusão; devolutiva em data a combinar.
4. Consolidar comentários em uma lista com decisão, justificativa e alteração; compilar novamente e obter aprovação de todos antes de submeter.

## Compilação e reprodução

Para editar no Overleaf, envie o ZIP, escolha `artigo.tex` como documento principal e use pdfLaTeX/BibTeX. A compilação do artigo usa apenas o `.tex`, `.bib`, `.sty`, `.bst` e as figuras incluídas.

Localmente, na pasta do artigo (requer TeX Live ou equivalente com pdfLaTeX, BibTeX e `xurl`; a validação usa também Poppler/`pdftotext`):

```sh
pdflatex -interaction=nonstopmode -halt-on-error artigo.tex
bibtex artigo
pdflatex -interaction=nonstopmode -halt-on-error artigo.tex
pdflatex -interaction=nonstopmode -halt-on-error artigo.tex
```

Para recalcular as figuras: `python preparar_figuras.py`. O script procura primeiro as saídas do projeto original e, quando elas não estão presentes, usa as tabelas incluídas na pasta `evidencias`. As dependências estão em `requirements.txt`. O diretório `reproducao/` incluído neste ZIP contém os arquivos brutos e o pipeline completo. Execute `python reproducao/scripts/pesquisa.py` e depois `python verificar_reproducao.py` para confrontar as saídas com as evidências do artigo. Consulte `reproducao/README.md`.

As figuras foram redesenhadas para publicação. A sexta figura mostra os líderes de público de 2003–2025, exceto 2020; a terceira tabela compara suas contagens com títulos oficiais até 2025 e até 2026, indicando os intervalos distintos. Flamengo: nove lideranças de público publicadas em 2003–2025; quatro títulos oficiais até 2025 e cinco até 2026. A coincidência entre líder de público e campeão oficial ocorreu em 12 das 22 edições com registro. São medidas descritivas de fontes e definições heterogêneas; não são uma estimativa do efeito da torcida. Os resultados de associação por partida permanecem calculados apenas na base com cobertura adequada. O artigo não inclui vídeo, escudos decorativos ou rankings anteriores a 2003.

O levantamento de 2003–2006 acrescenta os líderes e suas médias anuais publicadas; **não** reconstrói a média de todos os clubes nem preenche partidas sem público informado. Em 2021 o valor é de presentes na reabertura dos estádios; a compilação de 2003–2016 não explicita pagantes versus presentes, e os anos recentes têm a definição registrada no CSV. O ranking da Seguidados exclui a torcida visitante, e a RSSSF mistura denominadores de médias; por isso nenhum dos dois foi fundido à série. Detalhes e links estão em `evidencias/FONTES_REVISAO.md`.

## Observação de precisão numérica

Ao reler CSV com o conversor padrão, Spearman do público retornou 0,56113355, enquanto a leitura `float_precision='round_trip'` reproduziu 0,56283718. O motivo são diferenças mínimas em empates dos aproveitamentos. A análise por arredondamento a 12 casas resulta em 0,56113355, explicitada no texto como checagem adicional. Os intervalos principais são os do pipeline original; não se afirma que foram recalculados para a variante arredondada. O arquivo `conferencia_numerica.json` registra a checagem de reprodução.
