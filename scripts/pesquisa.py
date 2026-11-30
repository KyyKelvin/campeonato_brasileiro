# %% [markdown]
# # Brasileirão além do placar
# **Mando de campo, torcida e desempenho na era dos pontos corridos — 2003–2026**
#
# Pesquisa para apresentação em dupla (você e Júlia). Corte: **25/11/2026**, horário de São Paulo.
# 2026 é parcial. Não existe cobertura uniforme de público e finalizações em todo o intervalo.
# O notebook contém os dados em um arquivo comprimido incorporado, os tratamentos e as análises.
# Execute **Ambiente de execução → Executar tudo** no Colab. Os resultados são exportados para
# a pasta `saidas`. O artigo SBC será elaborado posteriormente, conforme combinado.
#
# **Pergunta:** como mando, público e desempenho ofensivo se associam aos resultados?
# Hipóteses exploratórias: maior aproveitamento em casa; associação positiva entre público
# e aproveitamento; associação entre finalizações no alvo e gols. Nenhum resultado é presumido.
# Trata-se de estudo observacional, sem identificação de efeito causal.

# %%
from pathlib import Path
import json, hashlib, unicodedata, re, base64, html, sys, warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, MaxNLocator
from scipy import stats
from IPython.display import display, HTML, Image as DisplayImage, Markdown
import plotly.express as px
import plotly.io as pio

if 'ROOT' not in globals():
    ROOT = Path(__file__).resolve().parents[1] if '__file__' in globals() else Path.cwd()
RAW=ROOT/'dados'/'brutos'; CUR=ROOT/'dados'/'curadoria'
OUT=ROOT/'saidas'; FIG=OUT/'graficos'; AUD=OUT/'auditoria'; TAB=OUT/'tabelas'
for folder in [OUT,FIG,AUD,TAB]: folder.mkdir(parents=True,exist_ok=True)
CUTOFF=pd.Timestamp('2026-11-25'); SEED=42
BG='#0b1420'; FG='#edf4f8'; GREEN='#49dc9e'; GOLD='#f5c75b'; BLUE='#61a7f2'; MUTED='#9aabba'
plt.rcParams.update({'figure.facecolor':BG,'axes.facecolor':BG,'savefig.facecolor':BG,
 'text.color':FG,'axes.labelcolor':FG,'xtick.color':FG,'ytick.color':FG,'axes.edgecolor':MUTED,
 'font.family':'DejaVu Sans','font.size':11,'axes.titleweight':'bold','axes.grid':False})
pd.set_option('display.max_columns',20)
manifest=json.loads((ROOT/'dados'/'manifesto_fontes.json').read_text())
for r in manifest:
    assert hashlib.sha256((RAW/r['arquivo']).read_bytes()).hexdigest()==r['sha256'], f"Snapshot alterado: {r['arquivo']}"
display(pd.DataFrame(manifest)[['arquivo','autor','bytes','versao']])

# %% [markdown]
# ## 1. Fontes e desenho da integração
# Resultados: Adão Duque (2003–2024) e Football-Data (2025–2026).
# Público: Base dos Dados/Transfermarkt, com espelho público; complemento 2024 de Fábio Schirmann.
# Público pagante 2025: tabela anual do ge, **sem desagregação artificial em partidas**.
# Estatísticas: Adão Duque e complemento Sofascore/Leonardo Fernandes para chutes totais recentes.
#
# A unidade principal é **uma partida**. Estatísticas têm duas linhas por jogo, uma por equipe.
# A chave entre fornecedores é temporada + mandante + visitante, depois de validar unicidade.
# Datas de Transfermarkt divergem da base de resultados e não são usadas como chave nem
# para ordenar a forma recente. Rodada e placar são conferidos separadamente.
# Nunca juntar partidas somente por estádio ou nome do clube.

# %%
def ascii_name(s):
    s=unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower().strip()
    return re.sub(r'[^a-z0-9]+',' ',s).strip()

canonical=['América-MG','América-RN','Athletico-PR','Atlético-GO','Atlético-MG','Avaí','Bahia',
 'Grêmio Barueri/Prudente','Botafogo','Bragantino','Brasiliense','CSA','Ceará','Chapecoense',
 'Corinthians','Coritiba','Criciúma','Cruzeiro','Cuiabá','Figueirense','Flamengo','Fluminense',
 'Fortaleza','Goiás','Grêmio','Guarani','Internacional','Ipatinga','Joinville','Juventude',
 'Náutico','Palmeiras','Paraná','Paysandu','Ponte Preta','Portuguesa','Santa Cruz','Santo André',
 'Santos','São Caetano','São Paulo','Sport','Vasco','Vitória','Mirassol','Remo']
ALIASES={ascii_name(c):c for c in canonical}
extra={
 'atletico pr':'Athletico-PR','ath paranaense':'Athletico-PR','atl goianiense':'Atlético-GO',
 'atletico mineiro':'Atlético-MG','avai fc':'Avaí','barueri':'Grêmio Barueri/Prudente',
 'gremio prudente':'Grêmio Barueri/Prudente','botafogo rj':'Botafogo','rb bragantino':'Bragantino',
 'red bull bragantino':'Bragantino','brasiliense df':'Brasiliense','ceara sc':'Ceará',
 'chapecoense sc':'Chapecoense','coritiba fc':'Coritiba','criciuma ec':'Criciúma','cuiaba mt':'Cuiabá',
 'ec bahia':'Bahia','ec vitoria':'Vitória','figueirense fc':'Figueirense','flamengo rj':'Flamengo',
 'goias ec':'Goiás','ipatinga fc':'Ipatinga','joinville sc':'Joinville','paysandu sc':'Paysandu',
 'santos fc':'Santos','sport recife':'Sport','vasco da gama':'Vasco',
 'america mineiro':'América-MG','atletico goianiense':'Atlético-GO'}
ALIASES.update(extra)
def club(s):
    key=ascii_name(s)
    if key not in ALIASES: raise ValueError(f'Clube não mapeado: {s}')
    return ALIASES[key]
KEY=['temporada','mandante','visitante']
pd.DataFrame(ALIASES.items(),columns=['alias_normalizado','clube']).to_csv(AUD/'aliases_clubes.csv',index=False)

a=pd.read_csv(RAW/'partidas_adao.csv').rename(columns={'ID':'id_adao','rodata':'rodada',
 'mandante_Placar':'gols_mandante','visitante_Placar':'gols_visitante','arena':'estadio_resultados'})
a['data']=pd.to_datetime(a['data'],format='%d/%m/%Y')
a['temporada']=a.data.dt.year
# A edição 2020 terminou em fevereiro de 2021; não confundir temporada com ano civil.
a.loc[a.data.between('2021-01-01','2021-02-28'),'temporada']=2020
for c in ['mandante','visitante']: a[c]=a[c].map(club)
a['fonte_resultado']='adao'; a['data_fonte_resultado']=a.data
f=pd.read_csv(RAW/'resultados_football_data.csv').rename(columns={'Season':'temporada',
 'Home':'mandante','Away':'visitante','HG':'gols_mandante','AG':'gols_visitante'})
f['data']=pd.to_datetime(f['Date'],format='%d/%m/%Y')
for c in ['mandante','visitante']: f[c]=f[c].map(club)
not_played=f[f[['gols_mandante','gols_visitante']].isna().any(axis=1)].copy()
not_played.to_csv(AUD/'partidas_sem_resultado.csv',index=False)
f=f[f[['gols_mandante','gols_visitante']].notna().all(axis=1)&f.data.le(CUTOFF)].copy()
assert not a.duplicated(KEY).any() and not f.duplicated(KEY).any()
check=a.merge(f[KEY+['gols_mandante','gols_visitante','data']],on=KEY,suffixes=('_a','_f'),validate='one_to_one')
score_conflicts=check[(check.gols_mandante_a!=check.gols_mandante_f)|(check.gols_visitante_a!=check.gols_visitante_f)]
score_conflicts.to_csv(AUD/'conflitos_placar_adao_football.csv',index=False)
assert score_conflicts.empty,'Conflitos de placar: conferir fontes antes de gerar resultados.'
f['fonte_resultado']='football_data'; f['data_fonte_resultado']=f.data
columns=KEY+['data','gols_mandante','gols_visitante','fonte_resultado','data_fonte_resultado','id_adao','rodada','estadio_resultados']
matches=pd.concat([a[columns],f[f.temporada.ge(2025)].reindex(columns=columns)],ignore_index=True)
assert matches.data.le(CUTOFF).all()
matches['partida_id']=matches.temporada.astype(str)+'|'+matches.mandante.map(ascii_name)+'|'+matches.visitante.map(ascii_name)
matches['vitoria_mandante']=matches.gols_mandante.gt(matches.gols_visitante)
matches['empate']=matches.gols_mandante.eq(matches.gols_visitante)
matches['resultado']=np.select([matches.vitoria_mandante,matches.empate],['Mandante','Empate'],default='Visitante')
matches['pontos_mandante']=np.select([matches.vitoria_mandante,matches.empate],[3,1],default=0)
matches['pontos_visitante']=np.select([matches.resultado.eq('Visitante'),matches.empate],[3,1],default=0)
matches['saldo_mandante']=matches.gols_mandante-matches.gols_visitante
matches['periodo']=np.select([matches.temporada.le(2019),matches.temporada.le(2021)],['Antes (até 2019)','Restrições (2020–2021)'],default='Depois (2022–2026)')
season_counts=matches.groupby('temporada').size().rename('jogos').reset_index()
season_counts['previstos_disputados']=season_counts.temporada.map(lambda y:552 if y<=2004 else 462 if y==2005 else 379 if y==2016 else 380)
season_counts['completa']=season_counts.jogos.eq(season_counts.previstos_disputados)&season_counts.temporada.lt(2026)
assert season_counts[season_counts.temporada.lt(2026)].completa.all()
display(season_counts)

