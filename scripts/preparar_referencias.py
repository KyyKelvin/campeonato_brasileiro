from pathlib import Path
import json, csv, io, unicodedata
from urllib.request import urlopen, Request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
CUR=ROOT/'dados'/'curadoria'; CUR.mkdir(parents=True,exist_ok=True)
assets=ROOT/'assets'/'escudos'; assets.mkdir(parents=True,exist_ok=True)
def norm(s): return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().strip()

title_url='https://ge.globo.com/futebol/times/flamengo/noticia/2025/12/03/todos-os-campeoes-brasileiros-com-titulo-do-flamengo-em-2025-veja-como-ficou-o-ranking.ghtml'
title26='https://www.cbf.com.br/futebol-brasileiro/noticias/campeonato-brasileiro-serie-a/a/flamengo-conquista-brasileirao-2026'
winners=['Cruzeiro','Santos','Corinthians','São Paulo','São Paulo','São Paulo','Flamengo','Fluminense','Corinthians','Fluminense','Cruzeiro','Cruzeiro','Corinthians','Palmeiras','Corinthians','Palmeiras','Flamengo','Flamengo','Atlético-MG','Palmeiras','Palmeiras','Botafogo','Flamengo','Flamengo']
with (CUR/'campeoes_oficiais.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.writer(f);w.writerow(['temporada','clube','fonte','temporada_encerrada'])
 for y,c in enumerate(winners,2003):w.writerow([y,c,title26 if y==2026 else title_url,y<2026])

source25='https://ge.globo.com/gato-mestre/noticia/2025/12/09/campeao-flamengo-domina-rankings-de-publico-e-renda-do-brasileiro-2025-veja-balanco.ghtml'
totals={'Flamengo':1112519,'Cruzeiro':762999,'Corinthians':758880,'Bahia':725039,'Palmeiras':663772,'Ceará':659337,'São Paulo':544524,'Fluminense':507761,'Fortaleza':501420,'Grêmio':484994,'Internacional':462940,'Atlético-MG':457628,'Vitória':420730,'Vasco':407943,'Santos':323213,'Botafogo':280677,'Sport':265793,'Juventude':153148,'Mirassol':119444,'Bragantino':93413}
with (CUR/'publico_pagante_2025.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.writer(f);w.writerow(['temporada','clube','jogos_mandante','publico_total','tipo_publico','fonte'])
 for c,n in totals.items():w.writerow([2025,c,19,n,'pagante',source25])

closed=[
 (2024,'Atlético-MG','Botafogo','https://ge.globo.com/futebol/times/atletico-mg/noticia/2024/11/15/atletico-mg-x-botafogo-sem-arena-mrv-galo-jogara-no-independencia-com-portoes-fechados.ghtml'),
 (2024,'Atlético-MG','Juventude','https://ge.globo.com/futebol/times/atletico-mg/noticia/2024/11/24/atletico-mg-x-juventude-cbf-confirma-jogo-no-independencia-com-portoes-fechados.ghtml'),
 (2024,'Atlético-MG','Athletico-PR','https://www.uol.com.br/esporte/futebol/ultimas-noticias/gazeta-esportiva/2024/12/06/jogo-decisivo-contra-o-rebaixamento-entre-atletico-mg-e-athletico-pr-sera-sem-publico-na-arena-mrv.htm'),
 (2024,'Cruzeiro','Palmeiras','https://www.uol.com.br/esporte/futebol/ultimas-noticias/2024/12/04/cruzeiro-x-palmeiras-campeonato-brasileiro-2024-rodada-37.amp.htm')]
# Confirmações documentais adicionais: zero é observação, não ausência.
u17='https://www.netvasco.com.br/n/202960/vasco-encerra-o-brasileiro-com-a-6-melhor-media-de-publico-a-maior-do-rio'
closed.extend((2017,'Vasco',v,u17) for v in ['Santos','Grêmio','Chapecoense'])
u21='https://www.uol.com.br/esporte/futebol/ultimas-noticias/2021/10/08/brasileirao-completa-uma-semana-de-publico-com-corinthians-campeao-de-renda.amp.htm'
closed.extend([(2021,'Bragantino','Corinthians',u21),(2021,'Palmeiras','Juventude',u21)])
u21g='https://tntsports.com.br/futebolbrasileiro/STJD-julga-Gremio-e-torcedores-podem-voltar-ao-estadio-contra-o-Sao-Paulo-20211129-0040.html'
closed.extend((2021,'Grêmio',v,u21g) for v in ['Fluminense','Bragantino','Flamengo'])
closed.append((2022,'Avaí','Fluminense','https://ge.globo.com/sc/futebol/times/avai/noticia/2022/10/16/com-portoes-fechados-torcida-do-avai-tenta-invadir-ressacada-apos-quinta-derrota-seguida.ghtml'))
u22='https://ge.globo.com/ce/futebol/times/ceara/noticia/2023/01/18/ceara-vai-cumprir-punicao-sem-torcida-so-na-serie-b-em-2023.ghtml'
closed.extend((2022,'Ceará',v,u22) for v in ['Fluminense','Juventude'])
u23='https://www.revistaabragesp.org.br/index.php/home/article/download/73/74/329'
closed.extend((2023,h,a,u23) for h,a in [('Santos','Flamengo'),('Vasco','Cuiabá'),('Vasco','Cruzeiro'),('Santos','Goiás'),('Santos','Botafogo'),('Vasco','Athletico-PR'),('Corinthians','Vasco'),('Santos','Athletico-PR'),('Vasco','Grêmio'),('Cruzeiro','Vasco'),('Coritiba','Botafogo'),('Coritiba','Corinthians')])
positive=[
 (2024,'Cruzeiro','Atlético-GO',58233,'https://www.uol.com.br/esporte/futebol/ultimas-noticias/gazeta-esportiva/2024/09/01/com-gol-de-kaio-jorge-cruzeiro-bate-atletico-go-e-volta-a-vencer-no-brasileirao.htm'),
 (2024,'Cruzeiro','São Paulo',44749,'https://www.itatiaia.com.br/esportes/futebol/futebol-nacional/brasileirao-serie-a/cruzeiro-joga-mal-e-derrotado-por-reservas-do-sao-paulo-e-deixa-o-g6-do-brasileiro/'),
 (2024,'Fluminense','Botafogo',29710,'https://www.uol.com.br/esporte/futebol/ultimas-noticias/2024/09/21/fluminense-x-botafogo---27-rodada-brasileirao.htm'),
 (2024,'Bragantino','Botafogo',7400,'https://www.jb.com.br/esportes/2024/10/1052649-gregore-marca-no-fim-botafogo-vence-bragantino-e-abre-distancia-na-lideranca-do-brasileirao.html')]
with (CUR/'publico_corrigido_2024.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.writer(f);w.writerow(['temporada','mandante','visitante','publico_confirmado','fonte']);w.writerows(positive)

with (CUR/'portoes_fechados_confirmados.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.writer(f);w.writerow(['temporada','mandante','visitante','fonte'])
 w.writerows(closed)

refs=[
 {'tema':'Enunciado','url':'https://docs.google.com/document/d/1_ioocJqzU8daCskvRGqEX8y_U4FAcezcSJSOMVArX80/edit','nota':'Duas bases, ETL, cinco gráficos, duas técnicas, GitHub, artigo SBC; artigo adiado a pedido do usuário.'},
 {'tema':'Público e capacidade','url':'https://github.com/basedosdados/sdk/blob/master/bases/mundo_transfermarkt_competicoes/brasileirao_serie_a/table_config.yaml','nota':'Público descrito como presente; público máximo sem vigência histórica explícita.'},
 {'tema':'Retorno público 2021','url':'https://atletico.com.br/nota-oficial-retorno-de-publico-no-brasileirao/','nota':'Retorno geral previsto a partir da 23ª rodada; confirmar casos individualmente quando necessário.'},
 {'tema':'Retorno confirmado setembro 2021','url':'https://ge.globo.com/futebol/noticia/conselho-decide-adiar-jogo-do-bahia-e-define-volta-do-publico-na-serie-a.ghtml','nota':'Retorno geral início de outubro. Zero registrado até setembro tratado separadamente como contexto de restrição, não como prova de causa individual.'},
 {'tema':'Público 2024','url':'https://www.kaggle.com/datasets/fabioschirmann/brasileiro-2024-srie-a-dataset','nota':'Espelho com 380 jogos, quatro públicos ausentes corrigidos por evidência de portões fechados; definição de público não comprovada.'},
 {'tema':'Campeões','url':title_url,'nota':'Lista por temporada, usada até 2025.'},
 {'tema':'Campeão 2026','url':title26,'nota':'Título confirmado; campeonato ainda em andamento na data de corte. Não comparar público parcial com temporadas completas.'},
 {'tema':'Público pagante 2025','url':source25,'nota':'Tabela anual completa; granularidade clube-temporada, não partida.'},
]
(CUR/'referencias.json').write_text(json.dumps(refs,ensure_ascii=False,indent=2),encoding='utf-8')

def fetch_teams(league):
 u=f'https://site.api.espn.com/apis/site/v2/sports/soccer/{league}/teams?limit=1000'
 try:
  with urlopen(u,timeout=25) as r: d=json.load(r)
  return [t['team'] for t in d['sports'][0]['leagues'][0]['teams']]
 except Exception:return []
teams={}
with ThreadPoolExecutor(max_workers=4) as p:
 for batch in p.map(fetch_teams,['bra.1','bra.2']):
  for t in batch:teams[t['id']]=t
def logo(t):
 u=t.get('logos',[{}])[0].get('href')
 if not u:return None
 try:
  blob=urlopen(Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read()
  im=Image.open(io.BytesIO(blob)).convert('RGBA');im.thumbnail((128,128))
  name=t['id']+'.png';im.save(assets/name)
  return {'clube_espn':t['displayName'],'arquivo':name,'url':u,'nota':'Marca do clube; uso ilustrativo educacional. Escudo atual, não reconstrução histórica.'}
 except Exception:return None
with ThreadPoolExecutor(max_workers=6) as p:logos=[r for r in p.map(logo,teams.values()) if r]
(ROOT/'assets'/'escudos_fontes.json').write_text(json.dumps(logos,ensure_ascii=False,indent=2),encoding='utf-8')
print('Referências criadas; escudos:',len(logos))
