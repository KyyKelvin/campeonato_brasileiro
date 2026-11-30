# Revisão de dados, código e resultados

## O que foi verificado

A análise foi executada de ponta a ponta. O notebook final foi reconstruído com os snapshots incorporados e executado em diretório vazio, sem baixar datasets. Foram produzidos 10 gráficos principais PNG/SVG e os CSV correspondentes; o notebook não contém saídas de erro. `verificacoes_entrega.json` registra 23 verificações automatizadas de integridade. Isso valida o processamento e os controles explicitados, não garante que cada número de origem seja a verdade de um borderô.

| Controle | Resultado |
|---|---|
| Universo | 9.524 partidas, 46 clubes, 24 temporadas |
| 2026 parcial | 359 partidas no snapshot; separado das inferências de temporadas completas |
| 2016 | 379 partidas disputadas; jogo sem resultado não convertido em 0–0 |
| Adão × Football-Data | 4.939 confrontos comparados; nenhum conflito de placar |
| Resultados × Transfermarkt | 6.742 confrontos; nenhum conflito de placar |
| Datas Transfermarkt | 2.013 divergências; data retirada da chave e da forma recente |
| Sofascore recente | 9 confrontos já encerrados na base principal ainda sem placar no complemento; estatísticas suspensas |
| Público válido | 6.573 partidas; ausência não imputada |
| Zero sem confirmação | 242 registros em quarentena, sobretudo 2008 |
| Curadoria documental | 31 registros confirmados/corrigidos, com URL por registro |
| Público 2024 | 28 formatos encurtados; 4 corrigidos; 24 em quarentena; cobertura final 356/380 |
| Outliers | 216 públicos acima do limite IQR anual sinalizados e preservados |
| Cadastro de estádio | 3 nomes de estádios incompatíveis substituídos pelo nome da base de resultados; capacidades suspensas |
| Chutes no alvo | 5.270 observações equipe-jogo utilizáveis, de 2017–2023 |
| Escudos | 32 clubes mapeados; iniciais para os demais |

## Correções importantes

1. **Zeros não são todos iguais.** Antes da limpeza, 2008 parecia ter centenas de estádios vazios. A maioria não tinha comprovação: esses valores ficam ausentes. Zeros de 2020 e os registrados no contexto inicial de 2021 são preservados com classificação própria; não se atribui automaticamente a causa de cada jogo. Casos documentais adicionais de portões fechados foram identificados em 2017 e 2021–2024.
2. **Público de 2024 com formato ambíguo.** Remover a vírgula de `7,4` produziria 74; multiplicar todo número curto por mil também falharia. Quatro valores foram conferidos em notícias: Cruzeiro–Atlético-GO 58.233, Cruzeiro–São Paulo 44.749, Fluminense–Botafogo 29.710 e Bragantino–Botafogo 7.400. As URLs estão em `publico_corrigido_2024.csv`. Os demais 24 não participam das médias.
3. **Estádios incompatíveis.** Dois jogos de 2014 apareciam em “Campus Realzale Gazteak” e um de 2016 em “Estadio Parque Maracaná”. Foram usadas as localizações registradas na base de partidas (Arena da Amazônia / Estádio Nacional de Brasília), com registro do conflito. A capacidade da fonte errada não foi aproveitada.
4. **Estatísticas zeradas em bloco.** Não se interpretaram zeros generalizados antigos como partidas sem finalizações. Chutes no alvo de 2015/16 e 2024–26 não foram inventados; a análise comparável é 2017–2023.
5. **Duplicação de chutes 2024.** As fontes se sobrepõem. A base Adão para estatísticas foi limitada até 2023, e o complemento começa em 2024. Asserções barram qualquer equipe-jogo duplicada.
6. **Temporada não é ano civil.** Jogos de janeiro/fevereiro de 2021 pertencentes à edição 2020 foram corrigidos. Campeões oficiais são externos; punições na classificação não são inferidas pela soma de pontos.
7. **Rankings comparáveis.** Uma temporada só entrega título simbólico quando cada clube-temporada atinge pelo menos 90% de cobertura de público. O conjunto elegível é auditado no arquivo de saída e inclui 2019; 2020–2021 recebem ressalva por causa da pandemia. As médias anuais de 2003–2006 e os valores agregados de 2025–2026 aparecem como contexto, mas não são usados no ranking de clubes.

## Métricas e incerteza

- **Mando:** 49,6% de vitórias do mandante e 23,9% do visitante em temporadas completas. A diferença média de aproveitamento casa–fora é 26,0 p.p. por clube, IC95% [23,6; 28,4]; teste exploratório bilateral com 45 clubes e p≈0,00002. P pequeno não mede importância prática nem elimina confundimento.
- **Público × aproveitamento:** Spearman ρ≈0,56; IC95% [0,31; 0,73], 40 clubes. As duas médias usam os mesmos clube-temporadas elegíveis (≥90% de cobertura), excluindo 2020/21. Não confundir relação entre clubes com efeito de aumentar o público de um jogo.
- **Finalizações no alvo × gols:** ρ≈0,92; IC95% [0,77; 0,98], 30 clubes, médias anuais dos mesmos jogos válidos. Parte da relação é esperada porque gols normalmente integram chutes no alvo. Não é avaliação de xG nem previsão anterior ao jogo.
- **Sensibilidade:** ρ de público varia aproximadamente entre 0,48 e 0,56 nos cenários de cobertura/restrições/extremos. A associação positiva persiste nesses cenários; a seleção de fontes e clubes permanece uma limitação.
- **Dependência:** clubes jogam uns contra os outros, compartilham edições e possuem quantidades diferentes de temporadas. Bootstrap por clube e inversão de sinais não removem toda essa dependência. Os intervalos e p são exploratórios, não evidência causal confirmatória.
- **Pandemia:** comparar janelas é descritivo. O público voltou em 2021, e mudanças de calendário/composição/força dos clubes não são controladas. Não afirmar que toda partida de 2021 teve portões fechados.

## Como revisar uma afirmação

Localize o gráfico → leia seu recorte e denominador em `explicacoes_graficos.json` → confira a tabela CSV → veja a cobertura → consulte o log de correções/quarentena → volte ao manifesto e à URL original. Os dados brutos permanecem intactos; os valores tratados e suas justificativas são separados.

Para futuras alterações, execute `scripts/pesquisa.py`, reconstrua/execute o notebook e rode `scripts/verificar_entrega.py`. Mudanças no snapshot podem alterar os totais esperados dos testes; só atualizá-los depois de justificar a diferença e revisar os resultados.