# %% [markdown]
# ## 2. Público: zeros, correções e limites de capacidade
# Um campo vazio não vira zero automaticamente. Fora do período inicial de restrições,
# zeros sem evidência adicional são colocados em quarentena. Isso afeta especialmente 2008.
# Zeros de 2020 são preservados; zeros registrados até setembro de 2021 recebem identificação
# do contexto de restrições. Essa regra não identifica individualmente a causa do estádio vazio.
# Casos documentados de 2017 e 2021–2024 recebem zero confirmado; cada correção tem sua fonte.
# Em 2024, 28 públicos têm formato encurtado (por exemplo, '7,4' ou '50'). A simples remoção
# da vírgula produziria números errados. Quatro foram corrigidos com fonte independente;
# os outros 24 permanecem ausentes. Os quatro vazios originais são portões fechados confirmados.
#
# A base Transfermarkt descreve público **presente**. O complemento 2024 não esclarece a
# definição; suas médias ficam em painel separado. 2025 informa público **pagante** agregado.
# A capacidade é a cadastrada na fonte, sem comprovação histórica para todos os estádios:
# a divisão público/capacidade é uma **aproximação**, não uma taxa oficial de ocupação.

# %%
b=pd.read_csv(RAW/'publico_transfermarkt.csv').rename(columns={'ano_campeonato':'temporada',
 'time_mandante':'mandante','time_visitante':'visitante','publico':'publico_transfermarkt',
 'publico_max':'capacidade_cadastrada','data':'data_transfermarkt','rodada':'rodada_transfermarkt',
 'estadio':'estadio_transfermarkt','gols_mandante':'gols_tm_m','gols_visitante':'gols_tm_v'})
for c in ['mandante','visitante']: b[c]=b[c].map(club)
b[b.duplicated(KEY,keep=False)].to_csv(AUD/'duplicidades_transfermarkt_anteriores_2007.csv',index=False)
b=b[b.temporada.ge(2007)].copy()
assert not b.duplicated(KEY).any()
bcols=KEY+['publico_transfermarkt','capacidade_cadastrada','data_transfermarkt',
 'rodada_transfermarkt','estadio_transfermarkt','gols_tm_m','gols_tm_v']
matches=matches.merge(b[bcols],on=KEY,how='left',validate='one_to_one',indicator='juncao_publico')
tm_join=matches[matches.juncao_publico.eq('both')].copy()
tm_join['data_transfermarkt']=pd.to_datetime(tm_join.data_transfermarkt)
tm_join[tm_join.data.ne(tm_join.data_transfermarkt)].to_csv(AUD/'divergencias_datas_transfermarkt.csv',index=False)
tm_conflicts=tm_join[(tm_join.gols_mandante!=tm_join.gols_tm_m)|(tm_join.gols_visitante!=tm_join.gols_tm_v)]
tm_conflicts.to_csv(AUD/'conflitos_placar_transfermarkt.csv',index=False)
assert tm_conflicts.empty
matches['publico_original']=matches.publico_transfermarkt
matches['tipo_publico']=np.where(matches.publico_original.notna(),'presente_fonte','ausente')
matches['fonte_publico']=np.where(matches.publico_original.notna(),'transfermarkt','')
matches['estadio']=matches.estadio_transfermarkt.combine_first(matches.estadio_resultados)
n=pd.read_csv(RAW/'publico_2024.csv',header=None,names=['data_2024','hora','mandante','placar','visitante','publico_2024','estadio_2024'],dtype=str)
n['temporada']=2024
for c in ['mandante','visitante']:n[c]=n[c].map(club)
n['publico_texto_2024']=n.publico_2024
n['formato_ambiguo_2024']=n.publico_2024.str.fullmatch(r'\d{1,2}(,\d{1,2})?',na=False)
n['publico_2024']=pd.to_numeric(n.publico_2024.str.replace(',','',regex=False),errors='coerce').mask(n.formato_ambiguo_2024)
# 28 números encurtados não são reconstruídos por adivinhação. Quatro têm fonte independente.
n[n.formato_ambiguo_2024].to_csv(AUD/'publico_2024_formato_ambiguo_original.csv',index=False)
go=n.placar.str.split('–',expand=True).astype(int);n['gol_n_m']=go[0];n['gol_n_v']=go[1]
matches=matches.merge(n[KEY+['publico_2024','publico_texto_2024','formato_ambiguo_2024','estadio_2024','gol_n_m','gol_n_v']],on=KEY,how='left',validate='one_to_one')
q=matches.temporada.eq(2024)
assert q.sum()==380 and matches.loc[q,'gol_n_m'].notna().all()
assert (matches.loc[q,'gol_n_m']==matches.loc[q,'gols_mandante']).all() and (matches.loc[q,'gol_n_v']==matches.loc[q,'gols_visitante']).all()
matches.loc[q,'publico_original']=matches.loc[q,'publico_2024']
matches.loc[q,'tipo_publico']='informado_2024'
matches.loc[q,'fonte_publico']='schir mann_kaggle'.replace(' ','')
matches.loc[q,'estadio']=matches.loc[q,'estadio_2024']
matches['publico']=matches.publico_original
matches['status_publico']=np.where(matches.publico.gt(0),'positivo_informado','ausente')
matches.loc[matches.formato_ambiguo_2024.eq(True),'status_publico']='formato_ambiguo_quarentena'
zero=matches.publico.eq(0)
restricted=matches.temporada.eq(2020)|(matches.temporada.eq(2021)&matches.data.lt('2021-10-01'))
matches.loc[zero&restricted,'status_publico']='zero_contexto_restricoes'
matches.loc[zero&~restricted,'status_publico']='zero_nao_confirmado'
matches.loc[zero&~restricted,'publico']=np.nan
closed=pd.read_csv(CUR/'portoes_fechados_confirmados.csv')
corrections=[]
for r in closed.to_dict('records'):
    mask=matches.temporada.eq(r['temporada'])&matches.mandante.eq(r['mandante'])&matches.visitante.eq(r['visitante'])
    assert mask.sum()==1
    idx=matches.index[mask][0]
    corrections.append({'partida_id':matches.at[idx,'partida_id'],'campo':'publico',
      'original':None if pd.isna(matches.at[idx,'publico_original']) else matches.at[idx,'publico_original'],
      'corrigido':0,'justificativa':'Portões fechados confirmados','fonte':r['fonte']})
    matches.loc[mask,'publico']=0;matches.loc[mask,'status_publico']='zero_confirmado_documental'
positive_fixes=pd.read_csv(CUR/'publico_corrigido_2024.csv')
for r in positive_fixes.to_dict('records'):
    mask=matches.temporada.eq(r['temporada'])&matches.mandante.eq(r['mandante'])&matches.visitante.eq(r['visitante'])
    assert mask.sum()==1
    idx=matches.index[mask][0]
    corrections.append({'partida_id':matches.at[idx,'partida_id'],'campo':'publico',
      'original':matches.at[idx,'publico_texto_2024'],'corrigido':r['publico_confirmado'],
      'justificativa':'Público presente confirmado em fonte independente','fonte':r['fonte']})
    matches.loc[mask,'publico']=r['publico_confirmado']
    matches.loc[mask,'status_publico']='positivo_corrigido_documental'
matches[matches.status_publico.eq('formato_ambiguo_quarentena')].to_csv(AUD/'publico_2024_quarentena.csv',index=False)
pd.DataFrame(corrections).to_csv(AUD/'correcoes_documentadas.csv',index=False)
matches.loc[matches.publico.lt(0),'publico']=np.nan
matches['ocupacao_referencia']=matches.publico/matches.capacidade_cadastrada.where(matches.capacidade_cadastrada.gt(0))
bad_occ=matches.ocupacao_referencia.gt(1)|matches.ocupacao_referencia.lt(0)
matches[bad_occ].to_csv(AUD/'ocupacoes_incompativeis.csv',index=False)
matches.loc[bad_occ,'ocupacao_referencia']=np.nan
matches['capacidade_historica_confirmada']=False
matches[matches.status_publico.eq('zero_nao_confirmado')].to_csv(AUD/'zeros_publico_quarentena.csv',index=False)

