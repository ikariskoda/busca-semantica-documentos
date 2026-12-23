# Busca semântica em documentos, sem sair do terminal

O Ctrl+F só acha a palavra exata que você digitou. Se você pergunta "como proteger
minhas senhas" e o documento fala de "credenciais" e "autenticação em dois fatores",
a busca por palavra não encontra nada, mesmo sendo exatamente o assunto que você
procura. Este projeto resolve isso: ele entende o tema da pergunta e devolve os
documentos mais parecidos em significado, com o trecho que mais combina.

Tudo roda local, sem internet, sem chave de API e sem mandar seus documentos para
serviço nenhum.

## Como rodar

```bash
git clone https://github.com/ikariskoda/busca-semantica-documentos.git
cd busca-semantica-documentos
python -m venv .venv
source .venv/bin/activate   # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Depois disso, três jeitos de perguntar:

```bash
# uma pergunta só
python buscar.py "como proteger minhas senhas"

# várias perguntas em sequência, até dar Enter vazio
python buscar.py

# saída em JSON, para usar o resultado em outro programa
python buscar.py --json "o que é phishing"
```

Outras opções:

```bash
python buscar.py --listar                        # mostra os documentos indexados
python buscar.py "comandos básicos de linux" --top 2   # devolve só os 2 melhores
```

## O que ele faz

Os 7 documentos de exemplo cobrem Python, redes, segurança, Linux, análise de dados,
Machine Learning e Git/GitHub. Cada pergunta vira um vetor TF-IDF e o programa mede
a similaridade de cosseno entre a pergunta e cada documento, um valor de 0 a 1. O
documento com o maior número vence, e o programa ainda devolve a frase dele que mais
combina com a pergunta.

Alguns detalhes de como a busca é montada:

- palavras comuns em português (de, que, para, como) são ignoradas, porque não
  ajudam a distinguir um assunto do outro;
- palavras raras e específicas pesam mais que palavras que aparecem em todo lugar;
- o título do arquivo é repetido 3 vezes na indexação, para o assunto pesar mais
  que palavras soltas no meio do texto;
- acentos e maiúsculas são normalizados, então "análise" e "analise" contam como a
  mesma palavra.

## Seus próprios documentos

Para buscar nos seus arquivos, basta colocar eles na pasta `documentos/`. Vale
`.txt` e `.md`. No caso do Markdown, a sintaxe (`#`, `*`, crases, links) é retirada
antes da indexação, para não poluir a busca. Cada arquivo vira um documento
pesquisável e o nome do arquivo vira o título. Não precisa mudar nada no código.

## Resultados

Perguntas testadas contra os 7 documentos de exemplo. Em todas, o documento certo
ficou em primeiro lugar:

| Pergunta | 1º lugar | Similaridade |
|---|---|---|
| como proteger minhas senhas | seguranca.txt | 0,128 |
| comandos básicos do terminal linux | linux.txt | 0,212 |
| o que é machine learning | machine_learning.txt | 0,226 |
| como fazer análise exploratória de dados | analise_dados.txt | 0,194 |
| o que é um endereço IP | redes.txt | 0,215 |
| como subir meu código para o github | git_github.txt | 0,196 |
| o que é phishing | seguranca.txt | 0,073 |

As pontuações são baixas em valor absoluto (0,07 a 0,23) porque os documentos são
curtos e têm muitas palavras diferentes. O que importa é a ordem: o documento certo
sempre ficou bem acima dos outros.

Um exemplo da saída em JSON:

```json
{
  "pergunta": "o que é phishing",
  "resultados": [
    {
      "titulo": "seguranca",
      "arquivo": "seguranca.txt",
      "score": 0.0734,
      "trecho": "Entre os ataques mais comuns estão o phishing, e-mail falso que tenta roubar credenciais..."
    }
  ]
}
```

## Como funciona por dentro

Cada documento vira uma lista de palavras com pesos. A palavra "senha" aparece muito
no documento de segurança e quase nunca nos outros, então ela vale muitos pontos
para esse documento. Palavras que aparecem em todo lugar valem quase zero. A pergunta
vira uma lista igual, e a similaridade de cosseno mede o ângulo entre as duas: se
apontam para o mesmo lado, o assunto é parecido. Depois o programa repete a
comparação frase por frase dentro do documento vencedor e devolve a frase mais
parecida com a pergunta.

## Limitações

TF-IDF é busca por palavras, não entendimento de verdade. Na pergunta "como analisar
dados com python", o primeiro lugar foi python.txt (0,190) e só o segundo foi
analise_dados.txt (0,085), porque a palavra "analisar" aparece no texto de Python.
Modelos modernos de embeddings resolvem isso, mas precisam de internet ou de modelos
baixados. Aqui a escolha foi manter tudo local e sem dependências pesadas.

## Estrutura

```
busca-semantica-documentos/
├── buscar.py            # CLI: indexa os documentos, busca e mostra os trechos
├── documentos/          # 7 documentos de exemplo (.txt)
├── requirements.txt     # scikit-learn e numpy
└── README.md            # este arquivo
```

## Tecnologias

Python 3.12, scikit-learn (`TfidfVectorizer`) e NumPy.

## Autor

**Erik Luan Rodrigues Florêncio**, estudante de Ciência da Computação (UFCG) e de
Análise e Desenvolvimento de Sistemas (IF Goiano EaD). Projeto de portfólio em
Python e processamento de linguagem natural.
