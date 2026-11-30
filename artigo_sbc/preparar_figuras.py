from pathlib import Path
import json, sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
HERE=Path(__file__).resolve().parent
T=ROOT/'saidas/tabelas'
if not (T/'partidas_tratadas.csv').exists():
    T=HERE/'evidencias'
m=pd.read_csv(T/'partidas_tratadas.csv')
a=pd.read_csv(T/'publico_clube_temporada.csv',float_precision='round_trip')
s=pd.read_csv(T/'finalizacoes_clubes.csv',float_precision='round_trip')
summary_path=ROOT/'saidas/resumo_resultados.json'
if not summary_path.exists():
    summary_path=HERE/'evidencias/resumo_resultados.json'
r=json.loads(summary_path.read_text())
eligible=a[(a.tipo_publico=='presente_fonte')&(a.cobertura>=.9)&(a.temporada<2026)&(~a.temporada.isin([2020,2021]))]
p=eligible.groupby('clube')[['media_publico','aproveitamento']].mean()
assert len(m)==9524 and len(m[m.temporada<2026])==9165
assert m.partida_id.nunique()==len(m)
assert np.isclose(spearmanr(p.media_publico,p.aproveitamento).statistic,r['estatistica']['correlacoes'][0]['rho'])
assert np.isclose(spearmanr(s.alvo,s.gols).statistic,r['estatistica']['correlacoes'][1]['rho'])
f=pd.read_csv(T/'fortalezas.csv')
assert np.isclose(f.diferenca.mean(),r['estatistica']['teste']['diferenca_aproveitamento'])
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.2,'pdf.fonttype':42})
def finish(fig,name):
    fig.tight_layout()
    fig.savefig(HERE/'figuras'/f'{name}.pdf',bbox_inches='tight')
    fig.savefig(HERE/'figuras'/f'{name}.png',dpi=250,bbox_inches='tight')
    plt.close(fig)
v=pd.crosstab(m.temporada,m.resultado).reindex(columns=['Mandante','Empate','Visitante'])
v=v.div(v.sum(axis=1),axis=0)*100
fig,ax=plt.subplots(figsize=(6.2,2.6))
for label,style,col in [('Mandante','o-','.15'),('Empate','s--','.45'),('Visitante','^:','.65')]:
    ax.plot(v.index,v[label],style,color=col,label=label,markersize=3)
ax.axvspan(2025.5,2026.3,color='.9');ax.set(xlabel='Temporada (2026 parcial)',ylabel='Partidas (%)',ylim=(0,65));ax.legend(ncol=3,frameon=False,fontsize=9)
finish(fig,'resultados')
g=m.groupby('temporada')[['gols_mandante','gols_visitante']].mean()
fig,ax=plt.subplots(figsize=(6.2,2.5))
ax.plot(g.index,g.gols_mandante,'o-',color='.15',label='Mandante',markersize=3)
ax.plot(g.index,g.gols_visitante,'s--',color='.55',label='Visitante',markersize=3)
ax.axvspan(2025.5,2026.3,color='.9');ax.set(xlabel='Temporada (2026 parcial)',ylabel='Gols por partida',ylim=(0,2.1));ax.legend(frameon=False,ncol=2)
finish(fig,'gols')
fig,ax=plt.subplots(figsize=(6.2,2.65))
ax.scatter(p.media_publico/1000,p.aproveitamento*100,c='.2',s=25)
ax.set(xlabel='Média das médias anuais de público (mil)',ylabel='Aproveitamento em casa (%)')
ax.set_title('40 clubes; 279 clube-temporadas; Spearman ρ = 0,563',fontsize=9,loc='left')
finish(fig,'publico')
fig,ax=plt.subplots(figsize=(6.2,2.65))
ax.scatter(s.alvo,s.gols,c='.2',s=25)
ax.set(xlabel='Finalizações no alvo por equipe-jogo',ylabel='Gols por equipe-jogo')
ax.set_title('30 clubes; 2017–2023; Spearman ρ = 0,916',fontsize=9,loc='left')
finish(fig,'finalizacoes')
pan=pd.read_csv(T/'pandemia_resultados.csv').set_index('grupo')
counts=pan.sum(axis=1);pan=pan.div(counts,axis=0)*100
fig,ax=plt.subplots(figsize=(6.2,2.6))
pan.plot.bar(ax=ax,color=['.2','.55','.85'],edgecolor='black',linewidth=.5,rot=0)
ax.set(xlabel='Janelas temporais',ylabel='Partidas (%)',ylim=(0,65))
ax.legend(ncol=3,frameon=False,fontsize=9,loc='lower center',bbox_to_anchor=(.5,1.02))
for i,n in enumerate(counts):ax.text(i,55,f'n = {n}',ha='center',fontsize=9)
finish(fig,'pandemia')
historico_path=ROOT/'dados/curadoria/lideres_publico_historico_2003_2025.csv'
campeoes_path=ROOT/'dados/curadoria/campeoes_oficiais.csv'
if not historico_path.exists():
    historico_path=HERE/'evidencias/lideres_publico_historico_2003_2025.csv'