# Padronização explícita: nomes comerciais não criam estádios novos.
stadium_alias={
 'estadio jornalista mario filho':'Maracanã','maracana':'Maracanã',
 'estadio cicero pompeu de toledo':'Morumbi','morumbi':'Morumbi','morumbis':'Morumbi',
 'arena corinthians':'Neo Química Arena','neo quimica arena':'Neo Química Arena',
 'arena do gremio':'Arena do Grêmio','gremio arena':'Arena do Grêmio',
 'estadio jose pinheiro borda':'Beira-Rio','estadio jose pinheiro borba':'Beira-Rio','beira rio':'Beira-Rio','estadio beira rio':'Beira-Rio',
 'estadio governador magalhaes pinto':'Mineirão','mineirao':'Mineirão',
 'estadio governador placido castelo':'Castelão (CE)','castelao':'Castelão (CE)',
 'estadio manoel barradas':'Barradão','barradao':'Barradão',
 'estadio durival britto e silva':'Vila Capanema','vila capanema':'Vila Capanema',
 'estadio raimundo sampaio':'Independência','independencia':'Independência',
 'estadio major antonio couto pereira':'Couto Pereira','estadio couto pereira':'Couto Pereira','couto pereira':'Couto Pereira',
 'estadio governador roberto santos':'Pituaçu','pituacu':'Pituaçu',
 'itaipava arena fonte nova':'Fonte Nova','arena fonte nova':'Fonte Nova','fonte nova':'Fonte Nova',
 'allianz parque':'Allianz Parque','estadio palestra italia':'Palestra Itália (antigo)',
 'estadio urbano caldeira':'Vila Belmiro','vila belmiro':'Vila Belmiro',
 'estadio vasco da gama':'São Januário','estadio club de regatas vasco da gama':'São Januário','sao januario':'São Januário',
 'estadio olimpico nilton santos':'Nilton Santos','estadio olimpico joao havelange':'Nilton Santos','nilton santos':'Nilton Santos',
 'arena da baixada':'Arena da Baixada','ligga arena':'Arena da Baixada',
 'estadio joaquim americo guimaraes':'Arena da Baixada',
 'estadio heriberto hulse':'Heriberto Hülse','heriberto hulse':'Heriberto Hülse',
 'estadio municipal paulo machado de carvalho':'Pacaembu','pacaembu':'Pacaembu','arena mrv':'Arena MRV','arena conda':'Arena Condá','estadio arena conda':'Arena Condá'}
stadium_alias.update({
 'estadio sao januario':'São Januário','estadio do morumbi':'Morumbi','estadio nilton santos':'Nilton Santos',
 'estadio municipal nilton santos':'Nilton Santos','estadio castelao':'Castelão (CE)',
 'estadio nacional de brasilia':'Mané Garrincha','estadio nacional de brasilia mane garrincha':'Mané Garrincha',
 'mane garrincha':'Mané Garrincha','estadio serra dourada':'Serra Dourada','serra dourada':'Serra Dourada',
 'estadio general silvio raulino de oliveira':'Raulino de Oliveira','estadio general sylvio raulino de oliveira':'Raulino de Oliveira',
 'estadio moises lucarelli':'Moisés Lucarelli','moises lucarelli':'Moisés Lucarelli',
 'estadio alfredo jaconi':'Alfredo Jaconi','alfredo jaconi':'Alfredo Jaconi',
 'estadio orlando scarpelli':'Orlando Scarpelli','orlando scarpelli':'Orlando Scarpelli',
 'estadio municipal parque do sabia':'Parque do Sabiá','parque do sabia':'Parque do Sabiá',
 'estadio antonio accioly':'Antônio Accioly','estadio aderbal ramos da silva':'Ressacada',
 'estadio adelmar da costa carvalho':'Ilha do Retiro','estadio eladio de barros carvalho':'Aflitos'})
# Três registros remetem a estádios estrangeiros: usar o estádio da base de resultados,
# guardar evidência do conflito e suspender a capacidade associada ao cadastro incorreto.
suspect_stadium=matches.estadio.map(ascii_name).isin(['campus realzale gazteak','estadio parque maracana'])
matches[suspect_stadium].to_csv(AUD/'estadios_cadastro_incompativel.csv',index=False)
matches.loc[suspect_stadium,'estadio']=matches.loc[suspect_stadium,'estadio_resultados']
matches.loc[suspect_stadium,['capacidade_cadastrada','ocupacao_referencia']]=np.nan

matches['estadio_padronizado']=matches.estadio.map(lambda s:stadium_alias.get(ascii_name(s),str(s).strip()) if pd.notna(s) else None)
matches[['estadio','estadio_padronizado']].drop_duplicates().to_csv(AUD/'aliases_estadios.csv',index=False)

# %% [markdown]
# ## 3A. Contexto histórico de público em 2003–2006
# A fonte principal de público não possui observações por partida para 2003–2006.
# Uma série histórica agregada informa as médias anuais abaixo. Ela é útil para o gráfico
# de evolução do campeonato, mas não preenche `publico`, não permite ranking de clubes,
# ocupação ou correlação partida a partida e não deve ser misturada automaticamente à série
# Transfermarkt. Mantemos a definição e a fonte separadas para não criar falsa precisão.

# %%
media_publico_antiga=pd.read_csv(CUR/'publico_medio_anual_2003_2006.csv')
media_publico_antiga.to_csv(TAB/'publico_medio_anual_2003_2006.csv',index=False)
display(media_publico_antiga)

# %% [markdown]
# ## 3B. Público presente recente: 2025 e 2026
# Para 2025 e 2026 encontramos referências agregadas específicas do Flamengo. A CBF informa
# 62.313 presentes por jogo em 19 mandos de 2025; a comunicação do clube informa 62.467 em
# 14 mandos de 2026 após 28 rodadas. Esses números são úteis para uma curiosidade da apresentação,
# mas não entram na tabela de partidas: 2025 também possui uma série de público pagante com
# outra definição, e 2026 ainda é parcial.

# %%
media_publico_recente=pd.read_csv(CUR/'publico_medio_contexto_2025_2026.csv')
media_publico_recente.to_csv(TAB/'publico_medio_contexto_2025_2026.csv',index=False)
display(media_publico_recente)

# %% [markdown]
# ## 3. Estatísticas ofensivas e cobertura real
# Os zeros generalizados de chutes no alvo em 2015–2016 não são evidência de baixo desempenho.
# A análise principal desse campo começa em 2017 e termina em 2023. Blocos em que chutes,
# passes, faltas e escanteios estão todos zerados são tratados como ausência de coleta.
# Zeros isolados legítimos permanecem. Gols com zero chute no alvo são sinalizados para
# conferência — gols contra podem explicar alguns casos; não se exclui automaticamente.
# O complemento 2024–2026 amplia **chutes totais**, mas não inventa chutes no alvo.

# %%
s=pd.read_csv(RAW/'estatisticas_adao.csv').rename(columns={'partida_id':'id_adao','rodata':'rodada_stats','clube':'clube_original'})
s['clube']=s.clube_original.map(club)
s=s.merge(a[['id_adao']+KEY],on='id_adao',validate='many_to_one')
assert not s.duplicated(['id_adao','clube']).any()
s['bloco_zero']=s[['chutes','chutes_no_alvo','passes','faltas','escanteios']].eq(0).all(axis=1)
s['alvo_original']=s.chutes_no_alvo
s['total_original']=s.chutes
stat_coverage_raw=s.groupby('temporada').agg(registros=('clube','size'),
 alvo_positivo=('chutes_no_alvo',lambda x:int(x.gt(0).sum())),blocos_zerados=('bloco_zero','sum'))
stat_coverage_raw.to_csv(AUD/'cobertura_estatisticas_original.csv')
s['chutes_validos']=s.chutes.where(s.temporada.between(2015,2023)&~s.bloco_zero)
s['alvo_valido']=s.chutes_no_alvo.where(s.temporada.between(2017,2023)&~s.bloco_zero)
s['fonte_stats']='adao'
sm=pd.read_json(RAW/'partidas_sofascore.json'); ss=pd.read_json(RAW/'estatisticas_sofascore.json')
sm=sm[sm.temporada.ge(2024)].copy()
for c in ['mandante','visitante']:sm[c]=sm[c].map(club)
ss=ss[ss.temporada.ge(2024)].merge(sm[['partida_id']+KEY],on=['partida_id','temporada'],validate='many_to_one')
ss['clube']=np.where(ss.clube.eq('mandante'),ss.mandante,
                    np.where(ss.clube.eq('visitante'),ss.visitante,ss.clube))
ss['clube']=ss.clube.map(club)
ss['chutes_validos']=ss.chutes
ss['alvo_valido']=np.nan
ss['fonte_stats']='sofascore_espelho'
stat_cols=KEY+['clube','chutes_validos','alvo_valido','fonte_stats']
all_stats=pd.concat([s.loc[s.temporada.le(2023),stat_cols],ss[stat_cols]],ignore_index=True)
assert not all_stats.duplicated(KEY+['clube']).any()
# Só associar o complemento quando o placar da partida coincide com a base principal.
sc=sm.merge(matches[KEY+['gols_mandante','gols_visitante']],on=KEY,suffixes=('_s','_base'),validate='one_to_one')
bad_sf=sc[(sc.gols_mandante_s!=sc.gols_mandante_base)|(sc.gols_visitante_s!=sc.gols_visitante_base)]
bad_sf.to_csv(AUD/'conflitos_placar_sofascore.csv',index=False)
badkeys=set(map(tuple,bad_sf[KEY].to_numpy()))
all_stats=all_stats[~all_stats[KEY].apply(tuple,axis=1).isin(badkeys)|all_stats.temporada.lt(2024)]

