# CaliceMe

Cálculo de armadura de cálice pré-moldado com colarinho, de interface lisa ou
rugosa, segundo a NBR 9062:2017. É a versão em Python do programa C# de 2018,
cujo código descompilado está em `calice_concreto/`.

## Uso

Quem não tem Python usa o `CaliceMe.exe`. Para rodar pelo código (Python 3.10+):

```
python -m pip install -r requirements.txt
python -m caliceme
```

Medidas em cm, forças em kN e momento em kNm, com valores característicos em
módulo. Todas as ações são majoradas por γf = 1,4. Se a força axial for
favorável, calcule também a combinação com Nk mínimo.

Para gerar o executável em `dist/`, rode `build.ps1` no PowerShell.

## Licença

Copyright © 2018-2026 Gustavo Guimarães Cruz

O CaliceMe é software livre: você pode redistribuí-lo e modificá-lo nos termos
da GNU General Public License, versão 3, publicada pela Free Software
Foundation. Ele é distribuído na expectativa de ser útil, mas SEM NENHUMA
GARANTIA, nem mesmo a garantia implícita de comercialização ou de adequação a
um fim específico. Veja o arquivo [LICENSE](LICENSE).

A licença vale também para o código C# de 2018 em `calice_concreto/`. Ela não
alcança os relatórios e desenhos que você gera com o programa. As bibliotecas
do executável têm licenças próprias, em
[LICENCAS-TERCEIROS.txt](LICENCAS-TERCEIROS.txt).

## Arquivos

- `caliceme/calculo.py`: fórmulas e verificações, com o item da norma ao lado
- `caliceme/detalhamento.py`: escolha e posição das barras
- `caliceme/dxf.py`: desenho do detalhamento
- `caliceme/relatorio.py`: texto e gravação do relatório
- `caliceme/interface.py`, `desenho.py`, `tema.py`: janela, desenhos e cores
- `tests/`: `python -m pytest`. `gabarito_csharp.txt` tem 600 casos calculados
  pelas classes C# originais compiladas

## O que mudou em relação ao cálculo de 2018

| Assunto | Antes | Agora | Item |
|---|---|---|---|
| Hsfd fora da grande excentricidade | enb = h/4 e a = Lemb/10 sempre | enb, a e μ interpolados | 7.7.3.3 e 7.7.3.4 |
| Embutimento | L informado não era comparado | L + h2 usado no cálculo e comparado ao mínimo, com piso de 40 cm | 7.7.2 |
| γn | 1,1 ou 1,2 pela "fase", só no consolo | pelo sistema estrutural, também em As,hp e no contato | 7.7.1.2 e 7.3.1.1 |
| Tensão de contato | fck do cálice e pilar quadrado | menor fcd dos três concretos e largura real do pilar | 7.7.3.6 |
| Armadura de suspensão | 0,5 Nbd / fyd | α Nd / fyd | 7.7.3.7 |
| Biela do consolo curto | largura podia ser negativa, limite fcd | faixa de 0,2 Lemb, limite 0,85 fcd | Figura 27 e 7.3.4.1 |
| Consolo muito curto | parava se τwu passasse do teto | τwu limitado ao teto, τ calculada com d | 7.3.4.2 |
| Junta com a fundação | μ de 1,4 ou 1,0 | 1,4, 1,0 ou 0,6 | 7.3.5.4 |
| Costura | mínimo em parte dos casos | mínimo de 0,15b cm²/m sempre | 7.3.6 |
| Aço | fyd sem teto | fyd ≤ 435 MPa, CA-60 reprovado no tirante | 7.3.6 e 7.3.3.10 |
| Mínimos e detalhes | não verificados | 0,25C por parede, C ≥ 15 cm, bitola, posição do tirante | 7.7.5 e 7.3.3 |

## Interpretações adotadas

A norma deixa margem nestes pontos:

- A interpolação de 7.7.3.4 é feita em enb, a e μ, e não no Hsfd final.
- A equação de Hsfd foi reescrita, pelo equilíbrio do pilar, para enb e a
  quaisquer. Na grande excentricidade ela é a da norma.
- As paredes longitudinais são tratadas como consolos (7.3) com a carga a
  0,1 Lemb do topo. A biela nasce na faixa de 0,2 Lemb, com carga indireta.
- Hd/Fd = 0,8 no tirante vem do programa original e corresponde a junta a seco
  (7.3.9). A Figura 27 não mostra essa força. O valor é editável.
- Os mínimos de 7.7.5.7 são aplicados a cada parede.
- Os cobrimentos por classe são os do programa original. Não foram conferidos
  com a NBR 6118.

## Detalhamento em DXF

O botão **Gerar DXF** só fica ativo quando todas as verificações são atendidas.
O arquivo está em cm e traz formas, armação em planta e nas paredes, dobramento,
lista de aço e notas. Critérios do arranjo, que são escolhas do programa:

- Tirante em alças (U invertido) nos quatro cantos, com a bitola informada. Se o
  centro das barras ficar além do d' informado, o programa propõe corrigir d' e
  recalcular.
- Estribos fechados em cada parede, cruzados nos cantos. Os principais (As,hp)
  ficam no terço superior do embutimento e os demais (As,hs) a até 20 cm.
- Verticais secundárias a até 10 cm nas duas faces, com bitola de até C/15.
- Ancoragem reta na fundação pela NBR 6118, com o fck do cálice.
- A fundação é esquemática e precisa de projeto próprio.

## Fora do escopo

Interface com chaves de cisalhamento, pilar tracionado, pressões na parede
posterior quando h2 < 0,1 Lemb, a/d > 1, punção e flexão da fundação,
ancoragens, fissuração e situações transitórias.
