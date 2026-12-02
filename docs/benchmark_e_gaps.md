# Benchmark Estatístico de Custos e Análise de Gaps de Eficiência

Este documento consolida a metodologia estatística de comparação justa entre veículos da frota Sem Parar Empresas, separando os ativos por perfis homogêneos de operação, detalhando benchmarks por categoria de despesa e mensurando os desvios financeiros reais.

## 1. Princípio da Comparação Justa

Comparar diretamente um caminhão rodoviário pesado a uma van urbana geraria conclusões espúrias. Por isso, a frota foi particionada em 3 grupos com dinâmicas físico-operacionais distintas:
- **LEVE_URBANO:** Furgões e veículos utilitários leves com rotas urbanas e ciclos frequentes de para-e-anda;
- **MEDIO_DISTRIBUICAO:** Caminhões 3/4 e VUCs atuando em distribuição regional intermunicipal e rotas de entrega mista;
- **PESADO_RODOVIARIO:** Cavalos mecânicos e composições pesadas em trajetos estritamente rodoviários de longa distância.

## 2. Parâmetros Estatísticos de Benchmark por Grupo

Adotou-se a **Mediana** como indicador central de referência devido à sua robustez frente a eventuais manutenções corretivas atípicas.

| Perfil de Frota | Qtd | Média (R$/km) | Mediana (R$/km) | Desvio Padrão | Q1 (25%) | Q3 (75%) | IQR | Consumo Ref (km/l) | % Combustível | % Manutenção |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **LEVE_URBANO** | 10 | R$ 0.971 | **R$ 0.823** | R$ 0.399 | R$ 0.724 | R$ 1.026 | R$ 0.302 | 11.52 km/l | 60.1% | 31.9% |
| **MEDIO_DISTRIBUICAO** | 8 | R$ 1.329 | **R$ 1.155** | R$ 0.415 | R$ 1.124 | R$ 1.353 | R$ 0.229 | 6.41 km/l | 78.8% | 12.9% |
| **PESADO_RODOVIARIO** | 7 | R$ 2.892 | **R$ 2.749** | R$ 0.420 | R$ 2.739 | R$ 2.810 | R$ 0.071 | 2.46 km/l | 91.5% | 4.4% |

## 3. Benchmark e Ranking de Perdas por Categoria de Custo

Para mostrar ao gestor **onde** o dinheiro está sendo perdido antes da análise individual, calculou-se o custo por quilômetro e o excesso acumulado acima da mediana de referência para cada categoria de despesa:

### 3.1 Ranking Consolidado de Perdas por Categoria na Frota

| Posição | Categoria de Custo | Gasto Total na Frota | Excesso Acumulado (> Mediana) | Participação na Perda | Veículos Acima da Mediana |
| :---: | :--- | :---: | :---: | :---: | :---: |
| 1 | **Combustível** (`COMBUSTIVEL`) | R$ 722,326.72 | **R$ 47,047.11** | 50.9% | 12 / 25 |
| 2 | **Manutenção** (`MANUTENCAO`) | R$ 79,468.80 | **R$ 36,370.19** | 39.3% | 12 / 25 |
| 3 | **Multas e Impostos** (`MULTAS_IMPOSTOS`) | R$ 14,907.20 | **R$ 5,988.65** | 6.5% | 12 / 25 |
| 4 | **Pedágio Sem Parar** (`PEDAGIO`) | R$ 27,974.20 | **R$ 3,023.50** | 3.3% | 12 / 25 |

### 3.2 Mediana de Referência (R$/km) por Perfil e Categoria