home=matches.copy();away=matches.copy()
for d,side,opp in [(home,'mandante','visitante'),(away,'visitante','mandante')]:
    d['clube']=d[side];d['adversario']=d[opp];d['mando']='Casa' if side=='mandante' else 'Fora'
    d['gols_pro']=d['gols_'+side];d['gols_contra']=d['gols_'+opp];d['pontos']=d['pontos_'+side]
teams=pd.concat([home,away],ignore_index=True).merge(all_stats,on=KEY+['clube'],how='left',validate='one_to_one')
assert len(teams)==2*len(matches)
assert teams.groupby('partida_id').clube.nunique().eq(2).all()
invalid_shots=teams.alvo_valido.gt(teams.chutes_validos)|teams.alvo_valido.lt(0)|teams.chutes_validos.lt(0)
teams[invalid_shots].to_csv(AUD/'estatisticas_incompativeis.csv',index=False)
teams.loc[invalid_shots,['chutes_validos','alvo_valido']]=np.nan
teams[teams.alvo_valido.eq(0)&teams.gols_pro.gt(0)].to_csv(AUD/'gols_sem_chute_no_alvo_conferir.csv',index=False)
coverage=matches.groupby('temporada').agg(jogos=('partida_id','size'),publico_valido=('publico','count'),
 publico_positivo=('publico',lambda x:int(x.gt(0).sum())),ocupacao_calculavel=('ocupacao_referencia','count'))
coverage=coverage.join(teams.groupby('temporada').agg(equipes_jogo=('clube','size'),
 chutes_validos=('chutes_validos','count'),alvo_valido=('alvo_valido','count')))
coverage['cobertura_publico']=coverage.publico_valido/coverage.jogos
coverage['cobertura_alvo']=coverage.alvo_valido/coverage.equipes_jogo
coverage.to_csv(AUD/'cobertura_temporadas.csv')
display(coverage)

# %% [markdown]
# ## 4. Métricas, agregação e forma anterior ao jogo
# Aproveitamento = pontos obtidos / (3 × jogos), com vitória = 3 e empate = 1.
# Médias de público usam jogos com público válido, incluindo zeros confirmados. O denominador
# e a cobertura acompanham o resultado. **Não** tratar a média da amostra como média completa.
# Ranking histórico de casa/fora: temporadas completas, média das taxas anuais por clube;
# o ranking visual exige ao menos cinco temporadas, enquanto o teste inclui todos os clubes.
# Punições administrativas não são subtraídas dos pontos obtidos em campo. Os campeões são
# consultados em fonte externa, não inferidos apenas de uma soma de pontos.

# %%
complete_years=season_counts.loc[season_counts.completa,'temporada'].tolist()
cs=teams.groupby(['temporada','clube','mando']).agg(jogos=('partida_id','size'),pontos=('pontos','sum'),
 gols=('gols_pro','sum'),gols_sofridos=('gols_contra','sum'),chutes=('chutes_validos','mean'),
 alvo=('alvo_valido','mean'),n_alvo=('alvo_valido','count')).reset_index()
cs['aproveitamento']=cs.pontos/(3*cs.jogos)
att=matches.groupby(['temporada','mandante']).agg(jogos=('partida_id','size'),n_publico=('publico','count'),
 media_publico=('publico','mean'),mediana_publico=('publico','median'),total_publico=('publico',lambda x:x.sum(min_count=1)),
 positivos=('publico',lambda x:int(x.gt(0).sum())),tipo_publico=('tipo_publico',lambda x:x.mode().iat[0]),
 fonte_publico=('fonte_publico',lambda x:x.mode().iat[0] if len(x.mode()) else '')).reset_index().rename(columns={'mandante':'clube'})
att['cobertura']=att.n_publico/att.jogos
att=att.merge(cs[cs.mando.eq('Casa')][['temporada','clube','aproveitamento']],on=['temporada','clube'],validate='one_to_one')
standings=teams.groupby(['temporada','clube']).agg(jogos=('partida_id','size'),pontos=('pontos','sum'),
 vitorias=('pontos',lambda x:int(x.eq(3).sum())),gols=('gols_pro','sum'),gols_contra=('gols_contra','sum')).reset_index()
standings['aproveitamento']=standings.pontos/(3*standings.jogos)
paired=cs[cs.temporada.isin(complete_years)].pivot(index=['temporada','clube'],columns='mando',values='aproveitamento').dropna()
paired['diferenca']=paired.Casa-paired.Fora
fortress=paired.groupby('clube').agg(casa=('Casa','mean'),fora=('Fora','mean'),diferenca=('diferenca','mean'),temporadas=('diferenca','size')).sort_values('diferenca',ascending=False)
assert ((teams.pontos.isin([0,1,3]))).all()
assert np.allclose(matches.pontos_mandante+matches.pontos_visitante,np.where(matches.empate,2,3))
assert not matches.duplicated('partida_id').any()

# Forma = últimos cinco jogos anteriores, dentro da mesma temporada. Jogos inaugurais ficam ausentes.
teams=teams.sort_values(['temporada','clube','data','partida_id']).copy()
teams['pontos_ultimos5']=teams.groupby(['temporada','clube']).pontos.transform(lambda x:x.shift(1).rolling(5,min_periods=5).sum())
teams['fase']=pd.cut(teams.pontos_ultimos5,[-1,5,9,15],labels=['Baixa (0–5 pontos)','Intermediária (6–9)','Alta (10–15)'])
form=teams[teams.mando.eq('Casa')&teams.publico.gt(0)&teams.fase.notna()&~teams.temporada.isin([2020,2021])].copy()
form=form.merge(att[['temporada','clube','cobertura']],on=['temporada','clube'],validate='many_to_one')
form=form[form.cobertura.ge(.9)]
# Restringir às mesmas unidades clube-temporada com ao menos 3 jogos em cada grupo extremo.
form_groups=form.groupby(['temporada','clube','fase'],observed=True).agg(publico=('publico','mean'),n=('publico','size')).reset_index()
fp=form_groups.pivot(index=['temporada','clube'],columns='fase',values='publico')
fc=form_groups.pivot(index=['temporada','clube'],columns='fase',values='n')
low='Baixa (0–5 pontos)'; high='Alta (10–15)'
form_compare=fp[(fc[low]>=3)&(fc[high]>=3)].copy()
form_compare['razao_baixa_alta']=form_compare[low]/form_compare[high]
form_rank=form_compare.groupby('clube').agg(razao=('razao_baixa_alta','mean'),temporadas=('razao_baixa_alta','size')).sort_values('razao',ascending=False)

# %% [markdown]
# ## 5. Técnicas estatísticas e incerteza
# **Spearman:** associação entre público médio e aproveitamento em casa, agregada por clube,
# usando apenas clube-temporadas com pelo menos 90% de cobertura, mesma definição de público
# e temporadas completas. 2020–2021 ficam fora da análise principal de público; há sensibilidade.
# Gols costumam integrar as finalizações no alvo: parte da associação é esperada pela definição.
# Para finalizações, calcular médias de chutes no alvo e gols **nos mesmos jogos válidos**,
# primeiro por clube-temporada, depois por clube. IC por bootstrap de clubes (5.000 amostras).
#
# **Permutação pareada:** para cada clube, tirar a média das diferenças anuais de aproveitamento
# casa − fora. Sob a hipótese nula, inverter aleatoriamente o sinal dessas diferenças (50.000 vezes).
# Reportar diferença média, IC de 95% e p exploratório, sem confundir significância com causalidade.
# Clubes enfrentam uns aos outros e compartilham temporadas; os blocos não são perfeitamente
# independentes. Os intervalos e o teste são aproximações exploratórias, não prova causal.

# %%
def bootstrap_ci(values,fun=np.mean,B=5000,seed=SEED):
    rng=np.random.default_rng(seed);a=np.asarray(values,dtype=float)
    vals=np.asarray([fun(a[rng.integers(0,len(a),len(a))]) for _ in range(B)])
    return np.nanquantile(vals,[.025,.975])
def spearman_report(df,x,y,name):
    z=df[[x,y]].dropna();arr=z.to_numpy();rng=np.random.default_rng(SEED)
    rho=float(stats.spearmanr(arr[:,0],arr[:,1]).statistic)
    boots=[]
    for _ in range(5000):
        b=arr[rng.integers(0,len(arr),len(arr))]
        if len(np.unique(b[:,0]))>1 and len(np.unique(b[:,1]))>1:
            boots.append(stats.spearmanr(b[:,0],b[:,1]).statistic)
    lo,hi=np.quantile(boots,[.025,.975])
    return {'analise':name,'n_clubes':len(z),'rho':rho,'ic95_inf':float(lo),'ic95_sup':float(hi)}

