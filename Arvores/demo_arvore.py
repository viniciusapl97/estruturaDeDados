import bisect
from collections import deque

# =====================================================================
# 🏢 ÁRVORE B (Dados distribuídos em todos os níveis)
# =====================================================================
class NodoB:
    def __init__(self, folha=False):
        self.folha = folha
        self.chaves = []  # Lista de inteiros
        self.filhos = []  # Lista de objetos NodoB

class ArvoreB:
    def __init__(self, t=2):
        self.raiz = NodoB(folha=True)
        self.t = t  # Grau mínimo

    def inserir(self, chave):
        raiz = self.raiz
        # Se a raiz estiver cheia, a árvore cresce em altura
        if len(raiz.chaves) == (2 * self.t) - 1:
            nova_raiz = NodoB(folha=False)
            nova_raiz.filhos.append(raiz)
            self._dividir(nova_raiz, 0)
            self.raiz = nova_raiz
        self._inserir_nao_cheio(self.raiz, chave)

    def _dividir(self, pai, idx_filho):
        t = self.t
        filho = pai.filhos[idx_filho]
        novo_irmao = NodoB(folha=filho.folha)

        # Promove a chave do meio para o pai
        pai.chaves.insert(idx_filho, filho.chaves[t - 1])
        pai.filhos.insert(idx_filho + 1, novo_irmao)

        # Divide as chaves e filhos entre os irmãos usando fatiamento (slice)
        novo_irmao.chaves = filho.chaves[t:]
        filho.chaves = filho.chaves[:t - 1]

        if not filho.folha:
            novo_irmao.filhos = filho.filhos[t:]
            filho.filhos = filho.filhos[:t]

    def _inserir_nao_cheio(self, nodo, chave):
        # Encontra a posição correta de inserção de forma instantânea e didática
        idx = bisect.bisect_right(nodo.chaves, chave)

        if nodo.folha:
            nodo.chaves.insert(idx, chave)
        else:
            # Se o filho onde a chave deve descer estiver cheio, divide antes de entrar
            if len(nodo.filhos[idx].chaves) == (2 * self.t) - 1:
                self._dividir(nodo, idx)
                if chave > nodo.chaves[idx]:
                    idx += 1
            self._inserir_nao_cheio(nodo.filhos[idx], chave)

    def remover(self, chave):
        self._remover_recursivo(self.raiz, chave)
        # Se a raiz ficou vazia após fusões, o filho vira a nova raiz
        if len(self.raiz.chaves) == 0 and not self.raiz.folha:
            self.raiz = self.raiz.filhos[0]

    def _remover_recursivo(self, nodo, chave):
        idx = bisect.bisect_left(nodo.chaves, chave)
        chave_encontrada = idx < len(nodo.chaves) and nodo.chaves[idx] == chave

        if nodo.folha:
            if chave_encontrada:
                nodo.chaves.pop(idx)
            return

        if chave_encontrada:
            # Se está em nó interno, substitui pelo maior elemento da subárvore esquerda
            predecessor = self._obter_maximo(nodo.filhos[idx])
            nodo.chaves[idx] = predecessor
            self._remover_recursivo(nodo.filhos[idx], predecessor)
            self._balancear_filho(nodo, idx)
        else:
            self._remover_recursivo(nodo.filhos[idx], chave)
            self._balancear_filho(nodo, idx)

    def _obter_maximo(self, nodo):
        while not nodo.folha:
            nodo = nodo.filhos[-1]
        return nodo.chaves[-1]

    def _balancear_filho(self, pai, idx):
        t = self.t
        filho = pai.filhos[idx]
        if len(filho.chaves) >= t - 1:
            return  # Filho está estável

        # Caso 1: Emprestar do irmão direito
        if idx < len(pai.filhos) - 1 and len(pai.filhos[idx + 1].chaves) >= t:
            dir = pai.filhos[idx + 1]
            filho.chaves.append(pai.chaves[idx])
            pai.chaves[idx] = dir.chaves.pop(0)
            if not dir.folha:
                filho.filhos.append(dir.filhos.pop(0))
        # Caso 2: Emprestar do irmão esquerdo
        elif idx > 0 and len(pai.filhos[idx - 1].chaves) >= t:
            esq = pai.filhos[idx - 1]
            filho.chaves.insert(0, pai.chaves[idx - 1])
            pai.chaves[idx - 1] = esq.chaves.pop()
            if not esq.folha:
                filho.filhos.insert(0, esq.filhos.pop())
        # Caso 3: Fusão (Merge)
        else:
            if idx < len(pai.filhos) - 1:
                self._fundir_irmaos(pai, idx)
            else:
                self._fundir_irmaos(pai, idx - 1)

    def _fundir_irmaos(self, pai, idx):
        esq = pai.filhos[idx]
        dir = pai.filhos[idx + 1]
        # Puxa a chave do pai para o irmão da esquerda e une os dados
        esq.chaves.append(pai.chaves.pop(idx))
        esq.chaves.extend(dir.chaves)
        esq.filhos.extend(dir.filhos)
        pai.filhos.pop(idx + 1)

    def exibir(self):
        print("\n 🌳 ESTRUTURA DA ÁRVORE B")
        fila = deque([(self.raiz, 0)])
        nv_atual = -1
        while fila:
            nodo, nv = fila.popleft()
            if nv != nv_atual:
                nv_atual = nv
                print(f"\n [Nível {nv}]: ", end="")
            print(f"{nodo.chaves}", end=" ")
            for f in nodo.filhos:
                fila.append((f, nv + 1))
        print("\n" + "-"*50)


