import os
import csv
import time
import bisect

# =====================================================================
# MODELO DE DADOS UNIFICADO
# =====================================================================
class Funcionario:
    def __init__(self, id_func, nome, cargo):
        self.id = int(id_func)
        self.nome = nome
        self.cargo = cargo

    # Permite comparar objetos diretamente pelo ID (Ex: func1 < func2 ou func1 == id)
    def __lt__(self, outro):
        return self.id < (outro.id if isinstance(outro, Funcionario) else outro)
    def __gt__(self, outro):
        return self.id > (outro.id if isinstance(outro, Funcionario) else outro)
    def __eq__(self, outro):
        return self.id == (outro.id if isinstance(outro, Funcionario) else outro)

# =====================================================================
# ESTRUTURA 1: ÁRVORE BINÁRIA DE BUSCA (BST)
# =====================================================================
class NodoBST:
    def __init__(self, funcionario):
        self.func = funcionario
        self.esquerda = None
        self.direita = None

class ArvoreBinariaBusca:
    def __init__(self):
        self.raiz = None

    def inserir(self, func):
        if self.raiz is None:
            self.raiz = NodoBST(func)
        else:
            self._inserir_recursivo(self.raiz, func)

    def _inserir_recursivo(self, nodo, func):
        if func < nodo.func:
            if nodo.esquerda is None: nodo.esquerda = NodoBST(func)
            else: self._inserir_recursivo(nodo.esquerda, func)
        else:
            if nodo.direita is None: nodo.direita = NodoBST(func)
            else: self._inserir_recursivo(nodo.direita, func)

    def buscar(self, id_busca):
        iteracoes = 0
        atual = self.raiz
        while atual:
            iteracoes += 1
            if atual.func == id_busca: return atual.func, iteracoes
            atual = atual.esquerda if id_busca < atual.func else atual.direita
        return None, iteracoes

# =====================================================================
# ESTRUTURA 2: ÁRVORE B
# =====================================================================
class NodoB:
    def __init__(self, folha=False):
        self.folha = folha
        self.chaves = []  # Armazena objetos Funcionario
        self.filhos = []  # Armazena ponteiros para outros NodoB

class ArvoreB:
    def __init__(self, grau_minimo=50):
        self.raiz = NodoB(folha=True)
        self.t = grau_minimo

    def inserir(self, func):
        raiz = self.raiz
        if len(raiz.chaves) == (2 * self.t) - 1:
            nova_raiz = NodoB(folha=False)
            nova_raiz.filhos.append(raiz)
            self._dividir(nova_raiz, 0)
            self.raiz = nova_raiz
        self._inserir_nao_cheio(self.raiz, func)

    def _dividir(self, pai, idx):
        t = self.t
        filho = pai.filhos[idx]
        novo = NodoB(folha=filho.folha)
        
        pai.chaves.insert(idx, filho.chaves[t - 1])
        pai.filhos.insert(idx + 1, novo)
        
        novo.chaves = filho.chaves[t:]
        filho.chaves = filho.chaves[:t - 1]
        if not filho.folha:
            novo.filhos = filho.filhos[t:]
            filho.filhos = filho.filhos[:t]

    def _inserir_nao_cheio(self, nodo, func):
        idx = bisect.bisect_right(nodo.chaves, func)
        if nodo.folha:
            nodo.chaves.insert(idx, func)
        else:
            if len(nodo.filhos[idx].chaves) == (2 * self.t) - 1:
                self._dividir(nodo, idx)
                if func > nodo.chaves[idx]: idx += 1
            self._inserir_nao_cheio(nodo.filhos[idx], func)

    def buscar(self, id_busca):
        return self._buscar_interna(self.raiz, id_busca, iteracoes=0)

    def _buscar_interna(self, nodo, id_busca, iteracoes):
        iteracoes += 1
        idx = bisect.bisect_left(nodo.chaves, id_busca)
        
        if idx < len(nodo.chaves) and nodo.chaves[idx] == id_busca:
            return nodo.chaves[idx], iteracoes
        if nodo.folha:
            return None, iteracoes
        return self._buscar_interna(nodo.filhos[idx], id_busca, iteracoes)

# =====================================================================
# ESTRUTURA 3: ÁRVORE B+
# =====================================================================
class NodoBP:
    def __init__(self, folha=False):
        self.folha = folha
        self.chaves = []  # Se folha: Funcionario. Se interno: inteiros (IDs) de índice.
        self.filhos = []
        self.proximo = None