att_stats=att[(att.tipo_publico=='presente_fonte')&att.cobertura.ge(.9)&att.temporada.isin(complete_years)&~att.temporada.isin([2020,2021])]
att_byclub=att_stats.groupby('clube').agg(media_publico=('media_publico','mean'),aproveitamento=('aproveitamento','mean'),temporadas=('temporada','size'))
shots_sample=teams[teams.alvo_valido.notna()&teams.temporada.isin(complete_years)]
shot_cs=shots_sample.groupby(['temporada','clube']).agg(alvo=('alvo_valido','mean'),gols=('gols_pro','mean'),n=('partida_id','size'))
shot_cs=shot_cs.join(teams.groupby(['temporada','clube']).size().rename('total_jogos'))
shot_cs=shot_cs[shot_cs.n/shot_cs.total_jogos>=.9]
shot_byclub=shot_cs.groupby('clube')[['alvo','gols']].mean()
correlations=[spearman_report(att_byclub,'media_publico','aproveitamento','Público × aproveitamento em casa'),
              spearman_report(shot_byclub,'alvo','gols','Finalizações no alvo × gols')]
diffs=fortress.diferenca.to_numpy();rng=np.random.default_rng(SEED)
observed=diffs.mean();null=(rng.choice([-1,1],size=(50000,len(diffs)))*diffs).mean(axis=1)
pvalue=float((1+(np.abs(null)>=abs(observed)).sum())/(len(null)+1))
lo,hi=bootstrap_ci(diffs)
test_result={'tecnica':'Permutação pareada por clube','n_clubes':len(diffs),'repeticoes':50000,
 'diferenca_aproveitamento':float(observed),'ic95_inf':float(lo),'ic95_sup':float(hi),'p_exploratorio':pvalue}
display(pd.DataFrame(correlations));display(pd.DataFrame([test_result]))

# %% [markdown]
# ## 6. Campeonato das arquibancadas
# O líder anual é o clube com maior média por jogo como mandante, incluindo zeros confirmados.
# Só se atribui um **título simbólico verificado na base** quando todos os clubes da temporada
# têm pelo menos 90% de cobertura de público por clube-temporada. Empate exato gera cotítulo;
# 2020 não tem campeão.
# Os anos agregados de 2003–2006 e 2025–2026 têm apenas referência/líder de amostra. Contagens de títulos separam as definições
# de público e usam as mesmas temporadas para comparar com os campeões oficiais.
# Cobertura alta não equivale a conferência independente de cada borderô.

# %%
official=pd.read_csv(CUR/'campeoes_oficiais.csv');official['clube']=official.clube.map(club)
leaders=[]
for year,g in att[att.n_publico.gt(0)].groupby('temporada'):
    # 90% por clube-temporada é o compromisso documentado entre cobertura e inclusão.
    # Assim 2019 não desaparece por um único jogo ausente; anos sem cobertura suficiente
    # continuam como líder de amostra, sem receber título simbólico.
    full=(g.cobertura.ge(.9)).all() and len(g)==len(att[att.temporada.eq(year)]) and year in complete_years
    positive=g.total_publico.sum()>0
    if not positive:continue
    best=g[g.media_publico.eq(g.media_publico.max())]
    for _,row in best.iterrows():
        leaders.append({'temporada':int(year),'clube':row.clube,'media_publico':row.media_publico,
            'tipo_publico':row.tipo_publico,'fonte_publico':row.fonte_publico,
            'cobertura_temporada':float(g.n_publico.sum()/att.loc[att.temporada.eq(year),'jogos'].sum()),
            'status':'Título simbólico: cobertura ≥90%' if full else 'Líder da amostra: sem título'})
leaders=pd.DataFrame(leaders)
paid25=pd.read_csv(CUR/'publico_pagante_2025.csv');paid25['clube']=paid25.clube.map(club)
paid25['media_publico']=paid25.publico_total/paid25.jogos_mandante
lead25=media_publico_recente[media_publico_recente.temporada.eq(2025)].iloc[0]
leaders=pd.concat([leaders,pd.DataFrame([{'temporada':2025,'clube':lead25.clube,'media_publico':lead25.media_publico,
 'tipo_publico':'informado_2025_presente','fonte_publico':'CBF','cobertura_temporada':np.nan,
 'status':'Líder da amostra: média agregada; sem título simbólico'}])],ignore_index=True)
leaders=leaders.merge(official[['temporada','clube']].rename(columns={'clube':'campeao_oficial'}),on='temporada',validate='many_to_one')
leaders['coincide']=leaders.clube.eq(leaders.campeao_oficial)
# Completa o quadro 2003–2026 sem fingir que médias agregadas são rankings por clube.
hist_rows=media_publico_antiga.assign(clube='—',media_publico=media_publico_antiga.media_publico_anual,
    tipo_publico='agregado_historico',fonte_publico='Wikipedia/Placar/RSSSF',
    cobertura_temporada=np.nan,status='Referência anual: sem ranking de clubes').drop(columns=['media_publico_anual','unidade','definicao','fonte','observacao'])
hist_rows['campeao_oficial']=hist_rows.temporada.map(official.set_index('temporada').clube)
hist_rows['coincide']=False
recent26=media_publico_recente[media_publico_recente.temporada.eq(2026)].copy()
recent26=recent26.rename(columns={'media_publico':'media_publico'}).assign(tipo_publico='informado_2026_parcial',fonte_publico='Clube do Flamengo',
    cobertura_temporada=np.nan,status='Líder parcial: média agregada; sem título simbólico')
recent26=recent26[['temporada','clube','media_publico','tipo_publico','fonte_publico','cobertura_temporada','status']]
recent26['campeao_oficial']=recent26.temporada.map(official.set_index('temporada').clube);recent26['coincide']=False
leaders=pd.concat([leaders,hist_rows[leaders.columns],recent26[leaders.columns]],ignore_index=True)
eligible=leaders[leaders.status.str.startswith('Título')&leaders.tipo_publico.eq('presente_fonte')]
audience_titles=eligible.groupby('clube').size().rename('titulos_publico').to_frame()
real_same=official[official.temporada.isin(eligible.temporada)].groupby('clube').size().rename('titulos_oficiais')
title_comparison=audience_titles.join(real_same,how='outer').fillna(0).astype(int).sort_values('titulos_publico',ascending=False)
display(Markdown('A regra foi calculada para todos os anos disponíveis. A tabela completa, com escudos, fonte, tipo de público, cobertura e comparação com o campeão oficial, aparece na seção de tabelas apresentáveis abaixo.'))

# %% [markdown]
# ### Tabela final do campeonato das arquibancadas
# A regra e sua tabela principal ficam juntas nesta seção. Esta é a única tabela de líderes
# de público exibida no notebook; as demais tabelas abaixo respondem a perguntas diferentes.

# %%
logos={}
for r in json.loads((ROOT/'assets'/'escudos_fontes.json').read_text()):
    try:c=club(r['clube_espn'])
    except ValueError:continue
    p=ROOT/'assets'/'escudos'/r['arquivo']
    if p.exists():logos[c]='data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode()
def club_badge(c):
    label=html.escape(str(c))
    if c in logos:return f'<img src="{logos[c]}" alt="" style="width:27px;height:27px;object-fit:contain;vertical-align:middle;margin-right:10px">{label}'
    return f'<span style="color:#49dc9e;font-weight:700;margin-right:10px">{label[:3].upper()}</span>{label}'
def nice_table(df,title,filename):
    d=df.copy()
    if 'clube' in d:d['clube']=d.clube.map(club_badge)
    sty=d.style.format(precision=2,na_rep='—').hide(axis='index').set_table_styles([
        {'selector':'','props':[('background',BG),('color',FG),('font-family','Arial'),('border-collapse','collapse'),('width','100%')]},
        {'selector':'th','props':[('padding','12px'),('text-align','left'),('color',GREEN),('border-bottom','2px solid #49dc9e')]},
        {'selector':'td','props':[('padding','10px 12px'),('border-bottom','1px solid #283748')]},
        {'selector':'tbody tr:nth-child(even)','props':[('background','#152233')]}])
    page='<html lang="pt-BR"><meta charset="utf-8"><title>'+html.escape(title)+'</title><body style="background:'+BG+';color:'+FG+';padding:30px"><h1>'+html.escape(title)+'</h1>'+sty.to_html()+'</body></html>'
    (TAB/filename).write_text(page,encoding='utf-8');display(HTML(page))

nice_table(leaders[['temporada','clube','media_publico','tipo_publico','fonte_publico','cobertura_temporada','status','campeao_oficial','coincide']],
 'Campeões de público e líderes da amostra','lideres_publico.html')

# %% [markdown]
# ## 7. Visualizações: leitura e interpretação
# Os gráficos abaixo têm tabela exportada, fonte e recorte explícitos. A leitura principal
# usa gráficos estáticos para funcionar offline; ao final há um explorador interativo por temporada.

# %%
chart_records=[]
def fmt(x,d=1):return f'{x:,.{d}f}'.replace(',','X').replace('.',',').replace('X','.')
def export_chart(fig,name,question,method,interpretation,limit,source,n):
    fig.tight_layout(rect=[0,.07,1,.97])
    fig.text(.02,.015,source+' | '+str(n),fontsize=8,color=MUTED)
    fig.savefig(FIG/(name+'.png'),dpi=170,bbox_inches='tight')
    fig.savefig(FIG/(name+'.svg'),bbox_inches='tight')
    display(DisplayImage(filename=str(FIG/(name+'.png'))))
    display(Markdown(f'**Pergunta:** {question}\n\n**Cálculo:** {method}\n\n**Leitura:** {interpretation}\n\n**Limite:** {limit}'))
    chart_records.append(dict(arquivo=name+'.png',pergunta=question,calculo=method,leitura=interpretation,limite=limit,fonte=source,n=str(n)))
    plt.close(fig)

