""""
Sistema de Gestão de Inventário com Pilhas e Filas 
Tema: Simulação de um sistema de gestão de inventário para uma pequena loja, utilizando 
pilhas e filas para gerenciar a entrada e saída de produtos. 

Objetivo: Desenvolver um programa que simule as operações de um inventário, onde novos 
produtos chegam (fila de entrada) e são processados, e produtos são despachados (pilha de 
saída) ou devolvidos (fila de devolução). 
"""


from collections import deque
from typing import Dict, Optional

# ======================= CLASSE PRODUTO =======================
class Produto:
    """Representa um produto no inventário."""
    def __init__(self, id_produto: int, nome: str, quantidade: int, preco: float):
        self.id = id_produto
        self.nome = nome
        self.quantidade = quantidade
        self.preco = preco

    def __str__(self):
        return f"ID: {self.id} | {self.nome} | Qtd: {self.quantidade} | Preço: €{self.preco:.2f}"

# ======================= CLASSE PILHA =======================
class Pilha:
    """Implementação de uma pilha (LIFO) usando lista Python."""
    def __init__(self):
        self._itens = []

    def push(self, item):
        """Adiciona um item ao topo da pilha."""
        self._itens.append(item)

    def pop(self):
        """Remove e retorna o item do topo da pilha."""
        if self.is_empty():
            raise IndexError("Pilha vazia! Não é possível remover.")
        return self._itens.pop()

    def top(self):
        """Retorna o item do topo sem removê-lo."""
        if self.is_empty():
            raise IndexError("Pilha vazia! Não há topo.")
        return self._itens[-1]

    def is_empty(self) -> bool:
        """Verifica se a pilha está vazia."""
        return len(self._itens) == 0

    def size(self) -> int:
        """Retorna o número de itens na pilha."""
        return len(self._itens)

    def __str__(self):
        return str(self._itens)

# ======================= CLASSE FILA =======================
class Fila:
    """Implementação de uma fila (FIFO) usando collections.deque."""
    def __init__(self):
        self._itens = deque()

    def enqueue(self, item):
        """Adiciona um item ao final da fila."""
        self._itens.append(item)

    def dequeue(self):
        """Remove e retorna o primeiro item da fila."""
        if self.is_empty():
            raise IndexError("Fila vazia! Não é possível remover.")
        return self._itens.popleft()

    def front(self):
        """Retorna o primeiro item da fila sem removê-lo."""
        if self.is_empty():
            raise IndexError("Fila vazia! Não há primeiro elemento.")
        return self._itens[0]

    def is_empty(self) -> bool:
        """Verifica se a fila está vazia."""
        return len(self._itens) == 0

    def size(self) -> int:
        """Retorna o número de itens na fila."""
        return len(self._itens)

    def __str__(self):
        return str(list(self._itens))

# ======================= SISTEMA DE INVENTÁRIO =======================
class SistemaInventario:
    """Gerencia as operações do inventário usando pilhas e filas."""
    def __init__(self):
        # Estruturas de dados conforme especificado
        self.fila_entrada = Fila()          # Produtos a serem processados
        self.inventario_principal: Dict[int, Produto] = {}  # id -> Produto
        self.pilha_despacho = Pilha()       # Produtos prontos para envio
        self.fila_devolucao = Fila()        # Produtos devolvidos a processar

    # -------------------- OPERAÇÕES BÁSICAS --------------------
    def receber_produto(self, id_produto: int, nome: str, quantidade: int, preco: float):
        """Adiciona um novo produto à fila de entrada."""
        if quantidade <= 0 or preco < 0:
            print("Erro: Quantidade deve ser > 0 e preço >= 0.")
            return
        produto = Produto(id_produto, nome, quantidade, preco)
        self.fila_entrada.enqueue(produto)
        print(f"Produto '{nome}' (ID {id_produto}) adicionado à fila de entrada.")

    def processar_entrada(self):
        """Move um produto da fila de entrada para o inventário principal."""
        if self.fila_entrada.is_empty():
            print("Aviso: Fila de entrada vazia. Nada a processar.")
            return

        produto_entrada = self.fila_entrada.dequeue()
        id_prod = produto_entrada.id

        if id_prod in self.inventario_principal:
            # Produto já existe: atualiza quantidade
            existente = self.inventario_principal[id_prod]
            existente.quantidade += produto_entrada.quantidade
            print(f"Quantidade do produto ID {id_prod} atualizada. "
                  f"Nova quantidade: {existente.quantidade}.")
        else:
            # Novo produto
            self.inventario_principal[id_prod] = produto_entrada
            print(f"Produto ID {id_prod} ('{produto_entrada.nome}') adicionado ao inventário.")

    def despachar_pedido(self, id_produto: int, quantidade: int):
        """
        Remove uma quantidade de um produto do inventário principal
        e coloca na pilha de despacho.
        """
        if id_produto not in self.inventario_principal:
            print(f"Erro: Produto ID {id_produto} não encontrado no inventário.")
            return

        produto = self.inventario_principal[id_produto]
        if produto.quantidade < quantidade:
            print(f"Erro: Quantidade insuficiente. Disponível: {produto.quantidade}, solicitado: {quantidade}.")
            return

        if quantidade <= 0:
            print("Erro: A quantidade a despachar deve ser positiva.")
            return

        # Reduz a quantidade no inventário
        produto.quantidade -= quantidade

        # Cria um "registro" de despacho: poderia ser um objeto simplificado
        # Para manter a informação, criamos um Produto cópia com a quantidade despachada
        item_despacho = Produto(produto.id, produto.nome, quantidade, produto.preco)
        self.pilha_despacho.push(item_despacho)

        print(f"Despachado: {quantidade} unidade(s) do produto ID {id_produto} ('{produto.nome}').")

        # Se a quantidade no inventário chegar a zero, podemos manter ou remover.
        # Optei por manter com quantidade zero para histórico; se preferir remover:
        if produto.quantidade == 0:
            # Descomente a linha abaixo para remover o produto quando zerar
            # del self.inventario_principal[id_produto]
            pass

    def devolver_produto(self, id_produto: int, nome: str, quantidade: int, preco: float):
        """Adiciona um produto à fila de devolução."""
        if quantidade <= 0:
            print("Erro: Quantidade para devolução deve ser positiva.")
            return
        produto_dev = Produto(id_produto, nome, quantidade, preco)
        self.fila_devolucao.enqueue(produto_dev)
        print(f"Produto ID {id_produto} ('{nome}') adicionado à fila de devolução.")

    def processar_devolucao(self):
        """Move um produto da fila de devolução de volta ao inventário principal."""
        if self.fila_devolucao.is_empty():
            print("Aviso: Fila de devolução vazia. Nada a processar.")
            return

        produto_dev = self.fila_devolucao.dequeue()
        id_prod = produto_dev.id

        if id_prod in self.inventario_principal:
            # Atualiza quantidade do existente
            self.inventario_principal[id_prod].quantidade += produto_dev.quantidade
            print(f"Devolução processada. Produto ID {id_prod} agora com "
                  f"{self.inventario_principal[id_prod].quantidade} unidades.")
        else:
            # Se não existir, recadastra o produto (pode acontecer se foi removido)
            self.inventario_principal[id_prod] = produto_dev
            print(f"Produto ID {id_prod} ('{produto_dev.nome}') reinserido no inventário via devolução.")

    def consultar_inventario(self):
        """Exibe o estado atual do inventário principal."""
        if not self.inventario_principal:
            print("Inventário vazio.")
        else:
            print("\n--- INVENTÁRIO ATUAL ---")
            for prod in self.inventario_principal.values():
                print(prod)
            print("-------------------------\n")

    def consultar_filas_pilhas(self):
        """Exibe informações sobre as estruturas auxiliares (para debug/demonstração)."""
        print("\n--- ESTADO DAS ESTRUTURAS ---")
        print(f"Fila de Entrada: {self.fila_entrada.size()} itens")
        print(f"Pilha de Despacho: {self.pilha_despacho.size()} itens")
        print(f"Fila de Devolução: {self.fila_devolucao.size()} itens")
        print("-------------------------------\n")