# =====================================================================
# 🏬 ÁRVORE B+ (Elementos REAIS apenas nas folhas. Topo são índices)
# =====================================================================
class NodoBP:
    def __init__(self, folha=False):
        self.folha = folha
        self.chaves = []
        self.filhos = []
        self.proximo = None  # Ponteiro para a lista encadeada lateral

class ArvoreBPlus:
    def __init__(self, t=2):
        self.raiz = NodoBP(folha=True)
        self.t = t

    def inserir(self, chave):
        raiz = self.raiz
        if len(raiz.chaves) == (2 * self.t) - 1:
            nova_raiz = NodoBP(folha=False)
            nova_raiz.filhos.append(raiz)
            self._dividir(nova_raiz, 0)
            self.raiz = nova_raiz
        self._inserir_nao_cheio(self.raiz, chave)

    def _dividir(self, pai, idx_filho):
        t = self.t
        filho = pai.filhos[idx_filho]
        novo_irmao = NodoBP(folha=filho.folha)
        pai.filhos.insert(idx_filho + 1, novo_irmao)

        if filho.folha:
            # REGRA DA B+: A cópia da chave sobre para o pai, mas PERMANECE na folha
            novo_irmao.chaves = filho.chaves[t:]
            filho.chaves = filho.chaves[:t]
            pai.chaves.insert(idx_filho, novo_irmao.chaves[0])
            # Mantém a corda da lista encadeada amarrada de lado
            novo_irmao.proximo = filho.proximo
            filho.proximo = novo_irmao
        else:
            # Comportamento padrão de nó interno igual ao da Árvore B
            pai.chaves.insert(idx_filho, filho.chaves[t - 1])
            novo_irmao.chaves = filho.chaves[t:]
            filho.chaves = filho.chaves[:t - 1]
            novo_irmao.filhos = filho.filhos[t:]
            filho.filhos = filho.filhos[:t]

    def _inserir_nao_cheio(self, nodo, chave):
        idx = bisect.bisect_right(nodo.chaves, chave)
        if nodo.folha:
            nodo.chaves.insert(idx, chave)
        else:
            if len(nodo.filhos[idx].chaves) == (2 * self.t) - 1:
                self._dividir(nodo, idx)
                if chave >= nodo.chaves[idx]:
                    idx += 1
            self._inserir_nao_cheio(nodo.filhos[idx], chave)

    def remover(self, chave):
        self._remover_recursivo(self.raiz, chave)
        if len(self.raiz.chaves) == 0 and not self.raiz.folha:
            self.raiz = self.raiz.filhos[0]

    def _remover_recursivo(self, nodo, chave):
        if nodo.folha:
            if chave in nodo.chaves:
                nodo.chaves.remove(chave)
            return

        # Encontra o caminho navegando pelas barreiras de sinalização
        idx = bisect.bisect_right(nodo.chaves, chave)
        self._remover_recursivo(nodo.filhos[idx], chave)
        self._balancear_filho(nodo, idx)

    def _balancear_filho(self, pai, idx):
        t = self.t
        filho = pai.filhos[idx]
        if len(filho.chaves) >= t - 1:
            return

        # Caso 1: Emprestar do irmão direito
        if idx < len(pai.filhos) - 1 and len(pai.filhos[idx + 1].chaves) >= t:
            dir = pai.filhos[idx + 1]
            if filho.folha:
                filho.chaves.append(dir.chaves.pop(0))
                pai.chaves[idx] = dir.chaves[0]  # Atualiza o índice pai com a cópia real
            else:
                filho.chaves.append(pai.chaves[idx])
                pai.chaves[idx] = dir.chaves.pop(0)
                filho.filhos.append(dir.filhos.pop(0))
        # Caso 2: Emprestar do irmão esquerdo
        elif idx > 0 and len(pai.filhos[idx - 1].chaves) >= t:
            esq = pai.filhos[idx - 1]
            if filho.folha:
                filho.chaves.insert(0, esq.chaves.pop())
                pai.chaves[idx - 1] = filho.chaves[0]
            else:
                filho.chaves.insert(0, pai.chaves[idx - 1])
                pai.chaves[idx - 1] = esq.chaves.pop()
                filho.filhos.insert(0, esq.filhos.pop())
        # Caso 3: Fusão (Merge)
        else:
            if idx < len(pai.filhos) - 1:
                self._fundir_irmaos(pai, idx)
            else:
                self._fundir_irmaos(pai, idx - 1)

    def _fundir_irmaos(self, pai, idx):
        esq = pai.filhos[idx]
        dir = pai.filhos[idx + 1]
        if esq.folha:
            esq.chaves.extend(dir.chaves)
            esq.proximo = dir.proximo  # Ajusta a corda pulando o nó deletado
        else:
            esq.chaves.append(pai.chaves[idx])
            esq.chaves.extend(dir.chaves)
            esq.filhos.extend(dir.filhos)
        pai.chaves.pop(idx)
        pai.filhos.pop(idx + 1)

    def exibir(self):
        print("\n 🏬 ESTRUTURA DA ÁRVORE B+")
        fila = deque([(self.raiz, 0)])
        nv_atual = -1
        while fila:
            nodo, nv = fila.popleft()
            if nv != nv_atual:
                nv_atual = nv
                print(f"\n [Nível {nv}]: ", end="")
            prefixo = "🍃" if nodo.folha else "🛑"
            print(f"{prefixo}{nodo.chaves}", end=" ")
            for f in nodo.filhos:
                fila.append((f, nv + 1))

        # Exibição do encadeamento das folhas (O diferencial didático da B+)
        print("\n\n ⛓️  Cadeia de Folhas Encadeadas (Sequencial):")
        ponteiro_folha = self.raiz
        while not ponteiro_folha.folha:
            ponteiro_folha = ponteiro_folha.filhos[0]
        
        elementos_linha = []
        while ponteiro_folha:
            elementos_linha.append(str(ponteiro_folha.chaves))
            ponteiro_folha = ponteiro_folha.proximo
        print("  " + " ➔ ".join(elementos_linha))
        print("-" * 50)