# 1. Resultados por temporada (uma observação por jogo).
result_table=pd.crosstab(matches.temporada,matches.resultado).reindex(columns=['Mandante','Empate','Visitante'],fill_value=0)
result_pct=result_table.div(result_table.sum(axis=1),axis=0)*100
fig,ax=plt.subplots(figsize=(13,5))
result_pct.plot.bar(stacked=True,ax=ax,color=[GREEN,MUTED,BLUE],width=.85)
ax.set(title='Jogar em casa ainda faz diferença?',ylabel='% das partidas',xlabel='Temporada — 2026 parcial')
ax.legend(ncol=3,frameon=False,loc='upper center',bbox_to_anchor=(.5,1.0))
overall=matches[ matches.temporada.isin(complete_years)].resultado.value_counts(normalize=True)
export_chart(fig,'01_resultados','Quem vence mais: mandante ou visitante?',
 'Número de cada resultado dividido pelos jogos da temporada.',
 f'Nas temporadas completas, mandantes vencem {fmt(overall["Mandante"]*100)}% e visitantes {fmt(overall["Visitante"]*100)}%.',
 'Diferenças observacionais; mando reúne viagem, estádio, torcida e outros fatores.',
 'Adão Duque + Football-Data | 2003–2026',f'{len(matches):,} jogos; 2026 parcial')

# 2. Gols por jogo, sem comparar totais de temporadas de tamanhos diferentes.
goal_table=matches.groupby('temporada')[['gols_mandante','gols_visitante']].mean()
fig,ax=plt.subplots(figsize=(12,5))
ax.plot(goal_table.index,goal_table.gols_mandante,'o-',color=GREEN,label='Mandantes')
ax.plot(goal_table.index,goal_table.gols_visitante,'o-',color=BLUE,label='Visitantes')
ax.axvspan(2019.5,2021.5,color=GOLD,alpha=.12,label='Temporadas 2020–2021')
ax.set(title='Gols por partida: casa e fora',xlabel='Temporada — 2026 parcial',ylabel='Média de gols');ax.legend(frameon=False)
export_chart(fig,'02_gols','O mandante também marca mais gols?',
 'Média de gols de cada lado por temporada.',
 f'A diferença média por partida nas temporadas completas é {fmt(matches[matches.temporada.isin(complete_years)].saldo_mandante.mean(),2)} gol.',
 'A faixa temporal não identifica o efeito causal da pandemia.',
 'Adão Duque + Football-Data | 2003–2026',f'{len(matches)} jogos')

# 3. Público com corte explícito de cobertura e sem mistura de definições.
popular=['Flamengo','Corinthians','São Paulo','Palmeiras','Grêmio','Bahia']
att_plot=att[(att.tipo_publico=='presente_fonte')&att.cobertura.ge(.9)&att.clube.isin(popular)].copy()
fig,ax=plt.subplots(figsize=(13,5))
for c,color in zip(popular,[GOLD,GREEN,BLUE,'#dc839e','#bb9dea','#e69c5b']):
    v=att_plot[att_plot.clube.eq(c)].set_index('temporada').media_publico.reindex(range(2007,2024))
    ax.plot(v.index,v/1000,'o-',label=c,color=color,linewidth=1.6,markersize=4)
# Faixa histórica agregada: entra no mesmo eixo para leitura contínua, mas com estilo distinto.
media_liga_2007=matches[(matches.tipo_publico=='presente_fonte')&matches.publico.notna()]
media_liga_2007=media_liga_2007.groupby('temporada').publico.mean()
media_liga=pd.concat([media_publico_antiga.set_index('temporada').media_publico_anual,
                      media_liga_2007.loc[(media_liga_2007.index >= 2007) & (media_liga_2007.index <= 2023)]])
ax.plot(media_liga.index,media_liga/1000,'--o',color=FG,alpha=.8,linewidth=2.2,markersize=4,
        label='Média geral — fonte agregada 2003–06 / Transfermarkt 2007–23')
ax.axvline(2006.5,color=GOLD,alpha=.75,ls=':',linewidth=1.5)
ax.text(2006.7,ax.get_ylim()[1]*.92,'troca de fonte',color=GOLD,fontsize=9)
ax.axvspan(2019.5,2021.5,color=GOLD,alpha=.10)
ax.set(title='O tamanho da arquibancada ao longo dos anos',ylabel='Público médio informado (mil)',xlabel='Temporada — lacunas não são interpoladas')
ax.legend(ncol=3,frameon=False,fontsize=9)
export_chart(fig,'03_publico','Como evoluiu o público de seis clubes?',
 'Média por jogo com dado válido; exige ≥90% de cobertura em cada clube-temporada. Zeros confirmados entram na média.',
 'A linha branca reúne a média geral para permitir uma leitura contínua; os quatro primeiros pontos são agregados anuais de fonte histórica, e os seguintes vêm da série de partidas Transfermarkt.',
 'A troca de fonte em 2006/2007 impede tratar a linha branca como uma série perfeitamente homogênea. 2008 tem muitos zeros não confirmados; 2024 e 2025 ficam separados por diferença de definição.',
 'Base dos Dados / Transfermarkt | 2007–2023',f'{len(att_plot)} clube-temporadas exibidos')

# 4. Ocupação relativa ao cadastro, somente público positivo e mesma fonte.
occ=matches[matches.ocupacao_referencia.notna()&matches.publico.gt(0)&matches.temporada.between(2014,2023)].copy()
occ['faixa']=pd.cut(occ.ocupacao_referencia,[0,.2,.4,.6,.8,1],include_lowest=True,
 labels=['0–20%','20–40%','40–60%','60–80%','80–100%'])
occ_table=occ.groupby('faixa',observed=True).agg(jogos=('partida_id','size'),vitorias=('vitoria_mandante','sum'))
occ_table['taxa']=occ_table.vitorias/occ_table.jogos
fig,ax=plt.subplots(figsize=(10,5));bars=ax.bar(occ_table.index,occ_table.taxa*100,color=GREEN)
for bar,(_,r) in zip(bars,occ_table.iterrows()):ax.text(bar.get_x()+bar.get_width()/2,bar.get_height()+1,f'n={int(r.jogos)}',ha='center',fontsize=10)
ax.set(title='Estádio mais ocupado, mais vitórias?',ylabel='Vitórias do mandante (%)',xlabel='Público / capacidade cadastrada — aproximação',ylim=(0,80))
export_chart(fig,'04_ocupacao','Maior ocupação está associada a mais vitórias?',
 'Frequência observada de vitória em faixas fixas de 20 pontos percentuais; apenas jogos com público positivo.',
 'As barras comparam amostras de jogos diferentes. É necessário observar também o tamanho de cada grupo.',
 'Capacidade histórica não confirmada; composição dos clubes e força dos adversários podem explicar diferenças.',
 'Base dos Dados / Transfermarkt + resultados | 2014–2023',f'{len(occ)} jogos; sem imputar capacidade')

# 5. Finalizações: gols e chutes calculados nos mesmos jogos válidos.
shot_plot=shots_sample.groupby('alvo_valido').agg(gols=('gols_pro','mean'),n=('partida_id','size'))
fig,ax=plt.subplots(figsize=(11,5));ax.scatter(shot_byclub.alvo,shot_byclub.gols,s=60,color=GREEN,alpha=.85)
for c in ['Flamengo','Palmeiras','Corinthians','São Paulo','Bahia']:
    if c in shot_byclub.index:ax.annotate(c,(shot_byclub.loc[c,'alvo'],shot_byclub.loc[c,'gols']),xytext={'São Paulo':(8,-16),'Bahia':(-32,14)}.get(c,(5,4)),textcoords='offset points',fontsize=9)
ax.set(title='Criar finalizações no alvo e marcar gols',xlabel='Média de finalizações no alvo por equipe/jogo',ylabel='Média de gols nos mesmos jogos')
rho=correlations[1]
export_chart(fig,'05_finalizacoes','Quem finaliza mais no alvo costuma marcar mais?',
 'Médias por clube-temporada com ≥90% de cobertura, seguidas da média das temporadas por clube.',
 f'Spearman ρ={fmt(rho["rho"],2)}, IC95% [{fmt(rho["ic95_inf"],2)}; {fmt(rho["ic95_sup"],2)}], {rho["n_clubes"]} clubes.',
 'É associação durante o jogo; não mede qualidade das chances (xG) nem prevê um resultado antes da partida.',
 'Adão Duque | 2017–2023',f'{len(shots_sample)} equipes-jogo disponíveis; filtro por cobertura')

# 6. Fortaleza: taxas, mínimo de temporadas e diferenças em pontos percentuais.
fort_plot=fortress[fortress.temporadas.ge(5)].head(12).sort_values('diferenca')
fig,ax=plt.subplots(figsize=(11,6));ax.barh(fort_plot.index,fort_plot.diferenca*100,color=GOLD)
ax.set(title='Fortalezas: quanto o aproveitamento sobe em casa?',xlabel='Casa − fora (pontos percentuais); média das temporadas completas')
export_chart(fig,'06_fortalezas','Quais clubes apresentam maior diferença entre casa e fora?',
 'Diferença de aproveitamento em cada temporada, depois média por clube; ao menos cinco temporadas.',
 f'O teste com todos os {len(fortress)} clubes estima diferença média de {fmt(observed*100)} p.p.; p exploratório={pvalue:.5f}.',
 'O ranking depende dos anos de participação; força dos adversários, calendário e estádio não foram isolados.',
 'Resultados | 2003–2025',f'{len(fort_plot)} clubes exibidos')

