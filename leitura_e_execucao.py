import csv
import sys
import solver


class ListaCompras:
    def __init__(self):
        self.codigo_clientes = []   # códigos originais dos clientes
        self.nome_produtos = []     # nomes (posição = ID do produto)
        self.codigo_produtos = []   # códigos originais dos produtos (posição = ID)
        self.codigo_prod = {}       # mapa: código do produto -> ID
        self.codigo = {}            # mapa: código do cliente -> ID
        self.clientes = []
        self.compras = []           # compras[i] = IDs dos produtos do cliente i


def leitura(caminho_arquivo: str) -> ListaCompras:
    lista = ListaCompras()
    total = 0
    lixo = 0
    qtd_cliente_unico = 0
    qtd_repetido_nome = 0
    qtd_repetido_produto = 0

    with open(caminho_arquivo, mode="r", encoding="latin-1") as arquivo:
        leitor = csv.reader(arquivo)
        next(leitor, None)  # Descarta o cabecalho inicial

        for linha in leitor:
            if total >= 1600:
                break

            if len(linha) < 4:
                lixo += 1
                continue

            try:
                cod_cliente = linha[1].strip()
                produto = int(linha[2].strip())
                nome_prod = linha[3].strip()
            except ValueError:
                lixo += 1
                continue

            total += 1

            # Controla clientes unicos
            if cod_cliente not in lista.codigo:
                lista.codigo[cod_cliente] = qtd_cliente_unico
                lista.codigo_clientes.append(cod_cliente)
                lista.clientes.append(cod_cliente)
                lista.compras.append([])
                qtd_cliente_unico += 1

            # Controla produtos unicos
            if produto not in lista.codigo_prod:
                lista.codigo_prod[produto] = qtd_repetido_produto
                lista.codigo_produtos.append(produto)
                lista.nome_produtos.append(nome_prod)
                qtd_repetido_produto += 1
                qtd_repetido_nome += 1

            # Adiciona produto na lista de compras do cliente sem duplicar
            pos_cliente = lista.codigo[cod_cliente]
            id_prod = lista.codigo_prod[produto]

            if id_prod not in lista.compras[pos_cliente]:
                lista.compras[pos_cliente].append(id_prod)

    print(f"\nTotal de registros validos lidos: {total}")
    print(f"Total de linhas invalidas: {lixo}")
    print(f"Total de produtos unicos: {qtd_repetido_nome}")
    print(f"Total de clientes unicos: {qtd_cliente_unico}")

    return lista

def atividadeUm(codigo_clientes):
    count = 0
    for i in codigo_clientes:
        print(f"[{count}] elemento: {i}")
        count+=1

def atividadeDois(codigo_cliente):
    for idx, cod_cli in enumerate(codigo_cliente):
        print(f"Cliente {cod_cli} -> Indice {idx}")

def atividadeTres(nome_produtos):
    count = 0
    for i in nome_produtos:
        print(f"[{count}] elemento: {i}")
        count+=1

def atividadeQuatro(codigo_prod):
    for id,cod_prod in enumerate(codigo_prod):
        print(f"Cod produto {cod_prod} -> Indice {id}")

def atividadeCinco(cliente,compras):
    print("\n=== Compras por Cliente (Codigo Original -> Indices Internos dos Produtos) ===")
    for id, itens in enumerate(compras):
        print(f"Cliente {cliente[id]} (Indice {id}) comprou: {itens}")
def main():
    if len(sys.argv) != 2:
        print(f"Uso: python {sys.argv[0]} <dados/dados_venda_cluster_0.csv>")
        return

    lista = leitura(sys.argv[1])

    n_cliente = len(lista.compras)
    n_prod = len(lista.codigo_produtos)
    cliente_alvo = 791
    k = 5

    if n_cliente == 0:
        print("Nenhum cliente carregado.")
        return
    #-----ATIVIDADE 1------
    #atividadeUm(lista.codigo_clientes)
    #atividadeDois(lista.codigo_clientes)
    #atividadeTres(lista.nome_produtos)
    #atividadeQuatro(lista.codigo_prod)
    #atividadeCinco(lista.clientes,lista.compras)

    print("\nDigite uma opcao:")
    print("[1] Similaridade pela transposta (Densa - Atividade 2)")
    print("[2] Similaridade pelo metodo do somatorio (Densa - Atividade 4)")
    print("[3] Similaridade por Matriz Esparsa CSR (Atividade 5)")
    opcao = int(input())

    mais_similar, dist, tempo, mem_densa, mem_csr, econ_compra = solver.similaridade(
        lista.compras, n_cliente, n_prod, cliente_alvo, opcao
    )

    if opcao in (1, 2):
        if opcao == 1:
            titulo = "PRIMEIRO METODO"
        else:
            titulo = "SEGUNDO METODO"

        print(f"\n=== Resultado Etapa 2 (Similaridade) ===")
        print(f"===== {titulo} =======")
        if mais_similar != -1:
            print(f"Cliente consultado: Indice {cliente_alvo} (Codigo: {lista.clientes[cliente_alvo]})")
            print(f"Cliente mais similar: Indice {mais_similar} (Codigo: {lista.clientes[mais_similar]})")
            print(f"Distancia de Jaccard s(i,j): {dist:.4f}")
            print(f"Tempo em segundos: {tempo:.4f}")
            print(f"Memoria Similaridade Densa: {mem_densa:.2f} KB")
    elif opcao == 3:
        print("\n=== Resultado Similaridade (Matriz Esparsa CSR) ===")
        if mais_similar != -1:
            print(f"Cliente consultado: Indice {cliente_alvo} (Codigo: {lista.clientes[cliente_alvo]})")
            print(f"Cliente mais similar: Indice {mais_similar} (Codigo: {lista.clientes[mais_similar]})")
            print(f"Distancia de Jaccard s(i,j): {dist:.4f}")
        print(f"Tempo CSR: {tempo:.6f} s")
        print(f"Memoria Compras: Densa = {mem_densa:.2f} KB | CSR = {mem_csr:.2f} KB | Economia = {econ_compra:.2f}%")

    # Recomendacao (k = 5 para o cliente 791)
    rec = solver.recomendacao(lista.compras, n_cliente, n_prod, cliente_alvo, k)

    print("\n=== Recomendacoes (via Matriz Esparsa CSR) ===")
    print(f"Cliente consultado: Indice {cliente_alvo} (Codigo: {lista.clientes[cliente_alvo]})")
    if not rec:
        print("Nenhum produto para recomendar.")
    for i, (id_prod, valor_r) in enumerate(rec, start=1):
        print(f"{i}) Nome do produto: {lista.nome_produtos[id_prod]} (indice {id_prod}) - R = {valor_r:.4f}")


if __name__ == "__main__":
    main()