| Perfil de Frota | Categoria | Mediana (R$/km) | Média (R$/km) | Q1 - Q3 (R$/km) | Gasto do Grupo | Excesso no Grupo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `LEVE_URBANO` | Combustível | **R$ 0.5118** | R$ 0.5431 | R$ 0.5011 - R$ 0.5522 | R$ 41,175.77 | R$ 2,576.47 |
| `LEVE_URBANO` | Manutenção | **R$ 0.2629** | R$ 0.3431 | R$ 0.1763 - R$ 0.3971 | R$ 24,789.82 | R$ 8,596.23 |
| `LEVE_URBANO` | Pedágio Sem Parar | **R$ 0.0198** | R$ 0.0210 | R$ 0.0165 - R$ 0.0265 | R$ 1,560.40 | R$ 249.75 |
| `LEVE_URBANO` | Multas e Impostos | **R$ 0.0326** | R$ 0.0637 | R$ 0.0241 - R$ 0.0825 | R$ 4,526.58 | R$ 2,393.33 |
| `MEDIO_DISTRIBUICAO` | Combustível | **R$ 0.9670** | R$ 1.0111 | R$ 0.9189 - R$ 1.0436 | R$ 122,606.27 | R$ 8,828.26 |
| `MEDIO_DISTRIBUICAO` | Manutenção | **R$ 0.1074** | R$ 0.2164 | R$ 0.0388 - R$ 0.2146 | R$ 26,808.62 | R$ 17,061.07 |
| `MEDIO_DISTRIBUICAO` | Pedágio Sem Parar | **R$ 0.0500** | R$ 0.0484 | R$ 0.0352 - R$ 0.0553 | R$ 5,766.60 | R$ 649.60 |
| `MEDIO_DISTRIBUICAO` | Multas e Impostos | **R$ 0.0411** | R$ 0.0535 | R$ 0.0364 - R$ 0.0739 | R$ 6,147.72 | R$ 1,892.00 |
| `PESADO_RODOVIARIO` | Combustível | **R$ 2.5171** | R$ 2.6404 | R$ 2.4490 - R$ 2.6261 | R$ 558,544.68 | R$ 35,644.34 |
| `PESADO_RODOVIARIO` | Manutenção | **R$ 0.1010** | R$ 0.1320 | R$ 0.0723 - R$ 0.1830 | R$ 27,870.36 | R$ 10,714.70 |
| `PESADO_RODOVIARIO` | Pedágio Sem Parar | **R$ 0.0935** | R$ 0.0991 | R$ 0.0819 - R$ 0.1036 | R$ 20,647.20 | R$ 2,124.14 |
| `PESADO_RODOVIARIO` | Multas e Impostos | **R$ 0.0164** | R$ 0.0198 | R$ 0.0064 - R$ 0.0281 | R$ 4,232.90 | R$ 1,706.12 |

## 4. Ranking das Maiores Ineficiências por Veículo