# ======================= INTERFACE DE MENU =======================
def exibir_menu():
    """Exibe as opções do menu interativo."""
    print("\n" + "="*50)
    print("SISTEMA DE GESTÃO DE INVENTÁRIO".center(50))
    print("="*50)
    print("1. Receber produto (adicionar à fila de entrada)")
    print("2. Processar entrada (mover da fila para inventário)")
    print("3. Despachar pedido")
    print("4. Devolver produto (adicionar à fila de devolução)")
    print("5. Processar devolução (mover da fila para inventário)")
    print("6. Consultar inventário")
    print("7. Consultar estado das filas/pilha")
    print("0. Sair")
    print("-"*50)

def main():
    sistema = SistemaInventario()

    # Dados iniciais para facilitar testes (opcional)
    # Adiciona alguns produtos diretamente no inventário para demonstração
    sistema.inventario_principal[101] = Produto(101, "Teclado Mecânico", 10, 79.99)
    sistema.inventario_principal[102] = Produto(102, "Mouse Óptico", 25, 29.50)
    sistema.inventario_principal[103] = Produto(103, "Monitor 24''", 5, 189.90)

    while True:
        exibir_menu()
        opcao = input("Escolha uma opção: ").strip()

        if opcao == "0":
            print("Encerrando o sistema. Obrigado!")
            break

        elif opcao == "1":
            print("\n--- RECEBER PRODUTO ---")
            try:
                id_prod = int(input("ID do produto: "))
                nome = input("Nome do produto: ").strip()
                quantidade = int(input("Quantidade: "))
                preco = float(input("Preço unitário (Kz): "))
                sistema.receber_produto(id_prod, nome, quantidade, preco)
            except ValueError:
                print("Erro: Entrada inválida. Certifique-se de digitar números corretos.")

        elif opcao == "2":
            print("\n--- PROCESSAR ENTRADA ---")
            sistema.processar_entrada()

        elif opcao == "3":
            print("\n--- DESPACHAR PEDIDO ---")
            try:
                id_prod = int(input("ID do produto a despachar: "))
                quantidade = int(input("Quantidade a despachar: "))
                sistema.despachar_pedido(id_prod, quantidade)
            except ValueError:
                print("Erro: Entrada inválida. Digite números inteiros.")

        elif opcao == "4":
            print("\n--- DEVOLVER PRODUTO ---")
            try:
                id_prod = int(input("ID do produto devolvido: "))
                nome = input("Nome do produto: ").strip()
                quantidade = int(input("Quantidade devolvida: "))
                preco = float(input("Preço unitário (Kz) na devolução: "))
                sistema.devolver_produto(id_prod, nome, quantidade, preco)
            except ValueError:
                print("Erro: Entrada inválida.")

        elif opcao == "5":
            print("\n--- PROCESSAR DEVOLUÇÃO ---")
            sistema.processar_devolucao()

        elif opcao == "6":
            sistema.consultar_inventario()

        elif opcao == "7":
            sistema.consultar_filas_pilhas()

        else:
            print("Opção inválida! Tente novamente.")

if __name__ == "__main__":
    main()