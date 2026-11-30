# Brasileirão além do placar

Pesquisa empírica sobre mando de campo, público e desempenho ofensivo na Série A, com resultados de 2003 a 2026. O corte da base foi em 25/11/2026; a edição de 2026 ainda era parcial. O [artigo SBC](artigo_sbc/artigo.pdf) apresenta método, resultados e limitações. A [conferência dos requisitos](artigo_sbc/CONFERENCIA_REQUISITOS.md) indica o que já foi feito e as pendências formais.

## Executar a análise

Requer Python 3.12. Na raiz do repositório:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/baixar_dados.py
python scripts/pesquisa.py
```

No Windows, ative com `.venv\Scripts\activate`. As saídas ficam em `saidas/tabelas`, `saidas/graficos` e `saidas/auditoria`. O processamento usa Pandas para juntar e tratar as bases. As chaves de junção são temporada, mandante e visitante, após padronizar nomes e conferir duplicatas e placares. O código diferencia público ausente de zero confirmado e sinaliza outliers sem apagá-los automaticamente.

**Reprodução do recorte publicado:** `dados/manifesto_fontes.json` contém URL, versão, data de coleta e SHA-256 dos sete arquivos originais. O snapshot mutável de Football-Data usado no artigo acompanha o repositório; os demais arquivos são baixados de versões fixadas. Se uma fonte mudar, o script interromperá a execução na conferência do hash. Para recuperar os resultados exatos do artigo, use os snapshots identificados no manifesto. Não atualize o hash apenas para contornar uma diferença: uma nova coleta exige revisar os resultados. A curadoria em `dados/curadoria/` registra correções e fontes por caso.

## Escopo das análises

O projeto usa pelo menos duas bases distintas: resultados e estatísticas de Adão Duque e público da Base dos Dados/Transfermarkt. Football-Data complementa os resultados recentes. A correlação entre público e aproveitamento usa 2007–2023 com cobertura mínima de 90% por clube-temporada e exclui 2020–2021. Finalizações no alvo utilizáveis cobrem 2017–2023. A comparação dos líderes anuais de público de 2003–2025 é um levantamento histórico separado: não distribui médias anuais por partidas sem dados. O campeão de 2026 já foi confirmado pela CBF, mas a temporada ainda não havia terminado no corte.

As técnicas estatísticas incluem Spearman, teste por inversão de sinais e bootstrap. As associações não demonstram causalidade. Os detalhes estão no [plano e requisitos](docs/PLANO_E_REQUISITOS.md), [dicionário de dados](docs/DICIONARIO_DADOS.md) e [auditoria](docs/AUDITORIA.md).

## Artigo SBC

O PDF compilado está em `artigo_sbc/artigo.pdf`; o fonte editável, as referências e as seis figuras estão na mesma pasta. Para recompilar, execute nela `pdflatex artigo.tex`, `bibtex artigo` e `pdflatex artigo.tex` duas vezes. O texto usa o estilo SBC fornecido pela disciplina. Ainda há campos `[PENDENTE]` para a autoria, com os professores nas últimas posições, e a chamada específica do evento precisa ser conferida antes de submeter.

## Fontes e redistribuição

O snapshot de resultados Football-Data é redistribuído para fixar a versão analisada; os demais arquivos originais e os escudos não são redistribuídos neste repositório. `scripts/baixar_dados.py` baixa as fontes públicas identificadas no manifesto. Atribuições constam no código e no artigo. Este repositório não concede licença nova sobre dados, textos ou marcas de terceiros. O material de apresentação, roteiros pessoais, caches e exportações pesadas também foram deixados fora da publicação.