| Posição | Veículo | Modelo | Perfil Operacional | Custo Real (R$/km) | Benchmark (R$/km) | Gap (R$/km) | Gap (%) | Excesso Total (R$) | Principal Categoria | Diagnóstico Regras |
| :---: | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :---: |
| 1 | `SP-V03` | Fiorino 1.4 EVO | `LEVE_URBANO` | R$ 2.029 | R$ 0.823 | +R$ 1.206 | **+146.5%** | R$ 7,403.63 | `MANUTENCAO` | **INEFICIENTE** |
| 2 | `SP-V14` | VW Delivery Express | `MEDIO_DISTRIBUICAO` | R$ 2.269 | R$ 1.155 | +R$ 1.114 | **+96.5%** | R$ 17,868.56 | `MANUTENCAO` | **INEFICIENTE** |
| 3 | `SP-V22` | Scania R450 6x2 | `PESADO_RODOVIARIO` | R$ 3.826 | R$ 2.749 | +R$ 1.077 | **+39.2%** | R$ 34,846.34 | `COMBUSTIVEL` | **INEFICIENTE** |
| 4 | `SP-V16` | Mercedes-Benz Accelo 815 | `MEDIO_DISTRIBUICAO` | R$ 1.558 | R$ 1.155 | +R$ 0.403 | **+34.9%** | R$ 5,665.78 | `MANUTENCAO` | **INEFICIENTE** |
| 5 | `SP-V08` | Fiorino 1.4 EVO | `LEVE_URBANO` | R$ 1.091 | R$ 0.823 | +R$ 0.268 | **+32.6%** | R$ 2,131.40 | `MANUTENCAO` | **INEFICIENTE** |
| 6 | `SP-V06` | Fiorino 1.4 EVO | `LEVE_URBANO` | R$ 1.028 | R$ 0.823 | +R$ 0.205 | **+24.9%** | R$ 1,690.22 | `MANUTENCAO` | **INEFICIENTE** |
| 7 | `SP-V05` | Strada Endurance 1.4 | `LEVE_URBANO` | R$ 1.018 | R$ 0.823 | +R$ 0.195 | **+23.7%** | R$ 1,371.04 | `MANUTENCAO` | **INEFICIENTE** |
| 8 | `SP-V13` | Mercedes-Benz Accelo 815 | `MEDIO_DISTRIBUICAO` | R$ 1.284 | R$ 1.155 | +R$ 0.129 | **+11.2%** | R$ 2,056.00 | `MANUTENCAO` | **ATENCAO** |
| 9 | `SP-V25` | Volvo FH 540 6x4 | `PESADO_RODOVIARIO` | R$ 2.832 | R$ 2.749 | +R$ 0.083 | **+3.0%** | R$ 2,380.44 | `COMBUSTIVEL` | EFICIENTE |
| 10 | `SP-V02` | Strada Endurance 1.4 | `LEVE_URBANO` | R$ 0.847 | R$ 0.823 | +R$ 0.024 | **+2.9%** | R$ 165.74 | `MANUTENCAO` | EFICIENTE |
| 11 | `SP-V21` | Mercedes-Benz Actros 2651 | `PESADO_RODOVIARIO` | R$ 2.788 | R$ 2.749 | +R$ 0.039 | **+1.4%** | R$ 1,179.40 | `MANUTENCAO` | EFICIENTE |
| 12 | `SP-V17` | Mercedes-Benz Accelo 815 | `MEDIO_DISTRIBUICAO` | R$ 1.161 | R$ 1.155 | +R$ 0.006 | **+0.5%** | R$ 99.53 | `COMBUSTIVEL` | EFICIENTE |
| 13 | `SP-V20` | Mercedes-Benz Actros 2651 | `PESADO_RODOVIARIO` | R$ 2.749 | R$ 2.749 | R$ 0.000 | **0.0%** | R$ 0.00 | `DENTRO_BENCHMARK` | EFICIENTE |
| 14 | `SP-V24` | Scania R450 6x2 | `PESADO_RODOVIARIO` | R$ 2.746 | R$ 2.749 | -R$ 0.003 | **-0.1%** | R$ 0.00 | `DENTRO_BENCHMARK` | EFICIENTE |
| 15 | `SP-V15` | VW Delivery Express | `MEDIO_DISTRIBUICAO` | R$ 1.148 | R$ 1.155 | -R$ 0.007 | **-0.6%** | R$ 0.00 | `DENTRO_BENCHMARK` | EFICIENTE |
| 16 | `SP-V23` | Volvo FH 540 6x4 | `PESADO_RODOVIARIO` | R$ 2.731 | R$ 2.749 | -R$ 0.018 | **-0.7%** | R$ 0.00 | `DENTRO_BENCHMARK` | EFICIENTE |
| 17 | `SP-V11` | Iveco Daily 35S15 | `MEDIO_DISTRIBUICAO` | R$ 1.145 | R$ 1.155 | -R$ 0.010 | **-0.9%** | R$ 0.00 | `DENTRO_BENCHMARK` | EFICIENTE |
| 18 | `SP-V09` | Strada Endurance 1.4 | `LEVE_URBANO` | R$ 0.799 | R$ 0.823 | -R$ 0.024 | **-2.9%** | R$ 0.00 | `DENTRO_BENCHMARK` | EFICIENTE |
| 19 | `SP-V19` | Scania R450 6x2 | `PESADO_RODOVIARIO` | R$ 2.569 | R$ 2.749 | -R$ 0.180 | **-6.5%** | R$ 0.00 | `DENTRO_BENCHMARK` | EFICIENTE |
| 20 | `SP-V04` | Strada Endurance 1.4 | `LEVE_URBANO` | R$ 0.766 | R$ 0.823 | -R$ 0.057 | **-6.9%** | R$ 0.00 | `DENTRO_BENCHMARK` | EFICIENTE |
| 21 | `SP-V12` | VW Delivery Express | `MEDIO_DISTRIBUICAO` | R$ 1.060 | R$ 1.155 | -R$ 0.095 | **-8.2%** | R$ 0.00 | `DENTRO_BENCHMARK` | EFICIENTE |
| 22 | `SP-V18` | Iveco Daily 35S15 | `MEDIO_DISTRIBUICAO` | R$ 1.009 | R$ 1.155 | -R$ 0.146 | **-12.6%** | R$ 0.00 | `DENTRO_BENCHMARK` | EFICIENTE |
| 23 | `SP-V01` | Strada Endurance 1.4 | `LEVE_URBANO` | R$ 0.710 | R$ 0.823 | -R$ 0.113 | **-13.7%** | R$ 0.00 | `DENTRO_BENCHMARK` | EFICIENTE |
| 24 | `SP-V07` | Fiorino 1.4 EVO | `LEVE_URBANO` | R$ 0.710 | R$ 0.823 | -R$ 0.113 | **-13.7%** | R$ 0.00 | `DENTRO_BENCHMARK` | EFICIENTE |
| 25 | `SP-V10` | Kangoo Maxi 1.6 | `LEVE_URBANO` | R$ 0.709 | R$ 0.823 | -R$ 0.114 | **-13.8%** | R$ 0.00 | `DENTRO_BENCHMARK` | EFICIENTE |

