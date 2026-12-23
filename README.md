# Busca Semântica Local em Documentos

## Contexto

Quando procuramos algo com Ctrl+F, o computador só encontra a palavra
exata que digitamos. Se perguntamos "como proteger minhas senhas" e o
documento fala de "credenciais" e "autenticação em dois fatores", a
busca por palavra não encontra nada — mesmo sendo exatamente o assunto
que procuramos. Uma busca semântica resolve isso: ela entende o tema
da pergunta e devolve os documentos mais parecidos em significado.

## Problema

Dada uma pergunta em linguagem natural e uma pasta de documentos,
devolver os trechos mais relevantes — sem internet, sem chave de API e
sem enviar os documentos para nenhum serviço externo.

## Tecnologias

- **Python 3.12**
- **scikit-learn** — TF-IDF (`TfidfVectorizer`) e similaridade de cosseno
- **NumPy** — ordenação dos resultados por pontuação

## Como usar

```bash
pip install -r requirements.txt
python buscar.py --listar
python buscar.py "como proteger minhas senhas"
python buscar.py "comandos básicos do terminal linux" --top 2
```

Para buscar nos seus próprios documentos, basta trocar os arquivos
`.txt` da pasta `documentos/` — não é preciso mudar o código.

## O que o projeto faz

- Indexa os 7 documentos de exemplo (Python, redes, segurança, Linux,
  análise de dados, Machine Learning e Git/GitHub)
- Transforma cada documento e a pergunta em vetores TF-IDF: cada
  palavra vira um número que diz o quanto ela é importante naquele
  texto (palavras raras e específicas pesam mais; palavras comuns como
  "de", "que" e "para" são ignoradas)
- Mede a **similaridade de cosseno** entre a pergunta e cada documento
  — um valor de 0 a 1; quanto mais perto de 1, mais parecido o assunto
- Devolve os documentos mais relevantes com a pontuação e o trecho
  (a frase) que mais combina com a pergunta
- O título do documento é repetido 3 vezes na indexação, para o
  assunto do arquivo pesar mais que palavras soltas no meio do texto
- Normaliza acentos e minúsculas, para "análise" e "analise" serem
  tratadas como a mesma palavra

## Resultados (testes reais)

| Pergunta | 1º lugar | Similaridade |
|---|---|---|
| como proteger minhas senhas | seguranca.txt | 0,128 |
| comandos básicos do terminal linux | linux.txt | 0,212 |
| o que é machine learning | machine_learning.txt | 0,226 |
| como fazer análise exploratória de dados | analise_dados.txt | 0,194 |
| o que é um endereço IP | redes.txt | 0,215 |
| como subir meu código para o github | git_github.txt | 0,196 |
| o que é phishing | seguranca.txt | 0,073 |

Em 7 de 7 perguntas testadas, o documento correto ficou em 1º lugar.
As pontuações são baixas em valor absoluto (0,07 a 0,23) porque os
documentos são curtos e têm muitas palavras diferentes — o que importa
é a ordem: o documento certo sempre ficou bem acima dos outros.

Limitação honesta: TF-IDF é busca por palavras, não "entendimento"
de verdade. Na pergunta "como analisar dados com python", o 1º lugar
foi python.txt (0,190) e só o 2º foi analise_dados.txt (0,085), porque
a palavra "analisar" aparece no texto de Python. Modelos modernos de
embeddings resolvem isso, mas precisam de internet ou de modelos
baixados — aqui a escolha foi manter tudo local e sem dependências.

## Explicação simples (como funciona)

Imagine que cada documento vira uma lista de palavras com pesos. A
palavra "senha" aparece muito no documento de segurança e quase nunca
nos outros, então ela vale muitos pontos para esse documento. Palavras
que aparecem em todo lugar, como "como" e "que", valem quase zero.

A pergunta vira uma lista igual. Aí o programa compara as duas listas
e calcula um número de 0 a 1 chamado similaridade de cosseno: é como
medir o ângulo entre duas setas — se apontam para o mesmo lado, o
assunto é parecido. O documento com o maior número vence. Depois, o
programa faz a mesma comparação frase por frase dentro do documento
vencedor e devolve a frase mais parecida com a pergunta.

## Minha participação

Projeto desenvolvido por mim, do zero: criação dos 7 documentos de
exemplo sobre temas da área, implementação da indexação TF-IDF com
lista de stop words em português, normalização de acentos, busca por
similaridade de cosseno e extração do melhor trecho de cada documento.