# 7. Janela temporal próxima à pandemia, com 2024 já completo para resultados.
pand=matches[matches.temporada.between(2017,2024)].copy()
pand['grupo']=np.select([pand.temporada.le(2019),pand.temporada.le(2021)],['2017–2019','2020–2021'],default='2022–2024')
pand_table=pd.crosstab(pand.grupo,pand.resultado).reindex(columns=['Mandante','Empate','Visitante'])
pand_pct=pand_table.div(pand_table.sum(axis=1),axis=0)*100
fig,ax=plt.subplots(figsize=(11,5));pand_pct.plot.bar(ax=ax,color=[GREEN,MUTED,BLUE],rot=0)
ax.set(title='O mando antes, durante e depois das restrições',ylabel='% das partidas',xlabel='Temporadas');ax.legend(frameon=False)
export_chart(fig,'07_pandemia','A distribuição dos resultados mudou entre os períodos?',
 'Proporções por jogo: 2017–2019, 2020–2021 e 2022–2024. A classificação é temporal.',
 'A comparação inclui jogos com público em 2021. Uma tabela adicional separa público registrado zero e positivo.',
 'Mudanças de equipes, calendário e regras impedem atribuir a diferença exclusivamente à torcida.',
 'Resultados | 2017–2024',f'{len(pand)} jogos')

# 8. Estádios: normalização explícita e comparação em janela homogênea.
stadium_sample=matches[matches.temporada.between(2014,2023)&~matches.temporada.isin([2020,2021])&matches.publico.gt(0)]
stadiums=stadium_sample.groupby('estadio_padronizado').agg(
    media=('publico','mean'),jogos=('partida_id','size'),
    clubes_mandantes=('mandante','nunique'),temporadas=('temporada','nunique')
).query('jogos >= 30').sort_values('media',ascending=False)
st=stadiums.head(10).sort_values('media')
fig,ax=plt.subplots(figsize=(11,6));ax.barh(st.index,st.media/1000,color=BLUE)
ax.set(title='Arquibancadas que recebem mais gente',xlabel='Público médio informado (mil); jogos com público positivo')
export_chart(fig,'08_estadios','Quais estádios têm maiores médias de público observadas?',
 'Média nos jogos com público positivo; mínimo de 30 partidas; exclui 2020–2021.',
 'O ranking descreve os jogos da amostra; a média não é uma medida da torcida do estádio nem de um clube.',
 'Maracanã reúne Flamengo, Fluminense e mandos/eventos de períodos diferentes; Neo Química Arena é fortemente concentrada no Corinthians. Capacidade histórica e composição dos clubes não foram controladas.',
 'Base dos Dados / Transfermarkt | 2014–2019 e 2022–2023',f'{len(stadium_sample)} jogos antes do mínimo por estádio')

# 9. Títulos simbólicos com a mesma definição e mesmas temporadas para os dois rankings.
fig,ax=plt.subplots(figsize=(11,5))
title_comparison.rename(columns={'titulos_publico':'Público','titulos_oficiais':'Oficiais'}).plot.bar(ax=ax,color=[GOLD,GREEN],rot=20)
ax.yaxis.set_major_locator(MaxNLocator(integer=True));ax.set(title='E se a arquibancada entregasse a taça?',ylabel='Títulos no recorte elegível',xlabel='Clube');ax.legend(frameon=False)
yrs=', '.join(map(str,sorted(eligible.temporada.unique())))
export_chart(fig,'09_titulos_publico','Quem seria campeão pela média de público?',
 'Um título simbólico por ano com dados completos de todos os clubes; somente público da série Transfermarkt.',
 f'Temporadas elegíveis: {yrs}. Os demais anos aparecem na tabela como líderes de amostra, sem título.',
 'Não representa toda a era dos pontos corridos. 2024 tem definição não comprovada; 2025 é público pagante separado.',
 'Transfermarkt + campeões verificados',f'{eligible.temporada.nunique()} temporadas comparáveis')

# 10. Correlação público e aproveitamento com o mesmo nível de agregação da estatística.
fig,ax=plt.subplots(figsize=(10,5));ax.scatter(att_byclub.media_publico/1000,att_byclub.aproveitamento*100,color=GOLD,s=65)
for c in ['Flamengo','Corinthians','São Paulo','Palmeiras']:
    if c in att_byclub.index:ax.annotate(c,(att_byclub.loc[c,'media_publico']/1000,att_byclub.loc[c,'aproveitamento']*100),xytext=(4,3),textcoords='offset points',fontsize=9)
ax.set(title='Público médio e aproveitamento em casa',xlabel='Público médio informado (mil)',ylabel='Aproveitamento em casa (%)')
rho=correlations[0]
export_chart(fig,'10_publico_desempenho','Clubes com mais público têm maior aproveitamento?',
 'Médias anuais elegíveis por clube; mesmo conjunto de clube-temporadas para as duas variáveis.',
 f'Spearman ρ={fmt(rho["rho"],2)}, IC95% [{fmt(rho["ic95_inf"],2)}; {fmt(rho["ic95_sup"],2)}].',
 'Orçamento, tamanho do clube e desempenho podem influenciar o público; a direção causal não é identificada.',
 'Transfermarkt + resultados | cobertura ≥90%; sem 2020–2021',f'{len(att_byclub)} clubes')

# %% [markdown]
# ### 7.1 Fortalezas casa–fora
# **O que a tabela explica:** quais clubes tiveram maior aproveitamento em casa e fora.
# **Qualidade:** cada temporada tem o mesmo peso dentro do clube; a tabela exige ao menos
# cinco temporadas. Ela descreve desempenho em campo e não é ranking oficial de títulos.

# %%
nice_table(fortress.reset_index().assign(casa=lambda d:d.casa*100,fora=lambda d:d.fora*100,diferenca=lambda d:d.diferenca*100).head(20),
 'Aproveitamento em casa e fora (%) — temporadas completas','fortalezas.html')

# %% [markdown]
# ### 7.2 Público pagante de 2025
# **O que a tabela explica:** o total e a média anual de público pagante por mandante.
# **Qualidade:** é uma fonte agregada por clube-temporada; não deve ser expandida em jogos
# fictícios nem misturada ao público presente da série Transfermarkt.

# %%
nice_table(paid25[['clube','jogos_mandante','publico_total','media_publico']].sort_values('media_publico',ascending=False),
 'Público pagante 2025 — agregado anual, série separada','publico_pagante_2025.html')

# %% [markdown]
# ### 7.3 Ranking de aproveitamento como mandante
# **O que a tabela explica:** os clubes com maior taxa média de pontos em casa.
# **Qualidade:** o mínimo de cinco temporadas reduz rankings baseados em poucas participações;
# ainda assim, força dos adversários e mudanças de estádio não são controladas.

# %%
home_ranking=fortress[fortress.temporadas.ge(5)].sort_values('casa',ascending=False).reset_index()
nice_table(home_ranking.assign(casa=lambda d:d.casa*100,fora=lambda d:d.fora*100,diferenca=lambda d:d.diferenca*100),
 'Ranking por aproveitamento como mandante (%) — mínimo 5 temporadas','ranking_mandantes.html')

# %% [markdown]
# ### 7.4 Títulos oficiais no recorte dos pontos corridos
# **O que a tabela explica:** a contagem de campeonatos oficiais por clube desde 2003.
# **Qualidade:** títulos vêm da curadoria oficial; pontos em campo não recebem deduções
# administrativas automaticamente.

# %%
official_counts=official.groupby('clube').agg(titulos=('temporada','size'),anos=('temporada',lambda x:', '.join(x.astype(str)))).sort_values('titulos',ascending=False).reset_index()
nice_table(official_counts,'Títulos oficiais nos pontos corridos — 2003–2026, título de 2026 confirmado','titulos_oficiais.html')

# %% [markdown]
# ### 7.5 Estádios com maior média observada
# **O que a tabela explica:** a média de público nos jogos da amostra por estádio.
# **Qualidade e limite:** isto não mede “qual estádio tem a maior torcida”. O Maracanã reúne
# Flamengo, Fluminense, visitantes e diferentes mandos; a Neo Química Arena é concentrada
# no Corinthians. A tabela mostra jogos, clubes mandantes e temporadas para deixar essa
# composição visível. Capacidade histórica e força dos clubes não foram controladas.

# %%
nice_table(stadiums.reset_index().head(15),
 'Média de público observada por estádio — não é ranking de torcida','estadios.html')

# %% [markdown]
# ### 7.6 Explorador interativo
# **O que ele explica:** como o aproveitamento de cada clube varia por temporada e mando.
# **Qualidade:** é ferramenta exploratória; os filtros não mudam os critérios de cobertura
# nem transformam a visualização em teste estatístico.

