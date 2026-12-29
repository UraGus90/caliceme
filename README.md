# CaliceMe

Cálculo de armadura de cálice pré-moldado de interface lisa e rugosa (NBR 9062/17).
Versão em Python do programa C# de 2018, refeita a partir do código descompilado
que está em `calice_concreto/`.

## Uso

Dois cliques em `CaliceMe.pyw`, ou `python -m caliceme` nesta pasta. Requer
Python 3.10 ou mais novo, sem bibliotecas externas.

1. Em **Projeto > Configurações**, escolha materiais, fase e interface.
2. Preencha geometria (cm) e cargas características (kN, kNm), em módulo.
3. **CALCULAR** abre o relatório, que pode ser salvo em `.rtf` ou `.txt`.

## Arquivos

- `caliceme/calculo.py`: fórmulas, sem dependência da interface
- `caliceme/relatorio.py`: texto e gravação do relatório
- `caliceme/interface.py`: janelas
- `tests/`: testes (`python -m pytest`). O gabarito tem 600 casos calculados
  pelas classes C# originais compiladas.

## Diferenças para o original

- γc e γs informados valem em todo o cálculo. Antes, 1,4 (concreto) e 1,15
  (armadura mínima do tirante) eram fixos. Com os valores padrão nada muda.
- Armadura não calculada aparece como "NÃO CALCULADA", e não como 0 cm².
- Entradas inválidas são recusadas, e ponto e vírgula valem como decimal.
- O relatório traz alertas para L menor que o embutimento, biela com largura
  negativa, Hsfd ≤ 0 e Nbd < 0.

## Pontos do cálculo a conferir

Mantidos como no original:

- Hsfd usa sempre enb = hp/4 e posição lemb/10 (grande excentricidade), mesmo
  quando enb e d_a são interpolados para outra faixa de Mk/(Nk·hp).
- Hsfd usa o embutimento calculado, e não o L informado.
- A tensão de contato considera pilar quadrado (largura = hp).
- No consolo curto, a largura da biela pode ficar negativa. A verificação
  então não reprova.
- No consolo muito curto, a tensão resistente acima de 0,27(1 - fck/250)fcd
  interrompe o cálculo, em vez de ser limitada a esse valor.
