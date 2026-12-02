# Diagnóstico de Eficiência da Frota: Regras de Negócio vs. Machine Learning

Este documento compara o diagnóstico heurístico por regras de negócio com modelos supervisionados avaliados sob protocolo rigoroso **sem vazamento de dados (sem `gap_percentual_custo_km` nos atributos)** e com **separação estrita por veículo (`StratifiedGroupKFold`, 5 folds)**.

## 1. Definição dos Rótulos e Justificativa dos Cortes (+5% e +20%)

- **EFICIENTE (`gap_percentual_custo_km <= +5.0%`):** Veículos operando próximos ou abaixo da mediana do seu grupo homogêneo;
- **ATENCAO (`+5.0% < gap_percentual_custo_km <= +20.0%`):** Zona de alerta preventivo, exigindo revisão de rotas, telemetria e consumo;
- **INEFICIENTE (`gap_percentual_custo_km > +20.0%`):** Desvio crítico de TCO com impacto financeiro imediato.

### Por que os cortes de +5% e +20% foram adotados?
1. **Faixa de Tolerância Normal (+5%):** Em frotas reais, variações usuais de preço do diesel/etanol entre postos, oscilações de tráfego urbano e pequenas variações de carga geram dispersão natural em torno da mediana (o IQR do grupo pesado representa ~2,6% da mediana e variações operacionais usuais ficam em até 5%). Penalizar desvios menores que +5% criaria falsos positivos constantes;
2. **Limiar de Ruptura de Margem (+20%):** Um acréscimo superior a +20% sobre a mediana do grupo ultrapassa o terceiro quartil (Q3) em todos os perfis da frota e sinaliza ocorrência estrutural (manutenção corretiva recorrente, degradação de km/l acima de 15% ou acúmulo de multas), justificando intervenção imediata na Sprint 3.

## 2. Protocolo Experimental: Impacto do Vazamento vs. Avaliação Honesta por Veículo

- **Experimento A (Referência de Vazamento):** Mantém `gap_percentual_custo_km` entre os atributos e usa divisão aleatória 80/20 (ciclos do mesmo veículo aparecem no treino e no teste). Nesse cenário, os modelos em árvore apenas reproduzem a regra de corte (`100.0%`);
- **Experimento B (Principal — Sem Vazamento por Veículo):** Remove `gap_percentual_custo_km` das features — usando apenas eficiência física (`razao_consumo_fabrica`, `gap_kml_pct`), estrutura de gastos (`pct_combustivel`, `pct_manutencao`, `pct_pedagio`, `pct_multas_impostos`) e telemetria ESP32 (`anomalias_por_1000km`) — e separa treino e teste por `veiculo_id` via `StratifiedGroupKFold(5)`.

| Algoritmo | Paradigma | Exp. A (Com Vazamento) | Exp. B: Acc CV (Por Veículo) | F1-Ponderado | F1-Macro | Concordância Frota (OOF) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Ir Além: Rede Neural Artificial MLP** | Rede Neural Multi-Layer Perceptron | 100.0% | **85.7% +/- 16.2%** | 0.8346 | 0.5639 | 88.0% |
| **Random Forest** | Ensemble (Bagging de Árvores) | 100.0% | **85.0% +/- 11.6%** | 0.8288 | 0.5595 | 80.0% |
| **Regressão Logística** | Linear Probabilístico | 96.7% | **82.0% +/- 14.3%** | 0.8039 | 0.5345 | 80.0% |
| **Árvore de Decisão (Introdutório)** | Particionamento Recursivo | 100.0% | **65.0% +/- 3.0%** | 0.6045 | 0.3519 | 64.0% |

> **Modelo Campeão no Experimento B (Sem Vazamento):** `Ir Além: Rede Neural Artificial MLP`.

## 3. Matrizes de Confusão Out-of-Fold (Sem `gap_percentual_custo_km`, Por Veículo)

### 3.1 Avaliação Out-of-Fold nos 300 Ciclos Operacionais

| Classe Real \ Previsto | EFICIENTE | ATENCAO | INEFICIENTE |
| :--- | :---: | :---: | :---: |
| **EFICIENTE** | **199** | 0 | 5 |
| **ATENCAO** | 12 | **0** | 0 |
| **INEFICIENTE** | 26 | 0 | **58** |

### 3.2 Avaliação Out-of-Fold nos 25 Veículos Reais da Frota

| Regra de Negócio \ Predição ML (OOF) | EFICIENTE | ATENCAO | INEFICIENTE |
| :--- | :---: | :---: | :---: |
| **EFICIENTE** | **17** | 0 | 0 |
| **ATENCAO** | 1 | **0** | 0 |
| **INEFICIENTE** | 2 | 0 | **5** |

## 4. Análise das Divergências Concretas entre Regra e Modelo

- **Taxa de Concordância Out-of-Fold nos 25 Veículos:** **88.0%** (22 de 25 veículos).
- Diferentemente do Experimento A (`100%` por reprodução trivial da regra), o Experimento B revela onde o modelo puramente operacional **concorda e onde diverge** da regra contábil baseada em `gap_percentual_custo_km`:

