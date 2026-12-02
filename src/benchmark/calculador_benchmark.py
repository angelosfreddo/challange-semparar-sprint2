#!/usr/bin/env python3
"""
Módulo de Computação Estatística, Benchmark de Custos e Análise de Gaps.
Calcula métricas paramétricas e não paramétricas (média, mediana, quartis Q1/Q3, IQR)
por grupo homogêneo de frota e por categoria de custo (Combustível, Manutenção,
Pedágio e Multas/Impostos), quantifica os gaps em R$/km, R$ e % e gera o
relatório alinhado dinamicamente com os valores calculados.
"""

from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parents[2]

CATEGORIAS_CUSTO = [
    ("COMBUSTIVEL", "combustivel", "Combustível"),
    ("MANUTENCAO", "manutencao", "Manutenção"),
    ("PEDAGIO", "pedagio", "Pedágio Sem Parar"),
    ("MULTAS_IMPOSTOS", "multas_impostos", "Multas e Impostos"),
]


def _fmt_moeda_sinal(valor):
    sinal = "+" if valor > 0 else ("-" if valor < 0 else "")
    return f"{sinal}R$ {abs(valor):.3f}"


def _fmt_reais_sinal(valor):
    sinal = "+" if valor > 0 else ("-" if valor < 0 else "")
    return f"{sinal}R$ {abs(valor):,.2f}"


def _fmt_pct_sinal(valor):
    sinal = "+" if valor > 0 else ("-" if valor < 0 else "")
    return f"{sinal}{abs(valor):.1f}%"


