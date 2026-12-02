# FIAP - Faculdade de Informática e Administração Paulista

<p align="center">
<a href="https://www.fiap.com.br/">
  <img src="assets/logo-fiap.png" 
       alt="FIAP - Faculdade de Informática e Administração Paulista" 
       width="40%">
</a>
</p>

<br>

# Calculadora de Redução de Custos de Frota
## Challenge Sem Parar Empresas (Corpay) — 1º Ano de Inteligência Artificial
### Sprint 2: Inteligência e Diagnóstico da Eficiência de Frota

---

## Integrante (Grupo Individual):
- **Angelo Guilherme Sfreddo** — *RM: 566580* — Turma: **1TIAO**

## Corpo Docente e Coordenação:
- **Coordenador Geral:** [Prof. André Godoi Chiovato](https://www.linkedin.com/in/andregodoichiovato/)
- **Tutor da Disciplina:** Equipe de Tutoria FIAP ON — Inteligência Artificial (`fiap-tutoria`)

---

## Links do Projeto
* **Repositório GitHub Privado:** [https://github.com/angelosfreddo/challange-semparar-sprint2](https://github.com/angelosfreddo/challange-semparar-sprint2) *(Acesso concedido para `fiap-tutoria`)*
* **Vídeo Demonstrativo no YouTube (Não Listado, até 5 min):** [https://youtu.be/eWbmq8-mzmQ](https://youtu.be/eWbmq8-mzmQ)
* **Simulador Wokwi do Módulo IoT ESP32:** [Wokwi ESP32 Telemetria Sem Parar](https://wokwi.com/projects/new/esp32)

---

## Sumário Executivo
1. [Evolução do Projeto desde a Sprint 1](#1-evolução-do-projeto-desde-a-sprint-1)
2. [Arquitetura da Solução e Integração das Disciplinas](#2-arquitetura-da-solução-e-integração-das-disciplinas)
3. [Módulo de Borda IoT e Telemetria Veicular (ESP32)](#3-módulo-de-borda-iot-e-telemetria-veicular-esp32)
4. [Ingestão Multiformato e Normalização de Custos](#4-ingestão-multiformato-e-normalização-de-custos)
5. [Auditoria e Verificações de Qualidade de Dados (Cognitive Data Science)](#5-auditoria-e-verificações-de-qualidade-de-dados-cognitive-data-science)
6. [Benchmark Estatístico e Análise de Gaps de Ineficiência](#6-benchmark-estatístico-e-análise-de-gaps-de-ineficiência)
7. [Diagnóstico por Regras de Negócio e Machine Learning](#7-diagnóstico-por-regras-de-negócio-e-machine-learning)
8. [Requisitos "Ir Além": Rede Neural MLP e OCR de Faturas](#8-requisitos-ir-além-rede-neural-mlp-e-ocr-de-faturas)
9. [Estrutura do Repositório](#9-estrutura-do-repositório)
10. [Instruções de Execução Passo a Passo](#10-instruções-de-execução-passo-a-passo)
11. [Quadro Kanban e Planejamento para a Sprint 3](#11-quadro-kanban-e-planejamento-para-a-sprint-3)

---

## 1. Evolução do Projeto desde a Sprint 1

Na **Sprint 1**, compreendemos a dor de mercado dos frotistas clientes da Sem Parar Empresas, que sofrem com custos dispersos em planilhas, extratos e recibos avulsos. Mapeamos 20 User Stories, definimos três personas-chave (Gestor de Frota, CFO e Sem Parar) e concebemos a arquitetura em três níveis de maturidade (Bronze, Prata e Ouro).

Na presente **Sprint 2 (Inteligência e Diagnóstico)**, transformamos esse planejamento em um **fluxo real, funcional e reproduzível**, integrando todas as disciplinas estudadas até a Fase 3 para responder com rigor científico e evidências empíricas a duas perguntas centrais do gestor:
1. **Quanto a minha operação realmente custa?** (Consolidação do TCO real por categoria, veículo e custo por quilômetro);
2. **Onde ela está menos eficiente do que deveria?** (Identificação cirúrgica dos desvios a partir de benchmarks justos por perfil operacional e correlação com alertas de telemetria).

---

## 2. Arquitetura da Solução e Integração das Disciplinas

A solução foi concebida de forma modular em quatro camadas encadeadas, sem dependência de bancos externos ou nuvem corporativa:

<p align="center">
  <img src="assets/diagramas/05_arquitetura_solucao_sprint2.png" alt="Arquitetura da Solução Sprint 2" width="95%">
</p>

### Integração Disciplinar (Fase 3):
- **AI Computer Systems & Sensors:** ESP32 no Wokwi coletando telemetria (velocidade, rotação, temperatura do motor e combustível) e detectando anomalias térmicas e mecânicas com sinalização em LEDs, alarme sonoro e telemetria serial CSV;
- **Computational Thinking with Python:** Ingestão de arquivos heterogêneos (CSV, JSON, TXT posicional/pipe), unificação de grandezas monetárias e físicas e exportação no padrão ISO-8601;
- **Cognitive Data Science:** Auditoria de integridade com detecção e tratamento de registros negativos, nulos, duplicados, chaves órfãs e inconsistências físicas de consumo;
- **Statistical Computing:** Segmentação da frota em três grupos homogêneos, cálculo de benchmarks robustos (mediana, quartis Q1/Q3, IQR) e cálculo do Gap de Eficiência (R$/km e %);
- **Machine Learning & Modelling:** Classificação supervisionada (Árvore de Decisão, Regressão Logística, Random Forest) e Rede Neural MLP (`MLPClassifier`) avaliadas **sem vazamento de dados** (sem `gap_percentual_custo_km` como atributo) e com validação separada por veículo (`StratifiedGroupKFold`), confrontadas com as regras heurísticas (+5% e +20%), além de leitura real de comprovantes PDF integrada ao pipeline.

---

## 3. Módulo de Borda IoT e Telemetria Veicular (ESP32)

O módulo de borda simula um computador de bordo veicular responsável pelo monitoramento contínuo dos parâmetros do motor e da condução:

- **Código-fonte:** [`src/iot_esp32/sketch.ino`](src/iot_esp32/sketch.ino)
- **Diagrama de Componentes:** [`src/iot_esp32/diagram.json`](src/iot_esp32/diagram.json)
- **Bibliotecas Necessárias:** [`src/iot_esp32/libraries.txt`](src/iot_esp32/libraries.txt) (`LiquidCrystal I2C`)
- **Amostra Gerada:** [`data/telemetria/telemetria_esp32_amostra.csv`](data/telemetria/telemetria_esp32_amostra.csv) (5.000 registros exportados)

### Regras de Borda e Detecção de Anomalias:
| Variável Veicular | Faixa Operacional | Limite de Atenção (LED Amarelo) | Limite Crítico (LED Vermelho + Buzzer) |
| :--- | :---: | :---: | :---: |
| **Temperatura do Motor** | 75 °C a 94 °C | $\ge 98\text{ }^\circ\text{C}$ (Temperatura Elevada) | $\ge 105\text{ }^\circ\text{C}$ (**Superaquecimento**) |
| **Rotação do Virabrequim (RPM)** | 1.800 a 2.800 RPM | $\ge 3.100\text{ RPM}$ (Rotação Elevada) | $\ge 3.800\text{ RPM}$ (**Giro Excessivo**) |
| **Velocidade Instantânea** | 40 a 90 km/h | $\ge 95\text{ km/h}$ (Velocidade Elevada) | $\ge 115\text{ km/h}$ (**Excesso de Velocidade**) |
| **Nível do Tanque de Combustível** | 20% a 100% | $\le 15\%$ (Reserva Crítica) | - |

---

## 4. Ingestão Multiformato e Normalização de Custos

O módulo [`src/ingestion/normalizador.py`](src/ingestion/normalizador.py) processa **1.671 transações** originadas em cinco fontes distintas da empresa:

1. **Combustível (`data/raw/custos_combustivel.csv`):** 560 abastecimentos com odômetro acumulado, litros, preço unitário e valor total;
2. **Pedágio Sem Parar (`data/raw/custos_pedagio_semparar.json`):** 1.004 passagens de praça com identificação de praça, rodovia, concessionária, eixos e tarifa cobrada;
3. **Manutenção (`data/raw/custos_manutencao.txt`):** 61 ordens de serviço em formato delimitado por pipes (`REG|ID|DATA|VEICULO|TIPO|VALOR|DESC|OFICINA`), separando reparos preventivos e corretivos;
4. **Multas e Impostos (`data/raw/custos_multas_impostos.csv`):** 44 lançamentos de infrações de trânsito e parcelas de IPVA/licenciamento;
5. **Comprovantes Fiscais Reais em PDF (`data/raw/comprovantes/`):** 2 comprovantes reais em `.pdf` (`cupom_combustivel_sp_v04.pdf` e `ticket_pedagio_sp_v12.pdf`) lidos via `pdftotext` pelo extrator [`src/ingestion/extrator_faturas.py`](src/ingestion/extrator_faturas.py) e convertidos para o esquema unificado.

**Resultado da Normalização:** Bases unificadas salvas em [`data/processed/base_custos_normalizada.csv`](data/processed/base_custos_normalizada.csv) e [`data/processed/base_custos_normalizada.json`](data/processed/base_custos_normalizada.json).

---

## 5. Auditoria e Verificações de Qualidade de Dados (Cognitive Data Science)

Em frotas reais, dados fragmentados contêm falhas operacionais que distorcem o custo por quilômetro. O módulo [`src/quality/auditoria_qualidade.py`](src/quality/auditoria_qualidade.py) aplicou verificações sistemáticas, documentadas no [Relatório de Auditoria](docs/relatorio_qualidade_dados.md):

| Categoria da Inconsistência | Quantidade | Risco Evitado | Tratamento Aplicado |
| :--- | :---: | :--- | :--- |
| **Valores Negativos** | 2 | Distorção artificial do custo total por estornos de posto | Descarte auditado |
| **Campos Obrigatórios Nulos** | 2 | Perda da rastreabilidade fiscal e contábil do ativo | Descarte por inviabilidade |
| **Chaves Órfãs (Veículos Inexistentes)** | 2 | Lançamento indevido de despesas de terceiros (`SP-V99`, `SP-V88`) | Isolamento em quarentena |
| **Duplicidades de Transação** | 2 | Faturamento duplo do mesmo evento de pedágio ou combustível | Deduplicação por ID de transação |
| **Consumo Fisicamente Incoerente** | 1 | Registro absurdo de 98 km/l para caminhão pesado Scania | Imputação técnica pela mediana do ativo |

A base transacional limpa totalizou **1.663 transações homologadas** (incluindo os 2 comprovantes extraídos de PDFs reais), consolidando os **25 veículos** em [`data/processed/frota_consolidada_mes.csv`](data/processed/frota_consolidada_mes.csv).

---

## 6. Benchmark Estatístico e Análise de Gaps de Ineficiência

Para não penalizar veículos de carga pesada que trafegam em rodovias, dividimos a frota em três grupos de comparação justa:

<p align="center">
  <img src="assets/diagramas/01_boxplot_custo_km_por_perfil_frota.png" alt="Boxplot de Custos por Grupo" width="80%">
</p>

### Parâmetros Estatísticos de Benchmark por Grupo ([`docs/benchmark_e_gaps.md`](docs/benchmark_e_gaps.md)):

| Perfil de Frota | Veículos | Média (R$/km) | Mediana (Benchmark) | Desvio Padrão | Q1 (25%) | Q3 (75%) | Consumo Ref |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **LEVE_URBANO** | 10 | R$ 0.971 | **R$ 0.823 / km** | R$ 0.399 | R$ 0.724 | R$ 1.026 | 11.52 km/l |
| **MEDIO_DISTRIBUICAO** | 8 | R$ 1.329 | **R$ 1.155 / km** | R$ 0.415 | R$ 1.124 | R$ 1.353 | 6.41 km/l |
| **PESADO_RODOVIARIO** | 7 | R$ 2.892 | **R$ 2.749 / km** | R$ 0.420 | R$ 2.739 | R$ 2.810 | 2.46 km/l |

### Visão por Categoria de Custo (Onde Está a Perda Financeira):
Calculamos também o benchmark (mediana em R$/km) por grupo e o **excesso acumulado acima da mediana** para cada categoria de despesa ([`data/processed/tabela_benchmarks_categorias.csv`](data/processed/tabela_benchmarks_categorias.csv)):

| Posição | Categoria de Custo | Gasto Total na Frota | Excesso Acumulado (> Mediana) | Participação na Perda | Veículos Acima da Mediana |
| :---: | :--- | :---: | :---: | :---: | :---: |
| 1 | **Combustível** (`COMBUSTIVEL`) | R$ 722,326.72 | **R$ 47,047.11** | 50.9% | 12 / 25 |
| 2 | **Manutenção** (`MANUTENCAO`) | R$ 79,468.80 | **R$ 36,370.19** | 39.3% | 12 / 25 |
| 3 | **Multas e Impostos** (`MULTAS_IMPOSTOS`) | R$ 14,907.20 | **R$ 5,988.65** | 6.5% | 12 / 25 |
| 4 | **Pedágio Sem Parar** (`PEDAGIO`) | R$ 27,974.20 | **R$ 3,023.50** | 3.3% | 12 / 25 |

<p align="center">
  <img src="assets/diagramas/06_gaps_por_categoria_custo.png" alt="Perdas por Categoria de Custo" width="90%">
</p>

### Ranking dos Maiores Gaps por Veículo ([`assets/diagramas/03_ranking_gaps_ineficiencia_frota.png`](assets/diagramas/03_ranking_gaps_ineficiencia_frota.png)):
1. **`SP-V03` (Fiorino 1.4 EVO — Leve Urbano):** Custo de **R$ 2.029/km (+146.5% de gap | Excesso: R$ 7,403.63)**. Principal driver: `MANUTENCAO` (+R$ 4,774.30), somado a consumo de 8.18 km/l (-29.0% frente ao grupo) e 21 alertas no ESP32 (3.42/1.000 km);
2. **`SP-V14` (VW Delivery Express — Médio Distribuição):** Custo de **R$ 2.269/km (+96.5% de gap | Excesso: R$ 17,868.56)**. Principal driver: `MANUTENCAO` (+R$ 12,995.61), acompanhado de consumo de 4.86 km/l (-24.2%) e 15 alertas no ESP32;
3. **`SP-V22` (Scania R450 6x2 — Pesado Rodoviário):** Custo de **R$ 3.826/km (+39.2% de gap | Excesso: R$ 34,846.34)**. Principal driver: `COMBUSTIVEL` (+R$ 29,148.62), com consumo de 1.81 km/l (-26.4%) e 23 alertas de telemetria.

<p align="center">
  <img src="assets/diagramas/03_ranking_gaps_ineficiencia_frota.png" alt="Ranking de Gaps de Ineficiência" width="85%">
</p>

---

## 7. Diagnóstico por Regras de Negócio e Machine Learning

Implementamos e confrontamos o diagnóstico heurístico com modelos avaliados **sem vazamento de dados**:

### 7.1 Regras de Negócio e Justificativa dos Cortes (+5% e +20%)
- **EFICIENTE (até +5.0%):** 17 veículos. **Por que +5%?** Absorve oscilações normais de preço de combustível entre postos, rotas urbanas e pequenas variações de carga (o IQR do grupo pesado representa ~2,6% da mediana), evitando falsos alarmes operacionais;
- **ATENÇÃO (+5.01% a +20.0%):** 1 veículo (`SP-V13`). Zona intermediária de monitoramento preventivo de manutenção e condução;
- **INEFICIENTE (acima de +20.0%):** 7 veículos. **Por que +20%?** Supera o terceiro quartil (Q3) em todos os perfis da frota e caracteriza ruptura estrutural de TCO por corretivas recorrentes, perda severa de km/l ou multas.

### 7.2 Modelos Supervisionados Sem Vazamento e Separados por Veículo ([`src/ml/classificador_eficiencia.py`](src/ml/classificador_eficiencia.py))
Quando `gap_percentual_custo_km` entrava como atributo (Experimento A), os modelos em árvore apenas reproduziam a regra (`100.0%`). No **Experimento B (Principal)**, removemos `gap_percentual_custo_km` das features — mantendo apenas variáveis físicas/operacionais e composição de custos — e separamos treino e teste por `veiculo_id` via `StratifiedGroupKFold(5)` sobre os 300 ciclos:

| Algoritmo | Exp. A (Com Vazamento) | Exp. B: Acc CV (Por Veículo) | F1-Ponderado | F1-Macro | Concordância Frota (OOF) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Ir Além: Rede Neural Artificial MLP** | 100.0% | **85.7% +/- 16.2%** | 0.8346 | 0.5639 | **88.0%** (22/25) |
| **Random Forest** | 100.0% | **85.0% +/- 11.6%** | 0.8288 | 0.5595 | 80.0% (20/25) |
| **Regressão Logística** | 96.7% | **82.0% +/- 14.3%** | 0.8039 | 0.5345 | 80.0% (20/25) |
| **Árvore de Decisão (Introdutório)** | 100.0% | **65.0% +/- 3.0%** | 0.6045 | 0.3519 | 64.0% (16/25) |

<p align="center">
  <img src="assets/diagramas/04_matriz_confusao_classificador_ml.png" alt="Matriz de Confusão Out-of-Fold do Modelo" width="62%">
</p>

**Casos Concretos de Divergência entre Regras e ML (OOF — 88.0% de concordância na MLP):**
As divergências detalhadas em [`docs/diagnostico_regras_vs_ml.md`](docs/diagnostico_regras_vs_ml.md) ocorrem em 3 veículos reais:
1. **`SP-V06` (+24.9%) e `SP-V05` (+23.7%):** Classificados como `INEFICIENTE` pela regra financeira, mas preditos como `EFICIENTE` pelo modelo operacional porque mantiveram `km/l` próximo à mediana do grupo (`11.40` e `11.90 km/l` vs. `11.52 km/l`), concentrando sua perda em manutenção corretiva (`46.0%` e `39.7%`);
2. **`SP-V13` (+11.2%):** Único veículo real da classe `ATENCAO`; com validação separada por `veiculo_id`, não há outro exemplo de `ATENCAO` no treino quando `SP-V13` está no teste.

---

## 8. Requisitos "Ir Além": Análise Crítica da MLP e Leitura Real de PDFs

1. **Rede Neural Artificial MLP (`MLPClassifier`) — O que ganha e o que perde com poucos dados:**
   - **Ganhos:** Combinações não lineares suaves (ReLU, camadas `16 -> 8`, regularização `alpha=0.05`) entre consumo relativo e mix de despesas superaram levemente os modelos tradicionais na média de CV (`85.7%` vs. `85.0%` do Random Forest e `65.0%` da Árvore);
   - **Perdas com poucos dados (25 ativos independentes):** Maior variância entre folds (`+/- 16.2%` vs. `+/- 11.6%` no Random Forest), menor explicabilidade que a Árvore de Decisão e dependência de `StandardScaler`. Em bases pequenas, `Random Forest` oferece melhor equilíbrio entre estabilidade e auditabilidade; a MLP ganha tração conforme o histórico cresce em número de veículos reais.

2. **Extrator Real de Comprovantes em PDF Integrado ao Pipeline ([`src/ingestion/extrator_faturas.py`](src/ingestion/extrator_faturas.py)):**
   - Lê arquivos `.pdf` reais em `data/raw/comprovantes/` via `pdftotext` (com fallback `pypdf`/`pdfplumber` e suporte OCR opcional em imagens via `pytesseract`), extraindo placa/tag, data ISO-8601, litragem, km percorrido, estabelecimento e valor total com ID determinístico (`SHA-256`) e injetando os registros diretamente na base padronizada (`normalizador.py`).

---

## 9. Estrutura do Repositório

```text
fase4/challenge-sprint2/
├── assets/
│   ├── logo-fiap.png                               # Logotipo oficial da instituição
│   └── diagramas/                                  # 6 gráficos e diagramas de alta resolução
│       ├── 01_boxplot_custo_km_por_perfil_frota.png
│       ├── 02_matriz_correlacao_custos_e_operacao.png
│       ├── 03_ranking_gaps_ineficiencia_frota.png
│       ├── 04_matriz_confusao_classificador_ml.png
│       ├── 05_arquitetura_solucao_sprint2.png
│       └── 06_gaps_por_categoria_custo.png
├── data/
│   ├── raw/                                        # Fontes brutas + comprovantes PDF reais
│   │   ├── cadastro_frota.csv
│   │   ├── custos_combustivel.csv
│   │   ├── custos_pedagio_semparar.json
│   │   ├── custos_manutencao.txt
│   │   ├── custos_multas_impostos.csv
│   │   └── comprovantes/                           # Cupons fiscais e recibos reais em .pdf
│   ├── processed/                                  # Bases normalizadas, auditadas e com benchmark
│   │   ├── base_custos_normalizada.csv
│   │   ├── base_custos_normalizada.json
│   │   ├── base_custos_auditada.csv
│   │   ├── frota_consolidada_mes.csv
│   │   ├── tabela_benchmarks_grupos.csv
│   │   ├── tabela_benchmarks_categorias.csv
│   │   └── frota_com_benchmark_e_ml.csv
│   ├── telemetria/                                 # Leituras exportadas do microcontrolador ESP32
│   │   └── telemetria_esp32_amostra.csv
│   ├── gerar_dados_raw.py                          # Script gerador dos dados sintéticos da frota
│   └── dicionario_de_dados.md                      # Dicionário formal de variáveis e unidades
├── docs/
│   ├── relatorio_qualidade_dados.md                # Relatório detalhado das 9 inconsistências tratadas
│   ├── benchmark_e_gaps.md                         # Tabela de benchmarks estatísticos e ranking
│   ├── diagnostico_regras_vs_ml.md                 # Comparativo detalhado: Regras vs. Machine Learning
│   ├── planejamento_kanban.md                      # Quadro Kanban de evolução das Sprints
│   └── roteiro_video.md                            # Roteiro narrado de até 5 minutos para o YouTube
├── notebooks/
│   └── 02_inteligencia_e_diagnostico_frota.ipynb   # Notebook interativo executável passo a passo
├── src/
│   ├── iot_esp32/
│   │   ├── sketch.ino                              # Código C/C++ da telemetria veicular para o ESP32
│   │   ├── diagram.json                            # Diagrama de ligações para o simulador Wokwi
│   │   ├── libraries.txt                           # Dependências de bibliotecas do Wokwi
│   │   └── gerar_telemetria_amostra.py             # Script de exportação das leituras de telemetria
│   ├── ingestion/
│   │   ├── normalizador.py                         # Ingestão e normalização das fontes heterogêneas
│   │   └── extrator_faturas.py                     # Módulo "Ir Além" de extração OCR de faturas
│   ├── quality/
│   │   └── auditoria_qualidade.py                  # Filtros de consistência e agregação por ativo
│   ├── benchmark/
│   │   └── calculador_benchmark.py                 # Cálculo de medianas, quartis e gaps
│   ├── ml/
│   │   ├── classificador_eficiencia.py             # Pipeline de ML (Exp. A vs B, OOF por veículo e MLP)
│   │   ├── modelo_arvore_decisao.joblib            # Árvore de Decisão serializada
│   │   ├── modelo_random_forest.joblib             # Random Forest serializado
│   │   ├── modelo_rede_neural_mlp.joblib           # Rede neural MLP serializada
│   │   └── scaler_sprint2.joblib                   # Scaler treinado sem vazamento de dados
│   ├── analytics/
│   │   └── gerar_graficos_sprint2.py               # Geração dos 5 gráficos em alta resolução
│   └── app.py                                      # Aplicação executável central (CLI / Serviço)
├── .gitignore                                      # Filtro de arquivos compilados e temporários
├── entrega_sprint2.txt                             # Arquivo de entrega oficial para o Portal do Aluno
└── README.md                                       # Documentação técnica unificada do projeto
```

---

## 10. Instruções de Execução Passo a Passo

### 10.1 Pré-requisitos
- Python 3.10 ou superior;
- Bibliotecas Python: `pandas`, `numpy`, `scikit-learn`, `matplotlib`, `seaborn`, `joblib`;
- Ferramenta `pdftotext` (pacote `poppler-utils` no Linux) ou `pypdf`/`pdfplumber` para leitura dos comprovantes PDF em `data/raw/comprovantes/`.

### 10.2 Execução Rápida em 1 Comando (Modo Automatizado)
Todos os scripts utilizam caminhos relativos ao repositório. Para clonar e reproduzir toda a esteira de ponta a ponta (leitura de PDFs, ingestão, auditoria, cálculo de benchmark por grupo e categoria, treinamento de IA sem vazamento e geração dos 6 gráficos):

```bash
git clone https://github.com/angelosfreddo/challange-semparar-sprint2.git
cd challange-semparar-sprint2

python3 -m venv .venv
source .venv/bin/activate
pip install pandas numpy scikit-learn matplotlib seaborn joblib

python src/app.py --auto
```

### 10.3 Modo Interativo (Menu de Navegação)
Para navegar pelas opções interativamente e inspecionar ativos individuais:

```bash
python src/app.py
```
- **Opção 1:** Executa o pipeline completo;
- **Opção 2:** Inspeciona a ficha técnica e os custos detalhados de um veículo específico (ex: `SP-V03` ou `SP-V14`);
- **Opção 3:** Exibe os benchmarks estatísticos dos 3 grupos homogêneos;
- **Opção 4:** Exibe o ranking geral de ineficiência da frota.

### 10.4 Execução do Jupyter Notebook
Para visualizar os dados em ambiente interativo:
```bash
jupyter notebook notebooks/02_inteligencia_e_diagnostico_frota.ipynb
```

---

## 11. Quadro Kanban e Planejamento para a Sprint 3

Conforme documentado em [`docs/planejamento_kanban.md`](docs/planejamento_kanban.md), a entrega da Sprint 2 encerra a etapa de **Inteligência e Diagnóstico**, pavimentando o caminho para a **Sprint 3 (Recomendações e Economia Financeira)**:

- **Sprint 1 (Concluída):** Concepção da arquitetura, 20 User Stories, 3 personas e modelo de maturidade;
- **Sprint 2 (Concluída - Entrega Atual):** Ingestão multiformato, qualidade de dados, telemetria ESP32, benchmark justo, gaps de ineficiência, modelo de Machine Learning e Rede Neural MLP;
- **Sprint 3 (Próxima Etapa):** Motor de recomendação prescritiva por veículo (treinamento de motoristas, manutenção preventiva programada e rotas eficientes), simulador de ROI dos produtos Sem Parar e projeção da economia em reais (R$/ano) caso a frota alcance a mediana do seu benchmark.

