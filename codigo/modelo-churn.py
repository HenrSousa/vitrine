# -*- coding: utf-8 -*-
"""Trecho do modelo de risco de churn (regressão logística em numpy).

Churn = cliente ativo que fica 90 dias sem comprar. As variáveis são calculadas a partir do
histórico de compras e contatos comerciais; o modelo é validado em 30% dos clientes separados
(AUC e precisão nos 20% de maior risco). Projeto completo em repositório privado.
"""
import numpy as np
import pandas as pd

X_COLS = ["recencia_dias", "pedidos_90", "pedidos_180", "pedidos_365", "tendencia", "categorias_90", "ticket", "desconto_pct", "devolucao_pct",
          "contatos_sem_pedido_90", "tempo_cliente_dias"]


def features(R):
    h = fat[fat.d <= R]
    g = h.groupby("id_cliente")
    f = pd.DataFrame({"ultima": g.d.max(), "primeira": g.d.min()})
    f["recencia_dias"] = (R - f.ultima).dt.days
    f["tempo_cliente_dias"] = (R - f.primeira).dt.days
    for jan in (90, 365):
        w = h[h.d > R - pd.Timedelta(days=jan)].groupby("id_cliente")
        f[f"pedidos_{jan}"] = w.id_pedido.nunique()
        f[f"valor_{jan}"] = w.valor_liquido.sum()
    w = h[h.d > R - pd.Timedelta(days=180)].groupby("id_cliente")
    f["pedidos_180"] = w.id_pedido.nunique()
    f["categorias_90"] = h[h.d > R - pd.Timedelta(days=90)].groupby("id_cliente").categoria.nunique()
    prev = h[(h.d > R - pd.Timedelta(days=180)) & (h.d <= R - pd.Timedelta(days=90))].groupby("id_cliente").valor_liquido.sum()
    f["tendencia"] = (f["valor_90"].fillna(0) + 1) / (prev.reindex(f.index).fillna(0) + 1)
    w = h[h.d > R - pd.Timedelta(days=365)].groupby("id_cliente")
    f["desconto_pct"] = w.valor_desconto.sum() / w.valor_bruto.sum()
    f["margem_365"] = w.valor_liquido.sum() - w.custo_total.sum()
    dv = dev[(dev.d <= R) & (dev.d > R - pd.Timedelta(days=365))].groupby("id_cliente").valor_liquido.sum()
    f["devolucao_pct"] = (dv.reindex(f.index).fillna(0) / f["valor_365"].replace(0, np.nan)).fillna(0)
    c = ct[(ct.d <= R) & (ct.d > R - pd.Timedelta(days=90))].groupby("id_cliente")
    f["contatos_90"] = c.size()
    f["contatos_sem_pedido_90"] = ct[(ct.d <= R) & (ct.d > R - pd.Timedelta(days=90)) & (ct.resultado != "Pedido gerado")].groupby("id_cliente").size()
    f = f.fillna(0)
    f = f[f.recencia_dias <= 180]  # base ativa
    f["ticket"] = f["valor_365"] / f["pedidos_365"].replace(0, np.nan)
    return f.fillna(0)


def fit(Z, y, lam=0.05, it=4000, lr=0.2):
    w = np.zeros(Z.shape[1]); b = np.log(y.mean() / (1 - y.mean()))
    for _ in range(it):
        p = 1 / (1 + np.exp(-(Z @ w + b)))
        w -= lr * (Z.T @ (p - y) / len(y) + lam * w / len(y))
        b -= lr * np.mean(p - y)
    return w, b


def auc(y, p):
    o = np.argsort(p); rk = np.empty(len(p)); rk[o] = np.arange(1, len(p) + 1)
    n1 = y.sum(); n0 = len(y) - n1
    return (rk[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
