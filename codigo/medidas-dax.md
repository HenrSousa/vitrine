# Medidas DAX selecionadas

Trechos reais dos modelos de dados dos dashboards. Os projetos completos ficam em repositório privado.

## Painel Executivo

**Atingimento da Meta**: Receita ÷ meta comercial.

```dax
Atingimento da Meta = DIVIDE([Receita], [Meta de Receita])
```

**Sc Realizado**: Scorecard dinâmico: uma única medida devolve o indicador da linha da tabela.

```dax
Sc Realizado =
VAR _i = SELECTEDVALUE(dIndicador[Id Indicador])
RETURN SWITCH(_i, 1, [Receita], 2, [Atingimento da Meta], 3, [Margem Bruta %], 4, [Margem EBITDA], 5, [OTIF], 6, [Frete %], 7, [Nível de Serviço], 8, [Saldo de Caixa])
```

**Insight Região**: Texto automático que identifica a regional líder e a mais pressionada.

```dax
Insight Região =
VAR _t = FILTER(ADDCOLUMNS(VALUES(dRegiao[Região]), "@a", [Atingimento da Meta], "@e", [Margem EBITDA], "@o", [OTIF]), NOT ISBLANK([@a]))
VAR _m = TOPN(1, _t, [@a], DESC)
VAR _p = TOPN(1, _t, [@a], ASC)
RETURN MAXX(_m, dRegiao[Região]) & " lidera o atingimento (" & FORMAT(MAXX(_m, [@a]), "0.0%") & " da meta). " & MAXX(_p, dRegiao[Região]) &
    " é a regional mais pressionada: " & FORMAT(MAXX(_p, [@a]), "0.0%") & " da meta e OTIF de " & FORMAT(MAXX(_p, [@o]), "0.0%") & "."
```

## Aquisição & Retenção de Clientes

**CAC**: Custo de aquisição por cliente.

```dax
CAC = DIVIDE([Investimento], [Novos Clientes])
```

**LTV/CAC**: Retorno do cliente sobre o custo de aquisição.

```dax
LTV/CAC = DIVIDE([LTV], [CAC])
```

**Retenção M6**: Retenção no 6º mês, considerando só coortes que já completaram 6 meses.

```dax
Retenção M6 =
VAR _b = CALCULATE(COUNTROWS(dCliente), dCliente[Idade (meses)] >= 6)
RETURN DIVIDE(CALCULATE(DISTINCTCOUNT(fAtividade[id_cliente]), fAtividade[mes_vida] = 6), _b)
```

## Previsão de Demanda

**WAPE**: Erro percentual ponderado pelo valor vendido.

```dax
WAPE = DIVIDE([Erro Absoluto], [Real])
```

**Acurácia**: 1 − WAPE.

```dax
Acurácia = IF(NOT ISBLANK([Real]), 1 - [WAPE])
```

**Real Mesmo Período AA**: Base de comparação do horizonte previsto com o mesmo período do ano anterior.

```dax
Real Mesmo Período AA = CALCULATE([Real], REMOVEFILTERS(dCalendario), TREATAS(SELECTCOLUMNS(FILTER(VALUES(dCalendario[Data]), dCalendario[Data] >= DATE(2026, 11, 1) && dCalendario[Data] <= DATE(2027, 4, 30)), "@d", EDATE(dCalendario[Data], -12)), dCalendario[Data]))
```

## Margem por Cliente, Produto & Canal

**Margem de Contribuição**: Margem bruta menos custo para servir.

```dax
Margem de Contribuição = [Margem Bruta] - [Custo para Servir]
```

**Valor Cascata**: Alimenta o gráfico de cascata da receita até a margem.

```dax
Valor Cascata =
SWITCH(SELECTEDVALUE(dCascata[Ordem Etapa]), 1, [Receita Líquida], 2, -[CMV], 3, -[Frete], 4, -[Comissão], 5, -[Custo de Atendimento],
    6, -[Custo do Prazo], 7, -[Devoluções])
```

**MC Acumulada %**: Curva de rentabilidade acumulada dos clientes.

