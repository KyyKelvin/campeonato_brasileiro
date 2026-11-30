"""Baixa snapshots públicos e registra proveniência. Não é necessário para repetir a análise."""
from pathlib import Path
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor
import hashlib, json, datetime

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'dados' / 'brutos'
RAW.mkdir(parents=True, exist_ok=True)
SOURCES = [
 ('partidas_adao.csv','https://raw.githubusercontent.com/adaoduque/Brasileirao_Dataset/15f027c3be337bb130d6ae94436b5cdca737377c/campeonato-brasileiro-full.csv','Adão Duque','Partidas históricas; temporada reconstruída e auditada.','15f027c3be337bb130d6ae94436b5cdca737377c'),
 ('estatisticas_adao.csv','https://raw.githubusercontent.com/adaoduque/Brasileirao_Dataset/15f027c3be337bb130d6ae94436b5cdca737377c/campeonato-brasileiro-estatisticas-full.csv','Adão Duque','Estatísticas por equipe/jogo; zeros de preenchimento exigem tratamento.','15f027c3be337bb130d6ae94436b5cdca737377c'),
 ('publico_transfermarkt.csv','https://raw.githubusercontent.com/Leopachecop/brasileirao-dashboard/80b6797475c6de57b5a0dc647e93a0e328902860/mundo_transfermarkt_competicoes_brasileirao_serie_a.csv','Base dos Dados / Transfermarkt; espelho Leopachecop','Público presente segundo dicionário; capacidade cadastrada sem vigência histórica comprovada.','80b6797475c6de57b5a0dc647e93a0e328902860'),
 ('publico_2024.csv','https://raw.githubusercontent.com/Niltin/analise-brasileirao-2024/4b2eb14d9a3844a2adc259fb154a4af7f9c0ca31/dados.csv','Fábio Schirmann / Kaggle; espelho Niltin','Público informado: definição pagante/presente não comprovada. Manter 2024 separado.','4b2eb14d9a3844a2adc259fb154a4af7f9c0ca31'),
 ('resultados_football_data.csv','https://football-data.co.uk/new/BRA.csv','Football-Data.co.uk','Resultados e temporada explícita; odds não utilizadas.','snapshot'),
 ('partidas_sofascore.json','https://raw.githubusercontent.com/leeofernandes1980/brasileirao-dataset/8ea1508f4e7d1d24146c9e0d9981ddb54401e208/dashboard/public/data/json/partidas_resumo.json','Leonardo Fernandes / Sofascore','Contém também jogos não disputados; não substituir os resultados-base sem conferência.','8ea1508f4e7d1d24146c9e0d9981ddb54401e208'),
 ('estatisticas_sofascore.json','https://raw.githubusercontent.com/leeofernandes1980/brasileirao-dataset/8ea1508f4e7d1d24146c9e0d9981ddb54401e208/dashboard/public/data/json/estatisticas.json','Leonardo Fernandes / Sofascore','Complemento de chutes totais 2024–2026. Chutes no alvo ausentes não são imputados.','8ea1508f4e7d1d24146c9e0d9981ddb54401e208'),
]

def get(item):
    name,url,author,note,version=item
    local = RAW/name
    if local.exists():
        blob=local.read_bytes()
    else:
        with urlopen(Request(url,headers={'User-Agent':'BrasileiraoAcademicResearch/1.0'}),timeout=60) as r:
            blob=r.read()
        local.write_bytes(blob)
    return dict(arquivo=name,url=url,autor=author,nota=note,versao=version,
                coletado_em_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest())

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=4) as pool:
        records=list(pool.map(get,SOURCES))
    (ROOT/'dados'/'manifesto_fontes.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
    print([(r['arquivo'],r['bytes']) for r in records])