## 5. Análise Dinâmica dos Principais Drivers de Desvio (Alinhada com a Tabela)

1. **Veículo SP-V03 (Fiorino 1.4 EVO — `LEVE_URBANO`):** Apresentou custo real de **R$ 2.029/km** frente à mediana de referência de **R$ 0.823/km** (**+146.5%**, excesso líquido de **R$ 7,403.63** no período). O principal driver de perda foi **Manutenção** (`MANUTENCAO`), com desvios positivos distribuídos em Combustível (+R$ 1,278.75), Manutenção (+R$ 4,774.30), Pedágio Sem Parar (+R$ 76.74), Multas e Impostos (+R$ 1,248.67). Na operação física, o ativo rodou 6,139 km com consumo médio de **8.18 km/l** (benchmark do grupo: 11.52 km/l, gap de -29.0%) e registrou **21 alertas** no módulo ESP32 (3.42 anomalias por 1.000 km).
2. **Veículo SP-V14 (VW Delivery Express — `MEDIO_DISTRIBUICAO`):** Apresentou custo real de **R$ 2.269/km** frente à mediana de referência de **R$ 1.155/km** (**+96.5%**, excesso líquido de **R$ 17,868.56** no período). O principal driver de perda foi **Manutenção** (`MANUTENCAO`), com desvios positivos distribuídos em Combustível (+R$ 4,921.07), Manutenção (+R$ 12,995.61). Na operação física, o ativo rodou 16,040 km com consumo médio de **4.86 km/l** (benchmark do grupo: 6.41 km/l, gap de -24.2%) e registrou **15 alertas** no módulo ESP32 (0.94 anomalias por 1.000 km).
3. **Veículo SP-V22 (Scania R450 6x2 — `PESADO_RODOVIARIO`):** Apresentou custo real de **R$ 3.826/km** frente à mediana de referência de **R$ 2.749/km** (**+39.2%**, excesso líquido de **R$ 34,846.34** no período). O principal driver de perda foi **Combustível** (`COMBUSTIVEL`), com desvios positivos distribuídos em Combustível (+R$ 29,148.62), Manutenção (+R$ 5,872.43), Multas e Impostos (+R$ 999.77). Na operação física, o ativo rodou 32,355 km com consumo médio de **1.81 km/l** (benchmark do grupo: 2.46 km/l, gap de -26.4%) e registrou **23 alertas** no módulo ESP32 (0.71 anomalias por 1.000 km).

No consolidado da frota, os dois principais sumidouros financeiros em excesso acima das medianas de referência são **Combustível** (R$ 47,047.11, ou 50.9% do desperdício por categoria) e **Manutenção** (R$ 36,370.19, ou 39.3%), direcionando diretamente as ações de redução de custo na Sprint 3.