```dax
MC Acumulada % =
VAR _d = MAX(dCliente[Decil])
VAR _tot = CALCULATE([Margem de Contribuição], REMOVEFILTERS(dCliente[Decil], dCliente[Faixa de Clientes]))
RETURN DIVIDE(CALCULATE([Margem de Contribuição], REMOVEFILTERS(dCliente[Faixa de Clientes]), dCliente[Decil] <= _d), _tot)
```

**Barra MC**: Barra divergente em SVG desenhada pela própria medida.

```dax
Barra MC =
VAR _m = [Margem de Contribuição %]
VAR _w = MIN(ABS(_m), 0.3) / 0.3 * 58
VAR _x = IF(_m >= 0, 60, 60 - _w)
VAR _c = IF(_m >= 0.05, "%231C52B8", IF(_m >= 0, "%23F59E0B", "%23DC2626"))
RETURN IF(NOT ISBLANK(_m) && HASONEVALUE(dCliente[Cliente]),
    "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='120' height='14'>" &
    "<rect x='0' y='4' width='120' height='6' rx='3' fill='%23EEF1F7'/>" &
    "<rect x='" & FORMAT(_x, "0.0", "en-US") & "' y='4' width='" & FORMAT(MAX(_w, 1.5), "0.0", "en-US") & "' height='6' fill='" & _c & "'/>" &
    "<rect x='59.5' y='1' width='1.5' height='12' fill='%230F2A6E'/></svg>")
```

## Risco de Churn

**Receita em Risco**: Receita de 12 meses × probabilidade de churn.

```dax
Receita em Risco = SUM(fRiscoCliente[receita_em_risco])
```

**Barra Probabilidade**: Barra de risco em SVG, com cor por faixa.

```dax
Barra Probabilidade =
VAR _p = [Probabilidade]
VAR _w = _p * 116
VAR _c = IF(_p >= 0.4, "%23DC2626", IF(_p >= 0.15, "%23F59E0B", "%2316A34A"))
RETURN IF(NOT ISBLANK(_p) && HASONEVALUE(fRiscoCliente[Cliente]),
    "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='120' height='14'>" &
    "<rect x='0' y='4' width='120' height='6' rx='3' fill='%23EEF1F7'/>" &
    "<rect x='0' y='4' width='" & FORMAT(MAX(_w, 2), "0.0", "en-US") & "' height='6' rx='3' fill='" & _c & "'/></svg>")
```

## Armazém & Produtividade

**Produtividade**: Linhas separadas por hora.

```dax
Produtividade = DIVIDE([Linhas Separadas], [Horas de Separação])
```

**Separadores Acima da Meta**: Conta os funcionários que batem a meta no contexto do filtro.

```dax
Separadores Acima da Meta = SUMX(VALUES(fSeparacao[id_funcionario]), IF([Produtividade] >= 65, 1, 0))
```

## Gestão de Pessoas & RH

**Headcount**: Quadro no fim do último mês do período.

```dax
Headcount = VAR _m = CALCULATE(MAX(fHeadcount[mes])) RETURN CALCULATE(COUNTROWS(fHeadcount), REMOVEFILTERS(dCalendario), fHeadcount[mes] = _m)
```

**Turnover Mensal**: Desligamentos ÷ headcount médio, por mês.

```dax
Turnover Mensal = DIVIDE(DIVIDE([Desligamentos], [Meses no Período]), [Headcount Médio])
```

**Tempo Médio de Casa (anos)**: Tempo de casa dos ativos na data de referência.

```dax
Tempo Médio de Casa (anos) =
VAR _m = CALCULATE(MAX(fHeadcount[mes]))
VAR _ref = EOMONTH(_m, 0)
RETURN AVERAGEX(CALCULATETABLE(VALUES(fHeadcount[id_colaborador]), REMOVEFILTERS(dCalendario), fHeadcount[mes] = _m),
    DATEDIFF(LOOKUPVALUE(dColaborador[Data de Admissão], dColaborador[id_colaborador], fHeadcount[id_colaborador]), _ref, DAY) / 365.25)
```
