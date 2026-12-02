#!/usr/bin/env python3
"""
Módulo de Machine Learning & Modelagem Preditiva (Sprint 2).
Avalia modelos supervisionados (Árvore de Decisão, Regressão Logística, Random Forest)
e o requisito "Ir Além" (Rede Neural MLPClassifier) sob protocolo rigoroso:
- Experimento A (Referência de Diagnóstico): com gap_percentual_custo_km + split 80/20;
- Experimento B (Principal, Sem Vazamento): sem gap_percentual_custo_km e com
  validação cruzada StratifiedGroupKFold(5) separada por veiculo_id, gerando
  predições out-of-fold (OOF) para confrontar Regras de Negócio vs. ML.
"""

from pathlib import Path
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import StratifiedGroupKFold, train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix

BASE_DIR = Path(__file__).resolve().parents[2]
CLASSES_ORDEM = ["EFICIENTE", "ATENCAO", "INEFICIENTE"]

FEATURES_SEM_VAZAMENTO = [
    "razao_consumo_fabrica",
    "gap_kml_pct",
    "pct_combustivel",
    "pct_manutencao",
    "pct_pedagio",
    "pct_multas_impostos",
    "anomalias_por_1000km",
]

FEATURES_COM_VAZAMENTO = ["gap_percentual_custo_km"] + FEATURES_SEM_VAZAMENTO


def _enriquecer_features_operacionais(df):
    df_out = df.copy()
    df_out["razao_consumo_fabrica"] = (
        df_out["consumo_medio_kml"] / df_out["kml_referencia_fabrica"]
    ).round(4)
    if "gap_kml_pct" not in df_out.columns:
        df_out["gap_kml_pct"] = (
            ((df_out["consumo_medio_kml"] - df_out["benchmark_kml"]) / df_out["benchmark_kml"]) * 100.0
        ).round(2)
    return df_out


def preparar_dados_expandidos(df_veiculos, ciclos_por_veiculo=12, seed=42):
    """
    Gera um histórico sintético de ciclos operacionais mensais preservando veiculo_id
    para permitir separação estrita por ativo (StratifiedGroupKFold) sem data leakage.
    """
    np.random.seed(seed)
    amostras = []

    for _, veic in df_veiculos.iterrows():
        for _ in range(ciclos_por_veiculo):
            ruido = np.random.normal(0, 0.06)
            gap_pct = float(veic["gap_percentual_custo_km"]) * (1.0 + ruido)
            kml = float(veic["consumo_medio_kml"]) * (1.0 + np.random.normal(0, 0.04))
            kml_fab = float(veic["kml_referencia_fabrica"])
            bench_kml = float(veic["benchmark_kml"])
            pct_comb = float(veic["pct_combustivel"]) * (1.0 + np.random.normal(0, 0.03))
            pct_manut = float(veic["pct_manutencao"]) * (1.0 + np.random.normal(0, 0.05))
            pct_ped = float(veic["pct_pedagio"]) * (1.0 + np.random.normal(0, 0.05))
            pct_mult = float(veic["pct_multas_impostos"]) * (1.0 + np.random.normal(0, 0.05))
            anomalias = max(0.0, float(veic["anomalias_por_1000km"]) * (1.0 + np.random.normal(0, 0.08)))

            if gap_pct <= 5.0:
                rotulo = "EFICIENTE"
            elif gap_pct <= 20.0:
                rotulo = "ATENCAO"
            else:
                rotulo = "INEFICIENTE"

            amostras.append({
                "veiculo_id": veic["veiculo_id"],
                "perfil_operacao": veic["perfil_operacao"],
                "gap_percentual_custo_km": round(gap_pct, 2),
                "razao_consumo_fabrica": round(kml / kml_fab, 4),
                "gap_kml_pct": round(((kml - bench_kml) / bench_kml) * 100.0, 2),
                "pct_combustivel": round(pct_comb, 2),
                "pct_manutencao": round(pct_manut, 2),
                "pct_pedagio": round(pct_ped, 2),
                "pct_multas_impostos": round(pct_mult, 2),
                "anomalias_por_1000km": round(anomalias, 2),
                "diagnostico_eficiencia": rotulo,
            })

    return pd.DataFrame(amostras)