class ArvoreBPlus:
    def __init__(self, grau_minimo=50):
        self.raiz = NodoBP(folha=True)
        self.t = grau_minimo

    def inserir(self, func):
        raiz = self.raiz
        if len(raiz.chaves) == (2 * self.t) - 1:
            nova_raiz = NodoBP(folha=False)
            nova_raiz.filhos.append(raiz)
            self._dividir(nova_raiz, 0)
            self.raiz = nova_raiz
        self._inserir_nao_cheio(self.raiz, func)

    def _dividir(self, pai, idx):
        t = self.t
        filho = pai.filhos[idx]
        novo = NodoBP(folha=filho.folha)
        pai.filhos.insert(idx + 1, novo)
        
        if filho.folha:
            # Regra da B+: O elemento sobe como índice mas permanece armazenado na folha
            novo.chaves = filho.chaves[t:]
            filho.chaves = filho.chaves[:t]
            pai.chaves.insert(idx, novo.chaves[0].id)
            novo.proximo = filho.proximo
            filho.proximo = novo
        else:
            pai.chaves.insert(idx, filho.chaves[t - 1])
            novo.chaves = filho.chaves[t:]
            filho.chaves = filho.chaves[:t - 1]
            novo.filhos = filho.filhos[t:]
            filho.filhos = filho.filhos[:t]

    def _inserir_nao_cheio(self, nodo, func):
        idx = bisect.bisect_right(nodo.chaves, func.id if not nodo.folha else func)
        if nodo.folha:
            nodo.chaves.insert(idx, func)
        else:
            if len(nodo.filhos[idx].chaves) == (2 * self.t) - 1:
                self._dividir(nodo, idx)
                if func.id >= nodo.chaves[idx]: idx += 1
            self._inserir_nao_cheio(nodo.filhos[idx], func)

    def buscar(self, id_busca):
        return self._buscar_interna(self.raiz, id_busca, iteracoes=0)

    def _buscar_interna(self, nodo, id_busca, iteracoes):
        iteracoes += 1
        if nodo.folha:
            idx = bisect.bisect_left(nodo.chaves, id_busca)
            if idx < len(nodo.chaves) and nodo.chaves[idx] == id_busca:
                return nodo.chaves[idx], iteracoes
            return None, iteracoes
        
        idx = bisect.bisect_right(nodo.chaves, id_busca)
        return self._buscar_interna(nodo.filhos[idx], id_busca, iteracoes)

# =====================================================================
# BUSCA LINEAR (FOR) E AUXILIARES INTERFACE
# =====================================================================
def busca_linear(lista_dados, id_busca):
    iteracoes = 0
    total = len(lista_dados)
    intervalo_log = max(1, total // 10)
    
    print("\n -> Executando laço 'FOR' na lista...")
    for registro in lista_dados:
        iteracoes += 1
        if iteracoes % intervalo_log == 0:
            print(f"    [FOR] Passou por {iteracoes:,} registros...")
            time.sleep(0.08)
            
        if registro.id == id_busca:
            return registro, iteracoes
    return None, iteracoes

def exibir_resultado_busca(tipo_busca, func, iters):
    print(f"\n" + "─" * 50 + f"\n 🔍 RESULTADO: {tipo_busca}\n" + "─" * 50)
    if func:
        print(f" Status:  🟢 REGISTRO ENCONTRADO!\n Nome:    {func.name if hasattr(func, 'name') else func.nome}")
        print(f" Cargo:   {func.job if hasattr(func, 'job') else func.cargo}")
    else:
        print(" Status:  🔴 REGISTRO NÃO ENCONTRADO!")
    print(f" Iterações/Comparações: {iters:,}\n" + "─" * 50)

# =====================================================================
# FLUXO DO MENU PRINCIPAL
# =====================================================================
def main():
    lista_dados, arvore_binaria, arvore_b, arvore_bplus = [], None, None, None
    base_gerada = False

    while True:
        print(f"\n" + "=" * 60 + "\n 🌳 DASHBOARD BENCHMARK: ESTRUTURAS DE ÁRVORES\n" + "=" * 60)
        print(f" Status da Base: {'🟢 Populada (' + str(len(lista_dados)) + ' itens)' if base_gerada else '🔴 Descarregada'}\n" + "-" * 60)
        print(" 1 - Carregar a base de dados (Do arquivo CSV)\n 2 - Busca Linear (FOR)\n 3 - Busca em Árvore Binária (BST)\n 4 - Busca em Árvore B\n 5 - Busca em Árvore B+\n 6 - Visualizar os últimos 10 registros\n 0 - Sair\n" + "=" * 60)
        
        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            if not os.path.exists('dados_funcionarios.csv'):
                print("\n⚠️ Erro: Execute 'gerador_base.py' primeiro.")
                continue
            
            print("\n[Arquivo] Indexando registros nas estruturas na RAM...")
            lista_dados, arvore_binaria, arvore_b, arvore_bplus = [], ArvoreBinariaBusca(), ArvoreB(50), ArvoreBPlus(50)
            
            with open('dados_funcionarios.csv', mode='r', encoding='utf-8') as arquivo:
                leitor = csv.reader(arquivo, delimiter=';')
                next(leitor)  # Pula o cabeçalho
                
                for linha in leitor:
                    # 🔥 PROTEÇÃO DEFENSIVA: Se a linha for vazia, pula para a próxima
                    if not linha or len(linha) < 3 or linha[0].strip() == '':
                        continue
                        
                    f = Funcionario(linha[0], linha[1], linha[2])
                    lista_dados.append(f)
                    arvore_binaria.inserir(f)
                    arvore_b.inserir(f)
                    arvore_bplus.inserir(f)
                    
            base_gerada = True
            print(f"\n🟢 Concluído! {len(lista_dados):,} registros prontos.")

        elif opcao in ["2", "3", "4", "5"]:
            if not base_gerada: continue
            try: id_busca = int(input("Digite o ID: "))
            except ValueError: continue

            if opcao == "2": res, iters = busca_linear(lista_dados, id_busca)
            elif opcao == "3": res, iters = arvore_binaria.buscar(id_busca)
            elif opcao == "4": res, iters = arvore_b.buscar(id_busca)
            elif opcao == "5": res, iters = arvore_bplus.buscar(id_busca)
            exibir_resultado_busca(opcao, res, iters)

        elif opcao == "6":
            if not base_gerada: continue
            print(f"\n{'ID':<10} | {'Nome':<30} | {'Cargo':<30}\n" + "-" * 75)
            for f in lista_dados[-10:]: print(f"{f.id:<10} | {f.nome:<30} | {f.cargo:<30}")

        elif opcao == "0": break

if __name__ == "__main__":
    main()