if not campeoes_path.exists():
    campeoes_path=HERE/'evidencias/campeoes_oficiais.csv'
h=pd.read_csv(historico_path)
o=pd.read_csv(campeoes_path)
assert len(h)==22 and set(h.temporada)==set(range(2003,2026))-{2020}
assert len(o)==24 and set(o.temporada)==set(range(2003,2027))
pub=h.groupby('clube').size()
tit_2025=o[o.temporada<=2025].groupby('clube').size()
tit_2026=o.groupby('clube').size()
joined=h.merge(o[['temporada','clube']].rename(columns={'clube':'campeao'}),on='temporada',validate='one_to_one')
coincidencias=int(joined.clube.eq(joined.campeao).sum())
assert pub['Flamengo']==9 and tit_2025['Flamengo']==4 and tit_2026['Flamengo']==5
assert coincidencias==12
clubs=sorted(set(pub.index)|set(tit_2026.index),key=lambda c:(-pub.get(c,0),-tit_2026.get(c,0),c))
rows=['\\begin{tabular}{lrrr}', '\\toprule',
      'Clube & Lideranças de público & Títulos até 2025 & Títulos até 2026 \\\\', '\\midrule']
for club in clubs:
    rows.append(f'{club} & {pub.get(club,0)} & {tit_2025.get(club,0)} & {tit_2026.get(club,0)} \\\\')
rows.extend(['\\bottomrule','\\end{tabular}'])
(HERE/'figuras/tabela_publico_titulos.tex').write_text('\n'.join(rows)+'\n')
markers={'Flamengo':'o','Corinthians':'s','Cruzeiro':'D','Grêmio':'v','Palmeiras':'^','Atlético-MG':'P'}
fig,ax=plt.subplots(figsize=(6.2,2.9))
for club,part in h.groupby('clube'):
    ax.scatter(part.temporada,part.media_publico/1000,marker=markers[club],
               facecolor='.25',edgecolor='white',linewidth=.5,s=36,label=club,zorder=3)
ax.scatter([2004],[13.547],facecolors='none',edgecolors='black',s=125,linewidth=1,zorder=4)
ax.axvspan(2019.5,2020.5,color='.91',zorder=0)
ax.axvline(2020,color='.6',linestyle=':',linewidth=.8)
ax.set(xlim=(2002.5,2025.5),ylim=(0,66),xlabel='Temporada encerrada',
       ylabel='Média do líder (mil/jogo)')
ax.set_xticks(np.arange(2003,2026,2))
ax.legend(ncol=3,frameon=False,fontsize=7,loc='upper left')
finish(fig,'lideres_historicos')
summary={'python':sys.version.split()[0],'partidas':len(m),'partidas_completas':9165,'clubes_publico':len(p),'clube_temporadas_publico':len(eligible),'clubes_finalizacoes':len(s),'clubes_mando':len(f),'gols_completas':m[m.temporada<2026][['gols_mandante','gols_visitante']].mean().to_dict(),'taxas_pandemia':pan.to_dict(),'checagens_numericas':'aprovadas'}
summary['lideres_publico_historicos']=len(h)
summary['liderancas_flamengo']=int(pub['Flamengo'])
summary['titulos_flamengo_ate_2025']=int(tit_2025['Flamengo'])
summary['titulos_flamengo_ate_2026']=int(tit_2026['Flamengo'])
summary['coincidencias_lider_campeao']=coincidencias
(HERE/'conferencia_numerica.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
print(json.dumps(summary,ensure_ascii=False,indent=2))