# =====================================================================
# 🎮 INTERFACE E ORQUESTRAÇÃO
# =====================================================================
def menu():
    ab = ArvoreB(t=2)
    abp = ArvoreBPlus(t=2)

    while True:
        print("\n  [1] Inserir Chave | [2] Remover Chave | [3] Ver Árvores | [4] Exemplo Pronto | [0] Sair")
        opcao = input("  Escolha uma opção: ").strip()

        if opcao == "1":
            try:
                ch = int(input("  Digite o número: "))
                ab.inserir(ch)
                abp.inserir(ch)
                ab.exibir()
                abp.exibir()
            except ValueError:
                print("  Digite um número inteiro válido.")
        elif opcao == "2":
            try:
                ch = int(input("  Digite a chave para remover: "))
                ab.remover(ch)
                abp.remover(ch)
                ab.exibir()
                abp.exibir()
            except ValueError:
                print("  Chave inválida.")
        elif opcao == "3":
            ab.exibir()
            abp.exibir()
        elif opcao == "4":
            ab = ArvoreB(t=2)
            abp = ArvoreBPlus(t=2)
            for v in [10, 20, 30, 40, 50, 60, 70]:
                ab.inserir(v)
                abp.inserir(v)
            print("  Base carregada com sucesso!")
            ab.exibir()
            abp.exibir()
        elif opcao == "0":
            break

if __name__ == "__main__":
    menu()