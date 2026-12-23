"""Busca semântica local em documentos de texto (TF-IDF + similaridade de cosseno).

Diferente de uma busca por palavra exata (Ctrl+F), a busca semântica
entende o sentido: ela transforma cada documento e a pergunta em
vetores de palavras importantes (TF-IDF) e mede o ângulo entre eles
(similaridade de cosseno). Documentos que falam do mesmo assunto da
pergunta — mesmo sem repetir as mesmas palavras — ficam no topo.

Tudo roda localmente, sem internet e sem chave de API.

Uso:
    python buscar.py "como proteger minhas senhas"
    python buscar.py "comandos básicos de linux" --top 2
    python buscar.py --listar
"""

import argparse
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

PASTA_DOCS = Path(__file__).parent / "documentos"

# Palavras muito comuns em português que não ajudam a distinguir assuntos.
# A lista já está sem acentos, porque o normalizador tira os acentos
# dos textos antes da comparação.
STOP_WORDS_PT = [
    "a", "ao", "aos", "ainda", "algo", "algum", "alguma", "alguns", "algumas",
    "ambos", "antes", "apenas", "apos", "as", "assim", "ate", "atraves", "cada",
    "como", "com", "contra", "da", "das", "de", "dele", "dela", "deles", "delas",
    "dentro", "depois", "desde", "dessa", "desse", "desta", "deste", "do", "dos",
    "e", "ela", "ele", "eles", "elas", "em", "entre", "era", "eram", "essa",
    "esse", "esta", "este", "eu", "foi", "foram", "ha", "isso", "isto", "ja",
    "lhe", "lhes", "mais", "mas", "me", "meu", "minha", "muito", "na", "nas",
    "nem", "no", "nos", "nossa", "nosso", "num", "numa", "o", "os", "ou", "para",
    "pela", "pelo", "por", "porque", "qual", "quando", "que", "quem", "se", "sem",
    "ser", "seu", "sua", "sob", "sobre", "so", "tambem", "te", "tem", "tem",
    "todo", "todos", "tu", "um", "uma", "uns", "umas", "voce", "voces", "ja",
    "e", "sao", "esta", "estao", "estava", "estavam", "sera", "seria", "sou",
    "somos", "era", "fui", "vai", "vao", "pode", "podem", "deve", "devem",
]


def normalizar(texto):
    """Minúsculas e sem acentos, para 'análise' e 'analise' virarem a mesma palavra."""
    texto = texto.lower()
    texto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in texto if not unicodedata.combining(c))


def carregar_documentos(pasta=PASTA_DOCS):
    docs = []
    for caminho in sorted(pasta.glob("*.txt")):
        texto = caminho.read_text(encoding="utf-8")
        docs.append({"arquivo": caminho.name, "titulo": caminho.stem, "texto": texto})
    return docs


def melhor_trecho(texto, pergunta_tokens, vetorizador, limite=400):
    """Devolve a frase do documento mais parecida com a pergunta."""
    frases = [f.strip() for f in re.split(r"(?<=[.!?])\s+", texto) if len(f.strip()) > 20]
    if not frases:
        return texto[:limite]
    vetores = vetorizador.transform(frases)
    vetor_pergunta = vetorizador.transform([" ".join(pergunta_tokens)])
    scores = cosine_similarity(vetor_pergunta, vetores)[0]
    melhor = frases[int(np.argmax(scores))]
    return melhor[:limite]


def buscar(pergunta, docs, top=3):
    # O título do documento é repetido 3x: o assunto do arquivo passa a
    # pesar mais que palavras soltas no meio do texto.
    textos = [
        (d["titulo"].replace("_", " ") + " ") * 3 + d["texto"] for d in docs
    ]
    vetorizador = TfidfVectorizer(
        stop_words=STOP_WORDS_PT,
        ngram_range=(1, 2),
        sublinear_tf=True,
        preprocessor=normalizar,
    )
    matriz = vetorizador.fit_transform(textos)
    vetor_pergunta = vetorizador.transform([pergunta])
    scores = cosine_similarity(vetor_pergunta, matriz)[0]
    ordem = np.argsort(scores)[::-1][:top]
    pergunta_tokens = normalizar(pergunta).split()
    resultados = []
    for i in ordem:
        doc = docs[i]
        trecho = melhor_trecho(doc["texto"], pergunta_tokens, vetorizador)
        resultados.append(
            {"titulo": doc["titulo"], "arquivo": doc["arquivo"],
             "score": float(scores[i]), "trecho": trecho}
        )
    return resultados


def main():
    parser = argparse.ArgumentParser(description="Busca semântica em documentos locais")
    parser.add_argument("pergunta", nargs="?", help="Pergunta em linguagem natural")
    parser.add_argument("--top", type=int, default=3, help="Quantos resultados mostrar")
    parser.add_argument("--listar", action="store_true", help="Lista os documentos indexados")
    args = parser.parse_args()

    docs = carregar_documentos()
    if not docs:
        print("Nenhum documento encontrado em documentos/.")
        sys.exit(1)

    if args.listar:
        print(f"{len(docs)} documentos indexados:")
        for d in docs:
            print(f"  - {d['arquivo']}")
        return

    if not args.pergunta:
        parser.print_help()
        sys.exit(1)

    resultados = buscar(args.pergunta, docs, top=args.top)
    print(f'Pergunta: "{args.pergunta}"\n')
    for i, r in enumerate(resultados, 1):
        print(f"{i}. {r['titulo']}  (similaridade: {r['score']:.3f})")
        print(f"   Arquivo: {r['arquivo']}")
        print(f"   Trecho: {r['trecho']}")
        print()


if __name__ == "__main__":
    main()