# %%
interactive=cs.copy();interactive['aproveitamento_pct']=interactive.aproveitamento*100
figi=px.scatter(interactive,x='jogos',y='aproveitamento_pct',color='mando',hover_name='clube',
 animation_frame='temporada',hover_data=['pontos','gols','gols_sofridos'],
 color_discrete_map={'Casa':GREEN,'Fora':BLUE},range_y=[0,100],range_x=[0,24],
 title='Explore o aproveitamento por temporada • 2026 parcial',labels={'aproveitamento_pct':'Aproveitamento (%)','jogos':'Jogos'})
figi.update_layout(template='plotly_dark',paper_bgcolor=BG,plot_bgcolor=BG)
figi.write_html(OUT/'explorador_interativo.html',include_plotlyjs=True,full_html=True)
display(HTML(pio.to_html(figi,include_plotlyjs=True,full_html=False)))

# %% [markdown]
# ## 8. Auditoria, sensibilidade e exportação
# A revisão compara fontes, cobertura, cardinalidade das junções e invariantes aritméticas.
# Outliers de público são sinalizados dentro da temporada pelo limite Q3 + 1,5 × IQR;
# permanecem na análise principal. A sensibilidade compara correlações com/sem extremos,
# com cobertura de 90%/100% e com/sem temporadas de restrição.
# A classificação por contexto temporal não é um experimento controlado.

# %%
pos=matches.publico.where(matches.publico.gt(0))
q1=pos.groupby(matches.temporada).transform(lambda x:x.quantile(.25))
q3=pos.groupby(matches.temporada).transform(lambda x:x.quantile(.75))
matches['outlier_publico_iqr']=pos.gt(q3+1.5*(q3-q1))
matches[matches.outlier_publico_iqr].to_csv(AUD/'outliers_publico_preservados.csv',index=False)
sens=[]
for threshold in [.9,1.]:
    for exclude_pandemic in [True,False]:
        z=att[att.tipo_publico.eq('presente_fonte')&att.cobertura.ge(threshold)&att.temporada.isin(complete_years)]
        if exclude_pandemic:z=z[~z.temporada.isin([2020,2021])]
        by=z.groupby('clube')[['media_publico','aproveitamento']].mean().dropna()
        sens.append({'cenário':f'cobertura≥{threshold:.0%}; excluir2020_21={exclude_pandemic}',
          'n_clubes':len(by),'rho':float(stats.spearmanr(by.media_publico,by.aproveitamento).statistic)})
trim=matches[~matches.outlier_publico_iqr&matches.publico.notna()&matches.temporada.between(2007,2023)&~matches.temporada.isin([2020,2021])]
trim=trim.groupby(['temporada','mandante']).publico.mean().rename('media_sem_extremos').reset_index().rename(columns={'mandante':'clube'})
trim=att_stats.merge(trim,on=['temporada','clube'],validate='one_to_one').groupby('clube')[['media_sem_extremos','aproveitamento']].mean()
sens.append({'cenário':'mesmas unidades elegíveis; média sem extremos IQR (só sensibilidade)',
 'n_clubes':len(trim),'rho':float(stats.spearmanr(trim.media_sem_extremos,trim.aproveitamento).statistic)})
sensitivity=pd.DataFrame(sens);display(sensitivity)
crowd_comparison=matches[matches.temporada.isin([2020,2021])&matches.publico.notna()].copy()
crowd_comparison['situacao']=np.where(crowd_comparison.publico.eq(0),'Zero registrado','Público positivo')
crowd_comparison=crowd_comparison.groupby(['temporada','situacao']).agg(jogos=('partida_id','size'),vitorias_mandante=('vitoria_mandante','mean'))
display(crowd_comparison)

audit_summary={
 'data_corte':'2026-11-25','jogos_total':len(matches),'clubes':int(teams.clube.nunique()),
 'temporadas':int(matches.temporada.nunique()),'jogos_2026':int(matches.temporada.eq(2026).sum()),
 'jogos_comparados_adao_football':len(check),'conflitos_placar_adao_football':len(score_conflicts),
 'jogos_comparados_transfermarkt':len(tm_join),'conflitos_placar_transfermarkt':len(tm_conflicts),
 'datas_transfermarkt_divergentes':int(tm_join.data.ne(tm_join.data_transfermarkt).sum()),
 'conflitos_ou_resultados_ausentes_sofascore':len(bad_sf),
 'zeros_publico_quarentena':int(matches.status_publico.eq('zero_nao_confirmado').sum()),
 'publico_valido':int(matches.publico.notna().sum()),'registros_publico_confirmados_documentalmente':len(corrections),
 'formatos_ambiguos_2024':int(n.formato_ambiguo_2024.sum()),
 'formatos_ambiguos_2024_nao_resolvidos':int(matches.status_publico.eq('formato_ambiguo_quarentena').sum()),
 'outliers_preservados':int(matches.outlier_publico_iqr.sum()),
 'estadios_incompativeis_corrigidos':int(suspect_stadium.sum()),
 'ocupacoes_incompativeis':int(bad_occ.sum()),'alvo_valido_equipes_jogo':int(teams.alvo_valido.notna().sum()),
 'escudos_disponiveis':len(logos),'temporadas_titulos_publico_comparaveis':sorted(map(int,eligible.temporada.unique()))}

exports={'partidas_tratadas':matches,'equipes_partidas':teams,'clubes_temporadas':cs,
 'publico_clube_temporada':att,'classificacao_pontos_em_campo':standings,
 'lideres_publico':leaders,'fortalezas':fortress.reset_index(),'torcida_fase':form_compare.reset_index(),
 'publico_pagante_2025':paid25,'titulos_comparacao':title_comparison.reset_index(),'ranking_mandantes':home_ranking,
 'sensibilidade':sensitivity,'correlacoes':pd.DataFrame(correlations),
 'teste_permutacao':pd.DataFrame([test_result]),'resultados_temporada':result_table.reset_index(),
 'gols_temporada':goal_table.reset_index(),'ocupacao_faixas':occ_table.reset_index(),
 'pandemia_resultados':pand_table.reset_index(),'pandemia_publico_registrado':crowd_comparison.reset_index(),
 'estadios':stadiums.reset_index(),'finalizacoes_clubes':shot_byclub.reset_index()}
for name,frame in exports.items():frame.to_csv(TAB/(name+'.csv'),index=False)
(AUD/'resumo_qualidade.json').write_text(json.dumps(audit_summary,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'explicacoes_graficos.json').write_text(json.dumps(chart_records,ensure_ascii=False,indent=2),encoding='utf-8')
summary={'auditoria':audit_summary,'estatistica':{'correlacoes':correlations,'teste':test_result},
 'taxas_completas':overall.to_dict(),'lideres_publico_comparaveis':title_comparison.index[title_comparison.titulos_publico.eq(title_comparison.titulos_publico.max())].tolist() if len(title_comparison) else []}
(OUT/'resumo_resultados.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
display(pd.Series(audit_summary,name='Auditoria'))

# %% [markdown]
# ## 9. Conclusões e próximos passos
# A execução abaixo resume os resultados efetivamente encontrados. O relatório de auditoria
# distingue erros corrigidos, valores excluídos e lacunas não resolvidas. Não afirmar que
# maior público **causa** vitória nem que finalizações medem xG.
#
# **Pendências:** conferir zeros históricos em borderôs; validar capacidades por estádio/ano;
# obter público por jogo de 2025–2026 com definição uniforme; confirmar o tipo de público de
# 2024; ampliar chutes no alvo recentes. Soluções detalhadas estão no README e no relatório.
# O repositório GitHub e o artigo SBC continuam como etapas de entrega externa. Professores
# devem ser os últimos autores do artigo. Este pacote não foi submetido a periódico/congresso.

# %%
conclusions=f'''### Resultados deste recorte
- **{fmt(len(matches),0)} partidas**, {teams.clube.nunique()} clubes, de 2003 a 2026; {audit_summary['jogos_2026']} jogos de 2026 no snapshot.
- Temporadas completas: **{fmt(overall['Mandante']*100)}%** de vitórias dos mandantes e **{fmt(overall['Visitante']*100)}%** dos visitantes.
- Diferença média por clube entre aproveitamento em casa e fora: **{fmt(observed*100)} p.p.**, IC95% **[{fmt(lo*100)}; {fmt(hi*100)}]**; teste exploratório, não causal.
- Público × aproveitamento: Spearman **{fmt(correlations[0]['rho'],2)}**. Finalizações no alvo × gols: **{fmt(correlations[1]['rho'],2)}**.
- Os títulos simbólicos de público comparáveis usam apenas **{yrs}**. A tabela dos demais anos identifica líderes de amostra e definições diferentes.
- **{audit_summary['zeros_publico_quarentena']} zeros de público** ficaram em quarentena; **{len(corrections)} registros** foram confirmados ou corrigidos com evidência documental; **{audit_summary['formatos_ambiguos_2024_nao_resolvidos']} públicos ambíguos de 2024** permanecem ausentes.

As inferências dependem da qualidade das fontes, da seleção de temporadas e da repetição dos clubes. Consulte os intervalos, a sensibilidade e as exclusões antes de levar um número ao slide.
'''
display(Markdown(conclusions))
(OUT/'conclusoes.md').write_text(conclusions,encoding='utf-8')
print('Execução concluída. Dados, gráficos, tabelas e auditoria em:',OUT)