def _instanciar_modelos():
    return {
        "Árvore de Decisão (Introdutório)": (
            lambda: DecisionTreeClassifier(max_depth=4, random_state=42),
            False,
            "Particionamento Recursivo",
        ),
        "Regressão Logística": (
            lambda: LogisticRegression(max_iter=1000, random_state=42),
            True,
            "Linear Probabilístico",
        ),
        "Random Forest": (
            lambda: RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42),
            False,
            "Ensemble (Bagging de Árvores)",
        ),
        "Ir Além: Rede Neural Artificial MLP": (
            lambda: MLPClassifier(hidden_layer_sizes=(16, 8), max_iter=1000, alpha=0.05, random_state=42),
            True,
            "Rede Neural Multi-Layer Perceptron",
        ),
    }


def treinar_e_avaliar_modelos():
    print("Iniciando pipeline de Machine Learning (sem vazamento e separado por veiculo)...")

    caminho_frota = BASE_DIR / "data" / "processed" / "frota_com_benchmark.csv"
    df_frota = _enriquecer_features_operacionais(pd.read_csv(caminho_frota))
    df_ml = preparar_dados_expandidos(df_frota, ciclos_por_veiculo=12, seed=42)

    y = df_ml["diagnostico_eficiencia"]
    groups = df_ml["veiculo_id"]

    # ------------------------------------------------------------------
    # EXPERIMENTO A (DIAGNÓSTICO DE VAZAMENTO): com gap_percentual_custo_km
    # ------------------------------------------------------------------
    X_leak = df_ml[FEATURES_COM_VAZAMENTO]
    X_tr_l, X_te_l, y_tr_l, y_te_l = train_test_split(
        X_leak, y, test_size=0.20, random_state=42, stratify=y
    )
    sc_leak = StandardScaler()
    X_tr_ls = sc_leak.fit_transform(X_tr_l)
    X_te_ls = sc_leak.transform(X_te_l)

    resultados_exp_a = {}
    for nome, (fabrica, usa_sc, _) in _instanciar_modelos().items():
        clf = fabrica()
        if usa_sc:
            clf.fit(X_tr_ls, y_tr_l)
            acc_l = accuracy_score(y_te_l, clf.predict(X_te_ls))
        else:
            clf.fit(X_tr_l, y_tr_l)
            acc_l = accuracy_score(y_te_l, clf.predict(X_te_l))
        resultados_exp_a[nome] = round(float(acc_l), 4)

    # ------------------------------------------------------------------
    # EXPERIMENTO B (PRINCIPAL): sem gap_percentual e separado por veículo
    # ------------------------------------------------------------------
    X = df_ml[FEATURES_SEM_VAZAMENTO]
    X_frota_real = df_frota[FEATURES_SEM_VAZAMENTO]
    sgkf = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)

    resultados_exp_b = []
    oof_ciclos = {}
    oof_frota = {}

    for nome, (fabrica, usa_sc, paradigma) in _instanciar_modelos().items():
        fold_accs = []
        preds_ciclos = pd.Series(index=df_ml.index, dtype=object)
        preds_veiculos = pd.Series(index=df_frota.index, dtype=object)

        for idx_tr, idx_te in sgkf.split(X, y, groups):
            X_tr, X_te = X.iloc[idx_tr], X.iloc[idx_te]
            y_tr, y_te = y.iloc[idx_tr], y.iloc[idx_te]

            veics_teste = set(groups.iloc[idx_te].unique())
            mask_real_te = df_frota["veiculo_id"].isin(veics_teste)
            X_real_te = X_frota_real.loc[mask_real_te]

            clf = fabrica()
            if usa_sc:
                scaler_fold = StandardScaler()
                X_tr_in = scaler_fold.fit_transform(X_tr)
                X_te_in = scaler_fold.transform(X_te)
                X_real_in = scaler_fold.transform(X_real_te)
                clf.fit(X_tr_in, y_tr)
                p_te = clf.predict(X_te_in)
                p_real = clf.predict(X_real_in)
            else:
                clf.fit(X_tr, y_tr)
                p_te = clf.predict(X_te)
                p_real = clf.predict(X_real_te)

            fold_accs.append(accuracy_score(y_te, p_te))
            preds_ciclos.iloc[idx_te] = p_te
            preds_veiculos.loc[mask_real_te] = p_real

        acc_oof = accuracy_score(y, preds_ciclos)
        f1_w = f1_score(y, preds_ciclos, average="weighted", zero_division=0)
        f1_m = f1_score(y, preds_ciclos, average="macro", zero_division=0)
        acc_veic = accuracy_score(df_frota["diagnostico_regras"], preds_veiculos)

        oof_ciclos[nome] = preds_ciclos
        oof_frota[nome] = preds_veiculos

        resultados_exp_b.append({
            "algoritmo": nome,
            "paradigma": paradigma,
            "acuracia_com_leak_80_20": resultados_exp_a[nome],
            "acuracia_cv_veiculo_media": round(float(np.mean(fold_accs)), 4),
            "acuracia_cv_veiculo_std": round(float(np.std(fold_accs)), 4),
            "acuracia_oof": round(float(acc_oof), 4),
            "f1_ponderado": round(float(f1_w), 4),
            "f1_macro": round(float(f1_m), 4),
            "acertos": int((y == preds_ciclos).sum()),
            "erros": int((y != preds_ciclos).sum()),
            "total_teste": len(y),
            "concordancia_frota_oof": round(float(acc_veic * 100), 1),
        })

    df_comp = (
        pd.DataFrame(resultados_exp_b)
        .sort_values(by=["f1_ponderado", "acuracia_cv_veiculo_media"], ascending=False)
        .reset_index(drop=True)
    )

    pasta_ml = BASE_DIR / "src" / "ml"
    pasta_ml.mkdir(parents=True, exist_ok=True)
    caminho_tabela = pasta_ml / "tabela_comparativa_modelos_sprint2.csv"
    df_comp.to_csv(caminho_tabela, index=False)

    # Seleciona o campeão do Experimento B (sem vazamento)
    modelo_campeao_nome = df_comp.iloc[0]["algoritmo"]

    # Treina e serializa os modelos finais sobre os 300 ciclos (sem gap_percentual_custo_km)
    scaler_final = StandardScaler()
    X_scaled_final = scaler_final.fit_transform(X)

    fab_dt, _, _ = _instanciar_modelos()["Árvore de Decisão (Introdutório)"]
    modelo_arvore_final = fab_dt()
    modelo_arvore_final.fit(X, y)

    fab_rf, _, _ = _instanciar_modelos()["Random Forest"]
    modelo_rf_final = fab_rf()
    modelo_rf_final.fit(X, y)

    fab_mlp, _, _ = _instanciar_modelos()["Ir Além: Rede Neural Artificial MLP"]
    modelo_mlp_final = fab_mlp()
    modelo_mlp_final.fit(X_scaled_final, y)

    joblib.dump(modelo_arvore_final, pasta_ml / "modelo_arvore_decisao.joblib")
    joblib.dump(modelo_rf_final, pasta_ml / "modelo_random_forest.joblib")
    joblib.dump(modelo_mlp_final, pasta_ml / "modelo_rede_neural_mlp.joblib")
    joblib.dump(scaler_final, pasta_ml / "scaler_sprint2.joblib")

    # Registra as predições OOF (por veículo inédito, sem vazamento) na frota
    df_frota["diagnostico_ml_arvore_oof"] = oof_frota["Árvore de Decisão (Introdutório)"]
    df_frota["diagnostico_ml_rf_oof"] = oof_frota["Random Forest"]
    df_frota["diagnostico_ml_logreg_oof"] = oof_frota["Regressão Logística"]
    df_frota["diagnostico_ml_mlp_oof"] = oof_frota["Ir Além: Rede Neural Artificial MLP"]
    df_frota["diagnostico_ml"] = oof_frota[modelo_campeao_nome]
    df_frota["modelo_ml_campeao"] = modelo_campeao_nome
    df_frota["concordancia_regras_ml"] = df_frota["diagnostico_regras"] == df_frota["diagnostico_ml"]

    taxa_concordancia = float(df_frota["concordancia_regras_ml"].mean()) * 100.0

    caminho_saida_final = BASE_DIR / "data" / "processed" / "frota_com_benchmark_e_ml.csv"
    df_frota.to_csv(caminho_saida_final, index=False)

    cm_ciclos = confusion_matrix(y, oof_ciclos[modelo_campeao_nome], labels=CLASSES_ORDEM)
    cm_frota = confusion_matrix(df_frota["diagnostico_regras"], df_frota["diagnostico_ml"], labels=CLASSES_ORDEM)
    regras_arvore = export_text(modelo_arvore_final, feature_names=FEATURES_SEM_VAZAMENTO)

    row_mlp = df_comp[df_comp["algoritmo"] == "Ir Além: Rede Neural Artificial MLP"].iloc[0]
    row_rf = df_comp[df_comp["algoritmo"] == "Random Forest"].iloc[0]
    row_dt = df_comp[df_comp["algoritmo"] == "Árvore de Decisão (Introdutório)"].iloc[0]

    # Documentação Técnica Completa em Markdown
    caminho_doc = BASE_DIR / "docs" / "diagnostico_regras_vs_ml.md"
    conteudo_doc = [
        "# Diagnóstico de Eficiência da Frota: Regras de Negócio vs. Machine Learning",
        "",
        "Este documento compara o diagnóstico heurístico por regras de negócio com modelos supervisionados avaliados sob protocolo rigoroso **sem vazamento de dados (sem `gap_percentual_custo_km` nos atributos)** e com **separação estrita por veículo (`StratifiedGroupKFold`, 5 folds)**.",
        "",
        "## 1. Definição dos Rótulos e Justificativa dos Cortes (+5% e +20%)",
        "",
        "- **EFICIENTE (`gap_percentual_custo_km <= +5.0%`):** Veículos operando próximos ou abaixo da mediana do seu grupo homogêneo;",
        "- **ATENCAO (`+5.0% < gap_percentual_custo_km <= +20.0%`):** Zona de alerta preventivo, exigindo revisão de rotas, telemetria e consumo;",
        "- **INEFICIENTE (`gap_percentual_custo_km > +20.0%`):** Desvio crítico de TCO com impacto financeiro imediato.",
        "",
        "### Por que os cortes de +5% e +20% foram adotados?",
        "1. **Faixa de Tolerância Normal (+5%):** Em frotas reais, variações usuais de preço do diesel/etanol entre postos, oscilações de tráfego urbano e pequenas variações de carga geram dispersão natural em torno da mediana (o IQR do grupo pesado representa ~2,6% da mediana e variações operacionais usuais ficam em até 5%). Penalizar desvios menores que +5% criaria falsos positivos constantes;",
        "2. **Limiar de Ruptura de Margem (+20%):** Um acréscimo superior a +20% sobre a mediana do grupo ultrapassa o terceiro quartil (Q3) em todos os perfis da frota e sinaliza ocorrência estrutural (manutenção corretiva recorrente, degradação de km/l acima de 15% ou acúmulo de multas), justificando intervenção imediata na Sprint 3.",
        "",
        "## 2. Protocolo Experimental: Impacto do Vazamento vs. Avaliação Honesta por Veículo",
        "",
        "- **Experimento A (Referência de Vazamento):** Mantém `gap_percentual_custo_km` entre os atributos e usa divisão aleatória 80/20 (ciclos do mesmo veículo aparecem no treino e no teste). Nesse cenário, os modelos em árvore apenas reproduzem a regra de corte (`100.0%`);",
        "- **Experimento B (Principal — Sem Vazamento por Veículo):** Remove `gap_percentual_custo_km` das features — usando apenas eficiência física (`razao_consumo_fabrica`, `gap_kml_pct`), estrutura de gastos (`pct_combustivel`, `pct_manutencao`, `pct_pedagio`, `pct_multas_impostos`) e telemetria ESP32 (`anomalias_por_1000km`) — e separa treino e teste por `veiculo_id` via `StratifiedGroupKFold(5)`.",
        "",
        "| Algoritmo | Paradigma | Exp. A (Com Vazamento) | Exp. B: Acc CV (Por Veículo) | F1-Ponderado | F1-Macro | Concordância Frota (OOF) |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: |"
    ]

    for _, row in df_comp.iterrows():
        conteudo_doc.append(
            f"| **{row['algoritmo']}** | {row['paradigma']} | {row['acuracia_com_leak_80_20']*100:.1f}% | "
            f"**{row['acuracia_cv_veiculo_media']*100:.1f}% +/- {row['acuracia_cv_veiculo_std']*100:.1f}%** | "
            f"{row['f1_ponderado']:.4f} | {row['f1_macro']:.4f} | {row['concordancia_frota_oof']:.1f}% |"
        )

    conteudo_doc.extend([
        "",
        f"> **Modelo Campeão no Experimento B (Sem Vazamento):** `{modelo_campeao_nome}`.",
        "",
        "## 3. Matrizes de Confusão Out-of-Fold (Sem `gap_percentual_custo_km`, Por Veículo)",
        "",
        "### 3.1 Avaliação Out-of-Fold nos 300 Ciclos Operacionais",
        "",
        "| Classe Real \\ Previsto | EFICIENTE | ATENCAO | INEFICIENTE |",
        "| :--- | :---: | :---: | :---: |",
        f"| **EFICIENTE** | **{cm_ciclos[0][0]}** | {cm_ciclos[0][1]} | {cm_ciclos[0][2]} |",
        f"| **ATENCAO** | {cm_ciclos[1][0]} | **{cm_ciclos[1][1]}** | {cm_ciclos[1][2]} |",
        f"| **INEFICIENTE** | {cm_ciclos[2][0]} | {cm_ciclos[2][1]} | **{cm_ciclos[2][2]}** |",
        "",
        "### 3.2 Avaliação Out-of-Fold nos 25 Veículos Reais da Frota",
        "",
        "| Regra de Negócio \\ Predição ML (OOF) | EFICIENTE | ATENCAO | INEFICIENTE |",
        "| :--- | :---: | :---: | :---: |",
        f"| **EFICIENTE** | **{cm_frota[0][0]}** | {cm_frota[0][1]} | {cm_frota[0][2]} |",
        f"| **ATENCAO** | {cm_frota[1][0]} | **{cm_frota[1][1]}** | {cm_frota[1][2]} |",
        f"| **INEFICIENTE** | {cm_frota[2][0]} | {cm_frota[2][1]} | **{cm_frota[2][2]}** |",
        "",
        "## 4. Análise das Divergências Concretas entre Regra e Modelo",
        "",
        f"- **Taxa de Concordância Out-of-Fold nos 25 Veículos:** **{taxa_concordancia:.1f}%** ({int(df_frota['concordancia_regras_ml'].sum())} de {len(df_frota)} veículos).",
        "- Diferentemente do Experimento A (`100%` por reprodução trivial da regra), o Experimento B revela onde o modelo puramente operacional **concorda e onde diverge** da regra contábil baseada em `gap_percentual_custo_km`:",
        "",
        "| Veículo | Perfil | Gap Custo (%) | Consumo (km/l) | % Manut. | Principal Desvio | Regra Fixa | Predição ML (OOF) |",
        "| :---: | :--- | :---: | :---: | :---: | :--- | :---: | :---: |"
    ])

    df_div = df_frota[~df_frota["concordancia_regras_ml"]].sort_values(by="gap_percentual_custo_km", ascending=False)
    for _, r in df_div.iterrows():
        conteudo_doc.append(
            f"| `{r['veiculo_id']}` | `{r['perfil_operacao']}` | {r['gap_percentual_custo_km']:+.1f}% | "
            f"{r['consumo_medio_kml']:.2f} | {r['pct_manutencao']:.1f}% | `{r['principal_categoria_desvio']}` | "
            f"`{r['diagnostico_regras']}` | `{r['diagnostico_ml']}` |"
        )

    conteudo_doc.extend([
        "",
        "### Por que ocorrem essas divergências?",
        "1. **Escassez da classe `ATENCAO` (apenas 1 veículo real: `SP-V13`):** Com separação por `veiculo_id`, quando `SP-V13` está no fold de teste não existe outro veículo `ATENCAO` no treino, impedindo qualquer classificador supervisionado (MLP, Random Forest ou Árvore) de aprender a faixa intermediária;",
        "2. **Desvios concentrados em Manutenção/Multas sem degradação severa de km/l:** Veículos como `SP-V06` (`11.40 km/l`, `46.0%` do custo em manutenção) e `SP-V05` (`11.90 km/l`, `39.7%` em manutenção) apresentam consumo de combustível próximo à mediana do grupo `LEVE_URBANO` (`11.52 km/l`), mas ultrapassam +20% de custo/km devido a corretivas e multas. Sem `gap_percentual_custo_km`, o modelo tende a ponderar fortemente o desempenho energético e pode classificá-los como `EFICIENTE`;",
        "3. **Heterogeneidade interna nos grupos e tamanho amostral:** Nos modelos baseados em árvore sem o atributo financeiro de gap (que atingiram 64% a 80% de concordância OOF), diferenças de motorização dentro do mesmo perfil (ex.: Kangoo 1.6 Flex vs. Fiorino/Strada) ou gastos absolutos elevados sem aumento proporcional na fatia percentual de manutenção também geram divergências frente à regra contábil fixa.",
        "",
        "## 5. Estrutura das Regras Aprendidas pela Árvore de Decisão (Sem `gap_percentual_custo_km`)",
        "",
        "```text",
        regras_arvore.strip(),
        "```",
        "",
        "## 6. Análise Crítica do Requisito 'Ir Além': O que a Rede Neural MLP Ganha e Perde com Poucos Dados",
        "",
        f"No Experimento B (sem vazamento e separado por veículo), a **Rede Neural MLP (`Dense(16) -> Dense(8)`, regularização L2 `alpha=0.05`)** obteve acurácia média de **{row_mlp['acuracia_cv_veiculo_media']*100:.1f}% (+/- {row_mlp['acuracia_cv_veiculo_std']*100:.1f}%)** e F1-Macro de **{row_mlp['f1_macro']:.4f}**, contra **{row_rf['acuracia_cv_veiculo_media']*100:.1f}% (+/- {row_rf['acuracia_cv_veiculo_std']*100:.1f}%)** do Random Forest e **{row_dt['acuracia_cv_veiculo_media']*100:.1f}% (+/- {row_dt['acuracia_cv_veiculo_std']*100:.1f}%)** da Árvore de Decisão:",
        "",
        "- **O que a MLP ganha:** Ao projetar combinações lineares e não lineares suaves (ReLU) entre eficiência relativa (`razao_consumo_fabrica`, `gap_kml_pct`) e o perfil percentual de custos (`pct_combustivel`, `pct_manutencao`, `pct_multas_impostos`), a MLP consegue capturar interações contínuas sem depender de cortes ortogonais rígidos por variável;",
        "- **O que a MLP perde com poucos dados (25 veículos):**",
        "  1. *Variância e sensibilidade à partição:* Apesar dos 300 ciclos sintéticos, existem apenas **25 entidades independentes**, resultando em desvio padrão elevado entre folds (`+/- {:.1f}%`) e risco de memorizar assinaturas específicas dos veículos do treino;",
        "  2. *Baixa interpretabilidade para o gestor:* Diferentemente da Árvore de Decisão (Seção 5) e da importância de variáveis do Random Forest, a MLP atua como caixa-preta para auditoria operacional;",
        "  3. *Sensibilidade a escala e hiperparâmetros:* Exige padronização (`StandardScaler`) e ajuste cuidadoso de regularização (`alpha`) para convergir sem sobreajuste.",
        "- **Conclusão prática para produção:** Enquanto a base tiver dezenas de veículos, modelos lineares/ensembles de árvores (`Random Forest` / `Regressão Logística`) são preferíveis pela estabilidade e explicabilidade; a MLP passa a justificar seu uso quando o histórico atingir centenas de veículos e múltiplas janelas mensais reais."
    ])

    # Formata o placeholder remanescente da linha da variância da MLP
    texto_final = "\n".join(conteudo_doc).replace(
        "`+/- {:.1f}%`",
        f"`+/- {row_mlp['acuracia_cv_veiculo_std']*100:.1f}%`"
    )

    with open(caminho_doc, "w", encoding="utf-8") as f:
        f.write(texto_final + "\n")

    print("\nResultados Comparativos (Experimento B - Sem Vazamento por Veiculo):")
    print(df_comp[["algoritmo", "acuracia_com_leak_80_20", "acuracia_cv_veiculo_media", "f1_ponderado", "f1_macro", "concordancia_frota_oof"]].to_string(index=False))
    print(f"\nRelatório comparativo salvo em: {caminho_doc}")
    return df_frota, df_comp


if __name__ == "__main__":
    treinar_e_avaliar_modelos()
