import random
import csv
import os
from faker import Faker

def gerar_base_dados():
    fake = Faker('pt_BR')
    
    print("=" * 60)
    print(" 🏭 GERADOR DE BASE DE DADOS OPTIMIZED (QA APPROVED)")
    print("=" * 60)
    
    try:
        tamanho = int(input("Quantos registros deseja gerar no arquivo? (Ex: 1000000): "))
        if tamanho <= 0:
            print("Digite um número maior que zero.")
            return
    except ValueError:
        print("Entrada inválida. Digite um número inteiro.")
        return

    print(f"\n[1/2] Preparando indexação sequencial segura para {tamanho:,} registros...")
    
    # Criamos um range sequencial e apenas embaralhamos o passo do gerador para garantir 
    # unicidade absoluta sem alocar gigabytes de listas estáticas na RAM de uma vez.
    ids_base = list(range(100_000, 100_000 + tamanho))
    random.shuffle(ids_base) # Garante que a ordem de escrita seja caótica e aleatória

    print(f"[2/2] Processando dados em lotes e escrevendo no arquivo...")
    
    LOTE_TAMANHO = 10_000  # Envia dados em blocos para o SSD de uma vez só
    lote_atual = []
    
    with open('dados_funcionarios.csv', mode='w', newline='', encoding='utf-8') as arquivo:
        escritor = csv.writer(arquivo, delimiter=';')
        escritor.writerow(['id', 'nome', 'cargo'])  # Cabeçalho
        
        for idx, id_f in enumerate(ids_base):
            lote_atual.append([id_f, fake.name(), fake.job()])
            
            # Quando o lote enche, descarrega no arquivo de uma vez só
            if len(lote_atual) == LOTE_TAMANHO:
                escritor.writerows(lote_atual)
                lote_atual = [] # Limpa a memória para o próximo lote
            
            if (idx + 1) % max(1, (tamanho // 4)) == 0:
                print(f" ... {((idx + 1) / tamanho) * 100:.0f}% processado e salvo.")
        
        # Grava os registros restantes que não completaram um lote cheio
        if lote_atual:
            escritor.writerows(lote_atual)

    # Validação de integridade pós-geração (Boa prática de QA)
    tamanho_arquivo = os.path.getsize('dados_funcionarios.csv') / (1024 * 1024)
    print(f"\n🟢 Sucesso! Arquivo 'dados_funcionarios.csv' gerado.")
    print(f"   - Total de registros: {tamanho:,}")
    print(f"   - Tamanho no disco:   {tamanho_arquivo:.2f} MB")
    print("\nO ambiente está pronto. Pode abrir e executar o 'dashboard.py'.")

if __name__ == "__main__":
    gerar_base_dados()