| Veículo | Perfil | Gap Custo (%) | Consumo (km/l) | % Manut. | Principal Desvio | Regra Fixa | Predição ML (OOF) |
| :---: | :--- | :---: | :---: | :---: | :--- | :---: | :---: |
| `SP-V06` | `LEVE_URBANO` | +24.9% | 11.40 | 46.0% | `MANUTENCAO` | `INEFICIENTE` | `EFICIENTE` |
| `SP-V05` | `LEVE_URBANO` | +23.7% | 11.90 | 39.7% | `MANUTENCAO` | `INEFICIENTE` | `EFICIENTE` |
| `SP-V13` | `MEDIO_DISTRIBUICAO` | +11.2% | 6.16 | 14.3% | `MANUTENCAO` | `ATENCAO` | `EFICIENTE` |

### Por que ocorrem essas divergências?
1. **Escassez da classe `ATENCAO` (apenas 1 veículo real: `SP-V13`):** Com separação por `veiculo_id`, quando `SP-V13` está no fold de teste não existe outro veículo `ATENCAO` no treino, impedindo qualquer classificador supervisionado (MLP, Random Forest ou Árvore) de aprender a faixa intermediária;
2. **Desvios concentrados em Manutenção/Multas sem degradação severa de km/l:** Veículos como `SP-V06` (`11.40 km/l`, `46.0%` do custo em manutenção) e `SP-V05` (`11.90 km/l`, `39.7%` em manutenção) apresentam consumo de combustível próximo à mediana do grupo `LEVE_URBANO` (`11.52 km/l`), mas ultrapassam +20% de custo/km devido a corretivas e multas. Sem `gap_percentual_custo_km`, o modelo tende a ponderar fortemente o desempenho energético e pode classificá-los como `EFICIENTE`;
3. **Heterogeneidade interna nos grupos e tamanho amostral:** Nos modelos baseados em árvore sem o atributo financeiro de gap (que atingiram 64% a 80% de concordância OOF), diferenças de motorização dentro do mesmo perfil (ex.: Kangoo 1.6 Flex vs. Fiorino/Strada) ou gastos absolutos elevados sem aumento proporcional na fatia percentual de manutenção também geram divergências frente à regra contábil fixa.

## 5. Estrutura das Regras Aprendidas pela Árvore de Decisão (Sem `gap_percentual_custo_km`)

```text
|--- pct_combustivel <= 58.31
|   |--- pct_pedagio <= 2.93
|   |   |--- class: INEFICIENTE
|   |--- pct_pedagio >  2.93
|   |   |--- class: EFICIENTE
|--- pct_combustivel >  58.31
|   |--- gap_kml_pct <= -13.18
|   |   |--- pct_pedagio <= 2.48
|   |   |   |--- class: INEFICIENTE
|   |   |--- pct_pedagio >  2.48
|   |   |   |--- class: EFICIENTE
|   |--- gap_kml_pct >  -13.18
|   |   |--- pct_manutencao <= 12.33
|   |   |   |--- class: EFICIENTE
|   |   |--- pct_manutencao >  12.33
|   |   |   |--- pct_pedagio <= 3.53
|   |   |   |   |--- class: EFICIENTE
|   |   |   |--- pct_pedagio >  3.53
|   |   |   |   |--- class: ATENCAO
```

## 6. Análise Crítica do Requisito 'Ir Além': O que a Rede Neural MLP Ganha e Perde com Poucos Dados

No Experimento B (sem vazamento e separado por veículo), a **Rede Neural MLP (`Dense(16) -> Dense(8)`, regularização L2 `alpha=0.05`)** obteve acurácia média de **85.7% (+/- 16.2%)** e F1-Macro de **0.5639**, contra **85.0% (+/- 11.6%)** do Random Forest e **65.0% (+/- 3.0%)** da Árvore de Decisão:

- **O que a MLP ganha:** Ao projetar combinações lineares e não lineares suaves (ReLU) entre eficiência relativa (`razao_consumo_fabrica`, `gap_kml_pct`) e o perfil percentual de custos (`pct_combustivel`, `pct_manutencao`, `pct_multas_impostos`), a MLP consegue capturar interações contínuas sem depender de cortes ortogonais rígidos por variável;
- **O que a MLP perde com poucos dados (25 veículos):**
  1. *Variância e sensibilidade à partição:* Apesar dos 300 ciclos sintéticos, existem apenas **25 entidades independentes**, resultando em desvio padrão elevado entre folds (`+/- 16.2%`) e risco de memorizar assinaturas específicas dos veículos do treino;
  2. *Baixa interpretabilidade para o gestor:* Diferentemente da Árvore de Decisão (Seção 5) e da importância de variáveis do Random Forest, a MLP atua como caixa-preta para auditoria operacional;
  3. *Sensibilidade a escala e hiperparâmetros:* Exige padronização (`StandardScaler`) e ajuste cuidadoso de regularização (`alpha`) para convergir sem sobreajuste.
- **Conclusão prática para produção:** Enquanto a base tiver dezenas de veículos, modelos lineares/ensembles de árvores (`Random Forest` / `Regressão Logística`) são preferíveis pela estabilidade e explicabilidade; a MLP passa a justificar seu uso quando o histórico atingir centenas de veículos e múltiplas janelas mensais reais.