def calcular_benchmark_e_gaps():
    print("Iniciando calculo de benchmark estatistico por grupo e categoria de custo...")

    caminho_base = BASE_DIR / "data" / "processed" / "frota_consolidada_mes.csv"
    df = pd.read_csv(caminho_base)

    # 1. Custo por km detalhado por categoria para cada veículo
    for col_val, slug, _ in CATEGORIAS_CUSTO:
        df[f"custo_km_{slug}"] = (df[col_val] / df["km_total_rodado"]).round(4)

    # 2. Estatísticas Descritivas de Benchmark por Grupo Homogêneo e por Categoria
    ordem_grupos = ["LEVE_URBANO", "MEDIO_DISTRIBUICAO", "PESADO_RODOVIARIO"]
    grupos = [g for g in ordem_grupos if g in df["perfil_operacao"].unique()]
    for g in df["perfil_operacao"].unique():
        if g not in grupos:
            grupos.append(g)

    metricas_benchmark = {}
    linhas_resumo_grupo = []
    linhas_benchmark_categorias = []

    for grp in grupos:
        subset = df[df["perfil_operacao"] == grp]
        custo_km = subset["custo_por_km"]
        kml = subset["consumo_medio_kml"]

        bench_grp = {
            "perfil_operacao": grp,
            "qtd_veiculos": len(subset),
            "custo_km_media": round(float(custo_km.mean()), 3),
            "custo_km_mediana": round(float(custo_km.median()), 3),
            "custo_km_std": round(float(custo_km.std()), 3),
            "custo_km_q1": round(float(custo_km.quantile(0.25)), 3),
            "custo_km_q3": round(float(custo_km.quantile(0.75)), 3),
            "custo_km_iqr": round(float(custo_km.quantile(0.75) - custo_km.quantile(0.25)), 3),
            "kml_media": round(float(kml.mean()), 2),
            "kml_mediana": round(float(kml.median()), 2),
            "pct_comb_media": round(float(subset["pct_combustivel"].mean()), 1),
            "pct_manut_media": round(float(subset["pct_manutencao"].mean()), 1),
            "pct_pedagio_media": round(float(subset["pct_pedagio"].mean()), 1),
            "pct_multas_media": round(float(subset["pct_multas_impostos"].mean()), 1),
        }

        for col_val, slug, nome_cat in CATEGORIAS_CUSTO:
            serie_cat = subset[f"custo_km_{slug}"]
            mediana_cat = float(serie_cat.median())
            excesso_grupo_cat = float(((serie_cat - mediana_cat).clip(lower=0.0) * subset["km_total_rodado"]).sum())
            gasto_total_cat = float(subset[col_val].sum())
            qtd_acima = int((serie_cat > mediana_cat).sum())

            bench_grp[f"bench_km_{slug}"] = round(mediana_cat, 4)
            linhas_benchmark_categorias.append({
                "perfil_operacao": grp,
                "categoria_custo": col_val,
                "categoria_rotulo": nome_cat,
                "qtd_veiculos": len(subset),
                "mediana_custo_km": round(mediana_cat, 4),
                "media_custo_km": round(float(serie_cat.mean()), 4),
                "q1_custo_km": round(float(serie_cat.quantile(0.25)), 4),
                "q3_custo_km": round(float(serie_cat.quantile(0.75)), 4),
                "gasto_total_reais": round(gasto_total_cat, 2),
                "excesso_acumulado_reais": round(excesso_grupo_cat, 2),
                "veiculos_acima_mediana": qtd_acima,
            })

        metricas_benchmark[grp] = bench_grp
        linhas_resumo_grupo.append(bench_grp)

    df_benchmarks = pd.DataFrame(linhas_resumo_grupo)
    caminho_benchmarks = BASE_DIR / "data" / "processed" / "tabela_benchmarks_grupos.csv"
    df_benchmarks.to_csv(caminho_benchmarks, index=False)

    df_bench_categorias = pd.DataFrame(linhas_benchmark_categorias)
    caminho_bench_cat = BASE_DIR / "data" / "processed" / "tabela_benchmarks_categorias.csv"
    df_bench_categorias.to_csv(caminho_bench_cat, index=False)

    # 3. Atribuição dos Benchmarks e Cálculo dos Gaps (Total e por Categoria)
    df["benchmark_custo_km"] = df["perfil_operacao"].map(lambda g: metricas_benchmark[g]["custo_km_mediana"])
    df["benchmark_kml"] = df["perfil_operacao"].map(lambda g: metricas_benchmark[g]["kml_mediana"])

    df["gap_absoluto_custo_km"] = (df["custo_por_km"] - df["benchmark_custo_km"]).round(3)
    df["gap_percentual_custo_km"] = (((df["custo_por_km"] - df["benchmark_custo_km"]) / df["benchmark_custo_km"]) * 100).round(2)
    df["gap_kml_pct"] = (((df["consumo_medio_kml"] - df["benchmark_kml"]) / df["benchmark_kml"]) * 100).round(2)
    df["excesso_total_reais"] = (df["gap_absoluto_custo_km"] * df["km_total_rodado"]).clip(lower=0.0).round(2)

    for col_val, slug, _ in CATEGORIAS_CUSTO:
        df[f"bench_km_{slug}"] = df["perfil_operacao"].map(lambda g, s=slug: metricas_benchmark[g][f"bench_km_{s}"])
        df[f"gap_{slug}_km"] = (df[f"custo_km_{slug}"] - df[f"bench_km_{slug}"]).round(4)
        df[f"gap_{slug}_reais"] = (df[f"gap_{slug}_km"] * df["km_total_rodado"]).round(2)

    def identificar_principal_categoria(row):
        if row["gap_percentual_custo_km"] <= 0:
            return "DENTRO_BENCHMARK"
        gaps_cat = {
            col_val: float(row[f"gap_{slug}_reais"])
            for col_val, slug, _ in CATEGORIAS_CUSTO
        }
        maior_cat = max(gaps_cat, key=gaps_cat.get)
        return maior_cat if gaps_cat[maior_cat] > 0 else "DENTRO_BENCHMARK"

    df["principal_categoria_desvio"] = df.apply(identificar_principal_categoria, axis=1)

    # 4. Diagnóstico Preliminar por Regras de Negócio (Heurística Operacional)
    def classificar_por_regras(row):
        gap = row["gap_percentual_custo_km"]
        if gap <= 5.0:
            return "EFICIENTE"
        elif gap <= 20.0:
            return "ATENCAO"
        return "INEFICIENTE"

    df["diagnostico_regras"] = df.apply(classificar_por_regras, axis=1)

    caminho_saida = BASE_DIR / "data" / "processed" / "frota_com_benchmark.csv"
    df.to_csv(caminho_saida, index=False)
    print(f"Base com benchmark por grupo e categoria salva em: {caminho_saida}")

    # 5. Ranking Consolidado de Perdas por Categoria de Custo na Frota
    ranking_categorias = []
    for col_val, slug, nome_cat in CATEGORIAS_CUSTO:
        gasto_total = float(df[col_val].sum())
        excesso_pos = float(df[f"gap_{slug}_reais"].clip(lower=0.0).sum())
        qtd_acima = int((df[f"gap_{slug}_reais"] > 0).sum())
        ranking_categorias.append({
            "categoria_custo": col_val,
            "categoria_rotulo": nome_cat,
            "gasto_total_reais": round(gasto_total, 2),
            "excesso_acumulado_reais": round(excesso_pos, 2),
            "veiculos_acima_mediana": qtd_acima,
        })

    df_rank_cat = pd.DataFrame(ranking_categorias).sort_values(by="excesso_acumulado_reais", ascending=False).reset_index(drop=True)
    total_excesso_categorias = float(df_rank_cat["excesso_acumulado_reais"].sum())
    df_rank_cat["pct_excesso_frota"] = ((df_rank_cat["excesso_acumulado_reais"] / total_excesso_categorias) * 100).round(1) if total_excesso_categorias > 0 else 0.0

    # 6. Ranking dos Maiores Gaps por Veículo
    df_ranking = df.sort_values(by="gap_percentual_custo_km", ascending=False).reset_index(drop=True)

    # 7. Documentação Estatística Completa e 100% Alinhada em Markdown
    caminho_doc = BASE_DIR / "docs" / "benchmark_e_gaps.md"
    conteudo_doc = [
        "# Benchmark Estatístico de Custos e Análise de Gaps de Eficiência",
        "",
        "Este documento consolida a metodologia estatística de comparação justa entre veículos da frota Sem Parar Empresas, separando os ativos por perfis homogêneos de operação, detalhando benchmarks por categoria de despesa e mensurando os desvios financeiros reais.",
        "",
        "## 1. Princípio da Comparação Justa",
        "",
        "Comparar diretamente um caminhão rodoviário pesado a uma van urbana geraria conclusões espúrias. Por isso, a frota foi particionada em 3 grupos com dinâmicas físico-operacionais distintas:",
        "- **LEVE_URBANO:** Furgões e veículos utilitários leves com rotas urbanas e ciclos frequentes de para-e-anda;",
        "- **MEDIO_DISTRIBUICAO:** Caminhões 3/4 e VUCs atuando em distribuição regional intermunicipal e rotas de entrega mista;",
        "- **PESADO_RODOVIARIO:** Cavalos mecânicos e composições pesadas em trajetos estritamente rodoviários de longa distância.",
        "",
        "## 2. Parâmetros Estatísticos de Benchmark por Grupo",
        "",
        "Adotou-se a **Mediana** como indicador central de referência devido à sua robustez frente a eventuais manutenções corretivas atípicas.",
        "",
        "| Perfil de Frota | Qtd | Média (R$/km) | Mediana (R$/km) | Desvio Padrão | Q1 (25%) | Q3 (75%) | IQR | Consumo Ref (km/l) | % Combustível | % Manutenção |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |"
    ]

    for b in linhas_resumo_grupo:
        conteudo_doc.append(
            f"| **{b['perfil_operacao']}** | {b['qtd_veiculos']} | R$ {b['custo_km_media']:.3f} | "
            f"**R$ {b['custo_km_mediana']:.3f}** | R$ {b['custo_km_std']:.3f} | R$ {b['custo_km_q1']:.3f} | "
            f"R$ {b['custo_km_q3']:.3f} | R$ {b['custo_km_iqr']:.3f} | {b['kml_mediana']:.2f} km/l | "
            f"{b['pct_comb_media']:.1f}% | {b['pct_manut_media']:.1f}% |"
        )

    conteudo_doc.extend([
        "",
        "## 3. Benchmark e Ranking de Perdas por Categoria de Custo",
        "",
        "Para mostrar ao gestor **onde** o dinheiro está sendo perdido antes da análise individual, calculou-se o custo por quilômetro e o excesso acumulado acima da mediana de referência para cada categoria de despesa:",
        "",
        "### 3.1 Ranking Consolidado de Perdas por Categoria na Frota",
        "",
        "| Posição | Categoria de Custo | Gasto Total na Frota | Excesso Acumulado (> Mediana) | Participação na Perda | Veículos Acima da Mediana |",
        "| :---: | :--- | :---: | :---: | :---: | :---: |"
    ])

    for pos, (_, r_cat) in enumerate(df_rank_cat.iterrows(), 1):
        conteudo_doc.append(
            f"| {pos} | **{r_cat['categoria_rotulo']}** (`{r_cat['categoria_custo']}`) | "
            f"R$ {r_cat['gasto_total_reais']:,.2f} | **R$ {r_cat['excesso_acumulado_reais']:,.2f}** | "
            f"{r_cat['pct_excesso_frota']:.1f}% | {r_cat['veiculos_acima_mediana']} / {len(df)} |"
        )

    conteudo_doc.extend([
        "",
        "### 3.2 Mediana de Referência (R$/km) por Perfil e Categoria",
        "",
        "| Perfil de Frota | Categoria | Mediana (R$/km) | Média (R$/km) | Q1 - Q3 (R$/km) | Gasto do Grupo | Excesso no Grupo |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: |"
    ])

    for _, row_bc in df_bench_categorias.iterrows():
        conteudo_doc.append(
            f"| `{row_bc['perfil_operacao']}` | {row_bc['categoria_rotulo']} | "
            f"**R$ {row_bc['mediana_custo_km']:.4f}** | R$ {row_bc['media_custo_km']:.4f} | "
            f"R$ {row_bc['q1_custo_km']:.4f} - R$ {row_bc['q3_custo_km']:.4f} | "
            f"R$ {row_bc['gasto_total_reais']:,.2f} | R$ {row_bc['excesso_acumulado_reais']:,.2f} |"
        )

    conteudo_doc.extend([
        "",
        "## 4. Ranking das Maiores Ineficiências por Veículo",
        "",
        "| Posição | Veículo | Modelo | Perfil Operacional | Custo Real (R$/km) | Benchmark (R$/km) | Gap (R$/km) | Gap (%) | Excesso Total (R$) | Principal Categoria | Diagnóstico Regras |",
        "| :---: | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :---: |"
    ])

    for pos, (_, row) in enumerate(df_ranking.iterrows(), 1):
        status_md = f"**{row['diagnostico_regras']}**" if row["diagnostico_regras"] != "EFICIENTE" else "EFICIENTE"
        excesso_txt = f"R$ {row['excesso_total_reais']:,.2f}" if row["excesso_total_reais"] > 0 else "R$ 0.00"
        conteudo_doc.append(
            f"| {pos} | `{row['veiculo_id']}` | {row['modelo']} | `{row['perfil_operacao']}` | "
            f"R$ {row['custo_por_km']:.3f} | R$ {row['benchmark_custo_km']:.3f} | "
            f"{_fmt_moeda_sinal(row['gap_absoluto_custo_km'])} | **{_fmt_pct_sinal(row['gap_percentual_custo_km'])}** | "
            f"{excesso_txt} | `{row['principal_categoria_desvio']}` | {status_md} |"
        )

    conteudo_doc.extend([
        "",
        "## 5. Análise Dinâmica dos Principais Drivers de Desvio (Alinhada com a Tabela)",
        ""
    ])

    for idx, (_, row) in enumerate(df_ranking.head(3).iterrows(), 1):
        mapa_cat = dict((c[0], c[2]) for c in CATEGORIAS_CUSTO)
        cat_nome = mapa_cat.get(row["principal_categoria_desvio"], row["principal_categoria_desvio"])
        desvios_cats = []
        for col_val, slug, nome_cat in CATEGORIAS_CUSTO:
            g_reais = float(row[f"gap_{slug}_reais"])
            if g_reais > 0:
                desvios_cats.append(f"{nome_cat} ({_fmt_reais_sinal(g_reais)})")
        texto_cats = ", ".join(desvios_cats) if desvios_cats else "sem excedentes positivos isolados"
        conteudo_doc.append(
            f"{idx}. **Veículo {row['veiculo_id']} ({row['modelo']} — `{row['perfil_operacao']}`):** "
            f"Apresentou custo real de **R$ {row['custo_por_km']:.3f}/km** frente à mediana de referência de **R$ {row['benchmark_custo_km']:.3f}/km** "
            f"(**{_fmt_pct_sinal(row['gap_percentual_custo_km'])}**, excesso líquido de **R$ {row['excesso_total_reais']:,.2f}** no período). "
            f"O principal driver de perda foi **{cat_nome}** (`{row['principal_categoria_desvio']}`), com desvios positivos distribuídos em {texto_cats}. "
            f"Na operação física, o ativo rodou {row['km_total_rodado']:,.0f} km com consumo médio de **{row['consumo_medio_kml']:.2f} km/l** "
            f"(benchmark do grupo: {row['benchmark_kml']:.2f} km/l, gap de {_fmt_pct_sinal(row['gap_kml_pct'])}) e registrou "
            f"**{int(row['total_anomalias_telemetria'])} alertas** no módulo ESP32 ({row['anomalias_por_1000km']:.2f} anomalias por 1.000 km)."
        )

    conteudo_doc.extend([
        "",
        f"No consolidado da frota, os dois principais sumidouros financeiros em excesso acima das medianas de referência são **{df_rank_cat.iloc[0]['categoria_rotulo']}** (R$ {df_rank_cat.iloc[0]['excesso_acumulado_reais']:,.2f}, ou {df_rank_cat.iloc[0]['pct_excesso_frota']:.1f}% do desperdício por categoria) e **{df_rank_cat.iloc[1]['categoria_rotulo']}** (R$ {df_rank_cat.iloc[1]['excesso_acumulado_reais']:,.2f}, ou {df_rank_cat.iloc[1]['pct_excesso_frota']:.1f}%), direcionando diretamente as ações de redução de custo na Sprint 3."
    ])

    with open(caminho_doc, "w", encoding="utf-8") as f:
        f.write("\n".join(conteudo_doc) + "\n")

    print(f"Relatório de benchmark por grupo e categoria salvo em: {caminho_doc}")
    return df, df_benchmarks


if __name__ == "__main__":
    calcular_benchmark_e_gaps()
